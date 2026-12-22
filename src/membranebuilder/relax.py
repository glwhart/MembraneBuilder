"""Inputs for the runs that turn a built patch into a membrane.

Nothing here runs GROMACS.  It writes a directory holding the patch, the mdp
files, a topology and a script, so the work can go to a cluster and so every
setting can be read and checked rather than buried in a call.

The protocol has four parts.

1. Energy minimization of the dry patch.
2. A staged compression: the patch is built sparse so that nothing overlaps,
   and whole lipids are moved closer a few percent of the area at a time, each
   step followed by a short run that lets the tails tilt and interdigitate at
   the new area.  This happens dry, because a bilayer at 95 square angstroms
   per lipid has gaps a water molecule fits through, and water in the
   hydrophobic core takes a very long time to leave.
3. Solvation, with any water that still ended up in the core removed.
4. A short run at fixed volume and then a long one with semiisotropic pressure
   coupling.  That last run is what sets the area per lipid, and the value it
   reaches is the number the method stands on.
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np

from . import mdp
from .compress import stages
from .structure import Structure, write_gro, write_pdb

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

cd "$SLURM_SUBMIT_DIR"

# grompp reads the structure straight through and takes the first N residues to
# be the topology's first molecule, so a structure whose species are in a
# different order from [ molecules ] is silently given the wrong parameters.
# grompp does see it, but reports every mismatched atom under a single warning,
# which -maxwarn then swallows along with the ones we mean to allow.  So every
# grompp here goes through this, which stops the run on that one warning and
# leaves the rest alone.
grompp () {{
    local log
    log=$(mktemp)
    if ! $GMX grompp "$@" 2>&1 | tee "$log"; then
        rm -f "$log"
        return 1
    fi
    if grep -q "atom names\? .*do\(es\)\? not match\|don't match" "$log"; then
        echo "STOP: the structure and the topology disagree about which molecule is which."
        echo "      The species in the coordinate file are not in the order [ molecules ]"
        echo "      gives.  Every lipid after the first mismatch would be simulated with"
        echo "      another species' parameters."
        rm -f "$log"
        exit 1
    fi
    rm -f "$log"
}}

# Counterions, as soon as there is water to make them out of.  A bilayer with
# an anionic lipid in it, which is what a bacterial inner membrane is, leaves
# the box charged, and Ewald summation answers a charged box with a uniform
# background rather than with an error.  Neutralizing at the first solvation
# rather than at the end keeps the headgroups from repelling each other across
# the whole compression.  For a neutral composition genion finds nothing to do
# and the structure is passed through unchanged.
neutralize () {{
    local source="$1" target="$2"
    grompp -f minimize.mdp -c "$source" -p topol.top -o ions.tpr -maxwarn 5
    # A neutral composition with no added salt gives genion nothing to do, and
    # it says so by failing rather than by writing an unchanged file, so a
    # missing output here is the ordinary case and not an error.
    echo SOL | $GMX genion -s ions.tpr -o "$target" -p topol.top \
        -neutral -conc {salt_molar} -pname {cation} -nname {anion} || true
    if [ ! -s "$target" ]; then
        echo "   no ions were added; the box is already neutral"
        cp "$source" "$target"
    fi
}}

echo "== 1. a topology for each lipid in the patch =="
# pdb2gmx wants the directory name without its .ff suffix.  Each species gets
# its own topology, built from the same template the patch was built from, so
# a mixture needs no more work than a single component.
for lip in {lipid_list}; do
    $GMX pdb2gmx -f "${{lip}}_template.pdb" -ff {force_field_name} -water tip3p -ter no \
        -o "one_${{lip}}.gro" -p "one_${{lip}}.top" -i "posre_${{lip}}.itp"
    python3 make_itp.py "one_${{lip}}.top" "${{lip}}.itp" "$lip"
done
python3 write_top.py

echo "== 2. minimize the dry patch =="
grompp -f minimize.mdp -c patch.gro -p topol.top -o em0.tpr -maxwarn 5
$GMX mdrun -deffnm em0 -ntmpi 1 -ntomp {cpus}

echo "== 3. compression, in stages =="
# stages.txt holds one line per stage: shrink factor, the area per lipid it
# leaves, and whether that stage runs with water present.  A dry stage is for
# a bilayer still open enough that water would reach its core; a wet stage
# holds the area we set and lets the barostat find the thickness.
current=em0.gro
wet=no
stage=0
while read -r factor area phase; do
    stage=$((stage + 1))
    if [ "$phase" = wet ] && [ "$wet" = no ]; then
        echo "-- solvating before stage $stage (at about $area A^2 per lipid)"
        $GMX solvate -cp "$current" -cs spc216.gro -p topol.top -o solv_raw.gro
        $MB strip-core-water solv_raw.gro -o solvated.gro --lipids {lipid_list} \
            --topology topol.top --margin 4
        neutralize solvated.gro solvated_ions.gro
        current=solvated_ions.gro
        wet=yes
        grompp -f minimize.mdp -c "$current" -p topol.top -o em_wet.tpr -maxwarn 5
        $GMX mdrun -deffnm em_wet -ntmpi 1 -ntomp {cpus}
        current=em_wet.gro
    fi

    echo "-- stage $stage, factor $factor, to about $area A^2 per lipid ($phase)"
    $MB shrink "$current" --factor "$factor" -o "s${{stage}}_in.gro"

    if [ "$wet" = yes ]; then
        $GMX select -s "s${{stage}}_in.gro" -on "ndx${{stage}}.ndx" \
            -select '"MEMB" not resname SOL POT CLA SOD' '"SOLV" resname SOL POT CLA SOD' 
        grompp -f compress_wet.mdp -c "s${{stage}}_in.gro" -p topol.top \
            -n "ndx${{stage}}.ndx" -o "s${{stage}}.tpr" -maxwarn 5
        $GMX mdrun -deffnm "s${{stage}}" -ntmpi 1 -ntomp {cpus} $GPU
        # Water can still find a gap while the bilayer is closing.
        $MB strip-core-water "s${{stage}}.gro" -o "s${{stage}}_clean.gro" --lipids {lipid_list} \
            --topology topol.top --margin 4
        current="s${{stage}}_clean.gro"
    else
        grompp -f compress.mdp -c "s${{stage}}_in.gro" -p topol.top \
            -o "s${{stage}}.tpr" -maxwarn 5
        $GMX mdrun -deffnm "s${{stage}}" -ntmpi 1 -ntomp {cpus}
        current="s${{stage}}.gro"
    fi
    $MB report "$current" --lipids {lipid_list}
done < stages.txt
cp "$current" compressed.gro

if [ "$wet" = no ]; then
    echo "== 4. solvate, take out any water that reached the core, add counterions =="
    $GMX solvate -cp compressed.gro -cs spc216.gro -p topol.top -o solv_raw.gro
    $MB strip-core-water solv_raw.gro -o solv_dry_end.gro --lipids {lipid_list} \
        --topology topol.top --margin 4
    neutralize solv_dry_end.gro solvated.gro
else
    echo "== 4. already solvated, and neutralized when the water went in =="
    cp compressed.gro solvated.gro
fi

echo "== 5. minimize, warm, then let the area go =="
grompp -f minimize.mdp -c solvated.gro -p topol.top -o em1.tpr -maxwarn 5
$GMX mdrun -deffnm em1 -ntmpi 1 -ntomp {cpus}

# Two thermostat groups that between them hold every atom: the bilayer, and
# the water with whatever counterions went in with it.  Naming the lipid
# species here would leave the ions out of both, and grompp stops when an atom
# belongs to no group.
$GMX select -s em1.gro -on index.ndx \
    -select '"MEMB" not resname SOL POT CLA SOD' '"SOLV" resname SOL POT CLA SOD' 

grompp -f nvt.mdp -c em1.gro -p topol.top -n index.ndx -o nvt.tpr -maxwarn 5
$GMX mdrun -deffnm nvt -ntmpi 1 -ntomp {cpus} $GPU

grompp -f npt.mdp -c nvt.gro -t nvt.cpt -p topol.top -n index.ndx -o npt.tpr -maxwarn 5
$GMX mdrun -deffnm npt -ntmpi 1 -ntomp {cpus} $GPU

echo "== 6. what came out =="
$MB report npt.gro --lipids {lipid_list} --chiral-center {chiral}
echo "The relaxed patch is npt.gro."
"""

