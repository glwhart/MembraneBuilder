"""Inputs for the run that equilibrates the finished system.

Tiling a relaxed patch gives coordinates, and coordinates are half of what
GROMACS needs.  This writes the other half: a topology that matches the
structure molecule for molecule, the mdp files, and a script that puts the
protein through pdb2gmx, joins it to the membrane, adds water and ions and
equilibrates.  The directory is meant to be copied to a cluster and submitted.

The protein and the membrane reach GROMACS by different routes.  The membrane's
molecules were given topologies when the patch was relaxed, so those `.itp`
files are copied in and reused; the protein has none, so pdb2gmx builds one.
Only after pdb2gmx has added the protein's hydrogens do the two become one
coordinate file, in the order the topology gives.

A membrane on its own takes neither of the protein's routes, and the script
written for it says so step by step rather than calling pdb2gmx with a file
that was never written.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from . import mdp
from .structure import Structure, write_gro, write_pdb
from .topology import molecule_runs, species, total_residues, write_molecule_list

WATER_RESIDUES = ("SOL", "HOH", "TIP3", "WAT")


WRITE_SYSTEM_TOP = r'''"""Put the membrane's molecules into the topology pdb2gmx wrote for the protein.

pdb2gmx writes a complete topology for the protein on its own: the force field
include, a moleculetype for each chain, the water and ion includes, and a
[ molecules ] section naming the chains.  The membrane is added to that file
rather than written beside it, so there is one topology, and it is the one
pdb2gmx built and checked.

Two edits.  The lipid moleculetypes are included before [ system ], which is
where pdb2gmx stops defining molecules and starts describing this particular
system.  Then the membrane's molecules are appended to [ molecules ], in the
order they appear in membrane.gro, because grompp reads the two files side by
side and a different order would give a lipid another species' parameters.
"""
import sys

LIPID_ITPS = {lipid_itps}
TOPOL = "topol.top"
MEMBRANE = "membrane_molecules.txt"

runs = []
for line in open(MEMBRANE):
    if line.strip():
        name, count = line.split()
        runs.append((name, int(count)))

lines = open(TOPOL).read().splitlines()
if any("membranebuilder added the membrane" in line for line in lines):
    sys.exit("topol.top already has the membrane in it; nothing to do")

try:
    at = next(i for i, line in enumerate(lines) if line.strip().startswith("[ system ]"))
except StopIteration:
    sys.exit("topol.top has no [ system ] section: did pdb2gmx run?")

lines[at:at] = ["; membranebuilder added the membrane"] + [
    '#include "{{}}"'.format(path) for path in LIPID_ITPS
] + [""]

lines.append("; the membrane, in the order membrane.gro holds it")
for name, count in runs:
    lines.append("{{:<10s}} {{:d}}".format(name, count))

open(TOPOL, "w").write("\n".join(lines) + "\n")
print("topol.top now carries {{:d}} lipid molecules in {{:d}} blocks".format(
    sum(count for _, count in runs), len(runs)))
'''


RUN_SCRIPT = r"""#!/bin/bash -l
#SBATCH --job-name={job_name}
#SBATCH --time={walltime}
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task={cpus}
#SBATCH --mem={memory}
{extra_sbatch}
#SBATCH --output=slurm-%j.out
set -euo pipefail

module load {gromacs_module}
module load {python_module}
export GMXLIB="$PWD"
export PYTHONPATH="$PWD/mbsrc:${{PYTHONPATH:-}}"
export OMP_NUM_THREADS={cpus}
MB="python3 -m membranebuilder.cli"
GMX="gmx"
GPU="{gpu_flags}"
LIPIDS="{lipid_list}"

cd "$SLURM_SUBMIT_DIR"

# grompp pairs the topology's molecule list with the coordinate file by position
# alone, so a structure whose species are in a different order from
# [ molecules ] is quietly given the wrong parameters.  grompp sees it, but
# reports every mismatched atom under one warning that -maxwarn then swallows
# along with the ones this protocol means to allow.  So every grompp goes
# through this, which stops on that one warning and leaves the rest alone.
grompp () {{
    local log
    log=$(mktemp)
    if ! $GMX grompp "$@" 2>&1 | tee "$log"; then
        rm -f "$log"
        return 1
    fi
    if grep -q "atom names\? .*do\(es\)\? not match\|don't match" "$log"; then
        echo "STOP: the structure and the topology disagree about which molecule is which."
        rm -f "$log"
        exit 1
    fi
    rm -f "$log"
}}

{step_topology}
echo "== 2. put the membrane into that topology =="
python3 write_system_top.py

{step_coordinates}

echo "== 4. water, then take out whatever reached the hydrophobic core =="
$GMX solvate -cp system.gro -cs spc216.gro -p topol.top -o solv_raw.gro
$MB strip-core-water solv_raw.gro -o solvated.gro --lipids $LIPIDS \
    --topology topol.top --margin 4

echo "== 5. counterions, and the salt of the solution =="
grompp -f minimize.mdp -c solvated.gro -p topol.top -o ions.tpr -maxwarn 5
echo SOL | $GMX genion -s ions.tpr -o ions.gro -p topol.top \
    -neutral -conc {salt_molar} -pname {cation} -nname {anion} || true
if [ ! -s ions.gro ]; then
    echo "   no ions were added; the box is already neutral"
    cp solvated.gro ions.gro
fi

echo "== 6. minimize =="
grompp -f minimize.mdp -c ions.gro -p topol.top -o em.tpr -maxwarn 5
$GMX mdrun -deffnm em -ntmpi 1 -ntomp {cpus}

# Two thermostat groups that between them hold every atom: the protein with the
# bilayer, and the water with the ions.
$GMX select -s em.gro -on index.ndx \
    -select '"MEMB" not resname SOL POT CLA SOD' '"SOLV" resname SOL POT CLA SOD'

{steps_equilibrate}
echo "== {n_report}. what came out =="
$MB report npt.gro --lipids $LIPIDS
echo "The equilibrated system is npt.gro, and topol.top describes it."
"""


# The protein and the membrane reach GROMACS by different routes, and a membrane
# with no protein in it takes neither of the protein's two.  pdb2gmx has nothing
# to build a topology from, so the topology is written here; there is nothing to
# merge the membrane with, so the tiled coordinates are the system; and there is
# nothing to hold still, so the restrained stages are dropped rather than run
# against an empty restraint file.

TOPOLOGY_FROM_PROTEIN = r"""echo "== 1. the protein: hydrogens and a topology =="
# -chainsep ter splits on the TER records rather than on the chain column, which
# matters as soon as a complex has more chains than there are letters.
$GMX pdb2gmx -f protein.pdb -ff {force_field_name} -water tip3p \
    -chainsep ter -ter no -ignh -ss no -merge no \
    -o protein_h.gro -p topol.top -i posre_protein.itp
"""

TOPOLOGY_WITHOUT_PROTEIN = r"""echo "== 1. a topology for the membrane alone =="
# No protein, so there is no pdb2gmx topology for the membrane to be added to.
# This is the file pdb2gmx would have left: the force field, water and ions, and
# an empty molecule list.  The lipid includes and the molecules go in at step 2,
# by the same script that would have put them into pdb2gmx's file.
cat > topol.top <<'TOPOLOGY'
; a membrane with no protein in it, written by membranebuilder
#include "{force_field}/forcefield.itp"
#include "{force_field}/tip3p.itp"
#include "{force_field}/ions.itp"

[ system ]
a tiled membrane