MAKE_ITP = r'''"""Turn the topology pdb2gmx wrote for one lipid into an includable itp.

Everything before [ moleculetype ] belongs to the force field and is already
included by topol.top; everything from [ system ] on is the particular system
pdb2gmx happened to be given.  What is left in between is the molecule.
"""
import sys

source, target, name = sys.argv[1], sys.argv[2], sys.argv[3]
lines = open(source).read().splitlines()

start = next(i for i, line in enumerate(lines) if line.strip().startswith("[ moleculetype ]"))
# pdb2gmx puts the position-restraint block, the water and ion includes and
# then [ system ] after the molecule. The molecule ends at the first of them.
stop = next(
    (
        i
        for i, line in enumerate(lines)
        if i > start
        and line.strip().startswith(("[ system ]", "#include", "#ifdef", "#ifndef"))
    ),
    len(lines),
)
body = lines[start:stop]

# pdb2gmx names the molecule after the residue it found; make sure it is ours.
for i, line in enumerate(body):
    stripped = line.strip()
    if stripped and not stripped.startswith((";", "[")):
        parts = stripped.split()
        if len(parts) == 2 and parts[1].isdigit():
            body[i] = f"{name}    {parts[1]}"
            break

open(target, "w").write("\n".join(body).rstrip() + "\n")
print(f"wrote {target}: {stop - start} lines")
'''

WRITE_TOP = r'''"""Write topol.top for the patch: the force field, the lipid, water, ions."""
counts = {{}}
for line in open("counts.txt"):
    name, number = line.split()
    counts[name] = int(number)

lines = [
    "; Topology for a bilayer patch built by membranebuilder.",
    '#include "{force_field}/forcefield.itp"',
]
for name in sorted(counts):
    lines.append(f'#include "{{name}}.itp"')
lines += [
    '#include "{force_field}/tip3p.itp"',
    '#include "{force_field}/ions.itp"',
    "",
    "[ system ]",
    "bilayer patch",
    "",
    "[ molecules ]",
]
for name in sorted(counts):
    lines.append(f"{{name:<10s}} {{counts[name]:d}}")

open("topol.top", "w").write("\n".join(lines) + "\n")
print("wrote topol.top:", counts)
'''


def prepare_relaxation(
    directory,
    patch: Structure,
    counts: dict[str, int],
    *,
    area_now: float,
    area_target: float = 66.0,
    wet_from_area: float | None = 75.0,
    temperature: float = 303.15,
    compress_ps: float = 200.0,
    nvt_ps: float = 500.0,
    npt_ns: float = 60.0,
    area_step: float = 0.05,
    seed: int = 1,
    force_field: str = "charmm36-jul2022.ff",
    gromacs_module: str = "gromacs/2025.3_gpu_l40s_h200",
    python_module: str = "python/3.12",
    job_name: str = "patch-relax",
    walltime: str = "24:00:00",
    cpus: int = 8,
    memory: str = "32G",
    extra_sbatch: str = "",
    gpu_flags: str = "",
    chiral: str = "POPC C2 O21 C1 C3",
    templates: dict[str, str] | None = None,
    cation: str = "POT",
    anion: str = "CLA",
    salt_molar: float = 0.0,
) -> Path:
    """Write the directory for the relaxation of one patch.

    `area_now` is the area per lipid the patch was built at and `area_target`
    the density to compress at the end of the staged part.  The target only has
    to be close: the run with the barostat sets the real value.

    `wet_from_area` decides when water joins.  Stages above it run dry, which
    is what a bilayer open enough to leak needs; at or below it the patch is
    solvated and the rest of the compression runs with water present, so the
    headgroups are hydrated and the leaflets cannot slide into each other.
    Setting it to the starting area solvates immediately; setting it to None
    keeps the patch dry until the staged part is over.  The three settings are
    the three ways of doing this, and they differ only in this one number.

    `salt_molar` is bulk salt on top of the counterions an anionic lipid needs,
    and it is zero by default.  A charged composition is always neutralized;
    what this adds is the salt of the solution the membrane is meant to be in,
    which is a property of the experiment rather than of the bilayer.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    lipid = sorted(counts)[0]

    # pdb2gmx needs one copy of each species on its own.  Write them here, under
    # the names the run script looks for, so the run directory is self-contained
    # and nothing has to be remembered about where a template came from.
    if templates:
        for name in sorted(counts):
            if name not in templates:
                raise ValueError(f"no template given for {name}")
            source = Path(templates[name]).read_text()
            (directory / f"{name}_template.pdb").write_text(source)

    write_gro(directory / "patch.gro", patch, title="bilayer patch, before relaxation")
    write_pdb(directory / "patch.pdb", patch, remark="bilayer patch, before relaxation")

    factors = stages(area_now, area_target, step=area_step)
    rows, area = [], area_now
    for factor in factors:
        area *= factor ** 2
        phase = "dry" if (wet_from_area is None or area > wet_from_area) else "wet"
        rows.append(f"{factor:.6f} {area:.1f} {phase}")
    (directory / "stages.txt").write_text("\n".join(rows) + "\n")
    (directory / "counts.txt").write_text(
        "\n".join(f"{name} {number}" for name, number in sorted(counts.items())) + "\n"
    )

    groups = "MEMB SOLV"
    (directory / "minimize.mdp").write_text(mdp.MINIMIZE)
    (directory / "compress.mdp").write_text(
        mdp.COMPRESS.format(
            steps=int(round(compress_ps / 0.001)),
            temperature=f"{temperature:g}",
            seed=seed,
            gen_vel="yes",
        )
    )
    (directory / "nvt.mdp").write_text(
        mdp.EQUILIBRATE_NVT.format(
            steps=int(round(nvt_ps / 0.001)),
            temperature=f"{temperature:g}",
            seed=seed,
            groups=groups,
            taus="1.0 1.0",
            refs=f"{temperature:g} {temperature:g}",
            define="",
        )
    )
    (directory / "compress_wet.mdp").write_text(
        mdp.COMPRESS_WET.format(
            steps=int(round(compress_ps / 0.001)),
            temperature=f"{temperature:g}",
            seed=seed,
            groups=groups,
        )
    )
    (directory / "npt.mdp").write_text(
        mdp.EQUILIBRATE_NPT.format(
            steps=int(round(npt_ns * 1000.0 / 0.002)),
            temperature=f"{temperature:g}",
            groups=groups,
            taus="1.0 1.0",
            refs=f"{temperature:g} {temperature:g}",
            define="",
            refcoord="",
        )
    )

    (directory / "make_itp.py").write_text(MAKE_ITP)
    (directory / "write_top.py").write_text(WRITE_TOP.format(force_field=force_field))

    script = directory / "run.sh"
    script.write_text(
        RUN_SCRIPT.format(
            job_name=job_name,
            walltime=walltime,
            cpus=cpus,
            memory=memory,
            extra_sbatch=extra_sbatch,
            gromacs_module=gromacs_module,
            python_module=python_module,
            force_field=force_field,
            force_field_name=force_field[:-3] if force_field.endswith('.ff') else force_field,
            lipid=lipid,
            lipid_list=" ".join(sorted(counts)),
            gpu_flags=gpu_flags,
            chiral=chiral,
            cation=cation,
            anion=anion,
            salt_molar=f"{salt_molar:g}",
        )
    )
    os.chmod(script, 0o755)

    (directory / "README.txt").write_text(
        "Relaxation of a bilayer patch.\n\n"
        f"The patch was built at {area_now:.1f} A^2 per lipid, sparse enough that no two\n"
        f"atoms overlap. run.sh compresses it to about {area_target:.1f} A^2 in {len(factors)}\n"
        "stages, moving whole lipids closer and letting them relax at each new area, then\n"
        "lets a barostat set the final area per lipid.\n\n"
        f"Water joins at {wet_from_area} A^2 per lipid"
        f" ({sum(1 for r in rows if r.endswith('dry'))} dry stages,"
        f" {sum(1 for r in rows if r.endswith('wet'))} wet).\n\n"
        "Submit with: sbatch run.sh\n"
        "The answer is the area per lipid printed at the end, and npt.gro is the patch to tile.\n"
    )
    return directory