[ molecules ]
; Compound        #mols
TOPOLOGY
"""

COORDINATES_WITH_PROTEIN = r"""echo "== 3. one coordinate file, in the order the topology now gives =="
# The protein first, because its molecules were listed first; then the membrane
# exactly as it was tiled.  The box comes from the membrane.
$MB merge protein_h.gro membrane.gro -o system.gro
"""

COORDINATES_WITHOUT_PROTEIN = r"""echo "== 3. the membrane is already the system =="
cp membrane.gro system.gro
"""

EQUILIBRATE_WITH_PROTEIN = r"""echo "== 7. warm at fixed volume, protein held still =="
grompp -f nvt.mdp -c em.gro -r em.gro -p topol.top -n index.ndx -o nvt.tpr -maxwarn 5
$GMX mdrun -deffnm nvt -ntmpi 1 -ntomp {cpus} $GPU

echo "== 8. let the box breathe, protein still held =="
grompp -f npt_posres.mdp -c nvt.gro -r nvt.gro -t nvt.cpt -p topol.top -n index.ndx \
    -o npt_posres.tpr -maxwarn 5
$GMX mdrun -deffnm npt_posres -ntmpi 1 -ntomp {cpus} $GPU

echo "== 9. release the protein =="
grompp -f npt.mdp -c npt_posres.gro -t npt_posres.cpt -p topol.top -n index.ndx \
    -o npt.tpr -maxwarn 5
$GMX mdrun -deffnm npt -ntmpi 1 -ntomp {cpus} $GPU
"""

EQUILIBRATE_WITHOUT_PROTEIN = r"""echo "== 7. warm at fixed volume =="
grompp -f nvt.mdp -c em.gro -p topol.top -n index.ndx -o nvt.tpr -maxwarn 5
$GMX mdrun -deffnm nvt -ntmpi 1 -ntomp {cpus} $GPU

echo "== 8. let the box breathe, and the area per lipid settle =="
grompp -f npt.mdp -c nvt.gro -t nvt.cpt -p topol.top -n index.ndx -o npt.tpr -maxwarn 5
$GMX mdrun -deffnm npt -ntmpi 1 -ntomp {cpus} $GPU
"""

def prepare_production(
    directory,
    membrane: Structure,
    protein: Structure | None,
    *,
    relaxation=None,
    lipid_itps: dict[str, str] | None = None,
    force_field: str = "charmm36-jul2022.ff",
    temperature: float = 303.15,
    nvt_ps: float = 500.0,
    npt_posres_ps: float = 2000.0,
    npt_ns: float = 20.0,
    seed: int = 1,
    gromacs_module: str = "gromacs/2025.3_gpu_l40s_h200",
    python_module: str = "python/3.12",
    job_name: str = "system",
    walltime: str = "24:00:00",
    cpus: int = 8,
    memory: str = "64G",
    extra_sbatch: str = "",
    gpu_flags: str = "",
    cation: str = "POT",
    anion: str = "CLA",
    salt_molar: float = 0.15,
) -> Path:
    """Write the directory that turns a tiled membrane into a running system.

    `relaxation` is the directory the patch was relaxed in.  The lipid topologies
    and the force field are taken from there, because those are the topologies
    the measured area per lipid was measured with, and building fresh ones would
    be describing a different membrane from the one that was equilibrated.
    """
    directory = Path(directory)
    (directory / "lipids").mkdir(parents=True, exist_ok=True)

    runs = molecule_runs(membrane)
    names = species(runs)

    # The lipid topologies, from the relaxation that measured this membrane.
    found: dict[str, str] = dict(lipid_itps or {})
    if relaxation is not None:
        relaxation = Path(relaxation)
        for name in names:
            candidate = relaxation / f"{name}.itp"
            if name not in found and candidate.exists():
                found[name] = str(candidate)
        source_ff = relaxation / force_field
        target_ff = directory / force_field
        if source_ff.is_dir() and not target_ff.exists():
            shutil.copytree(source_ff, target_ff)
    missing = [name for name in names if name not in found]
    if missing:
        raise ValueError(
            "no topology for " + ", ".join(missing)
            + "; give --relaxation the directory the patch was relaxed in"
        )
    includes = []
    for name in names:
        shutil.copyfile(found[name], directory / "lipids" / f"{name}.itp")
        includes.append(f"lipids/{name}.itp")

    write_gro(directory / "membrane.gro", membrane, title="tiled membrane")
    write_molecule_list(directory / "membrane_molecules.txt", runs)

    if protein is not None:
        # Crystallographic water would become part of the protein's topology and
        # then be solvated around a second time, so it goes; the protein's own
        # position is kept, since the hole was carved around where it stands.
        import numpy as np

        keep = ~np.isin(protein.resname, list(WATER_RESIDUES))
        write_pdb(directory / "protein.pdb", protein[keep], remark="protein, placed in the membrane")

    groups = "MEMB SOLV"
    refs = f"{temperature:g} {temperature:g}"
    (directory / "minimize.mdp").write_text(mdp.MINIMIZE)
    (directory / "nvt.mdp").write_text(
        mdp.EQUILIBRATE_NVT.format(
            steps=int(round(nvt_ps / 0.001)), temperature=f"{temperature:g}", seed=seed,
            groups=groups, taus="1.0 1.0", refs=refs,
            define="define = -DPOSRES\n" if protein is not None else "",
        )
    )
    if protein is not None:
        (directory / "npt_posres.mdp").write_text(
            mdp.EQUILIBRATE_NPT.format(
                steps=int(round(npt_posres_ps / 0.002)),
                temperature=f"{temperature:g}", groups=groups, taus="1.0 1.0", refs=refs,
                define="define = -DPOSRES\n",
                refcoord="refcoord-scaling      = com\n",
            )
        )
    (directory / "npt.mdp").write_text(
        mdp.EQUILIBRATE_NPT.format(
            steps=int(round(npt_ns * 1000.0 / 0.002)), temperature=f"{temperature:g}",
            groups=groups, taus="1.0 1.0", refs=refs, define="", refcoord="",
        )
    )

    (directory / "write_system_top.py").write_text(
        WRITE_SYSTEM_TOP.format(lipid_itps=repr(includes))
    )

    force_field_name = force_field[:-3] if force_field.endswith(".ff") else force_field
    if protein is not None:
        step_topology = TOPOLOGY_FROM_PROTEIN.format(force_field_name=force_field_name)
        step_coordinates = COORDINATES_WITH_PROTEIN
        steps_equilibrate = EQUILIBRATE_WITH_PROTEIN.format(cpus=cpus)
        n_report = 10
    else:
        step_topology = TOPOLOGY_WITHOUT_PROTEIN.format(force_field=force_field)
        step_coordinates = COORDINATES_WITHOUT_PROTEIN
        steps_equilibrate = EQUILIBRATE_WITHOUT_PROTEIN.format(cpus=cpus)
        n_report = 9

    script = directory / "run.sh"
    script.write_text(
        RUN_SCRIPT.format(
            job_name=job_name, walltime=walltime, cpus=cpus, memory=memory,
            extra_sbatch=extra_sbatch, gromacs_module=gromacs_module,
            python_module=python_module,
            step_topology=step_topology,
            step_coordinates=step_coordinates.rstrip("\n"),
            steps_equilibrate=steps_equilibrate.rstrip("\n"), n_report=n_report,
            lipid_list=" ".join(names), gpu_flags=gpu_flags,
            cation=cation, anion=anion, salt_molar=f"{salt_molar:g}",
        )
    )
    os.chmod(script, 0o755)

    lipids = total_residues(runs)
    (directory / "README.txt").write_text(
        "A membrane tiled from a relaxed patch, with the inputs to equilibrate it.\n\n"
        f"membrane.gro holds {lipids} lipids in {len(runs)} blocks, one per species per\n"
        "copy of the patch. membrane_molecules.txt is that list, and write_system_top.py\n"
        "puts it into the topology pdb2gmx writes for the protein, so the molecule list\n"
        "and the coordinates say the same thing in the same order.\n\n"
        "The lipid topologies in lipids/ are the ones the patch was relaxed with, so the\n"
        "membrane here is the membrane whose area per lipid was measured.\n\n"
        "Copy mbsrc/membranebuilder into this directory, then: sbatch run.sh\n"
    )
    return directory
