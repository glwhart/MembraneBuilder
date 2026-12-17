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

cd "$SLURM_SUBMIT_DIR"

echo "== 1. topology for one lipid =="
# pdb2gmx wants the directory name without its .ff suffix.
$GMX pdb2gmx -f one_lipid.pdb -ff {force_field_name} -water tip3p -ter no \
    -o one.gro -p one.top -i posre_one.itp
python3 make_itp.py one.top {lipid}.itp {lipid}
python3 write_top.py

echo "== 2. minimize the dry patch =="
$GMX grompp -f minimize.mdp -c patch.gro -p topol.top -o em0.tpr -maxwarn 5
$GMX mdrun -deffnm em0 -ntmpi 1 -ntomp {cpus}

echo "== 3. staged compression, dry =="
current=em0.gro
stage=0
for factor in $(cat factors.txt); do
    stage=$((stage + 1))
    echo "-- stage $stage, factor $factor"
    $MB shrink "$current" --factor "$factor" -o "stage${{stage}}_in.gro"
    $GMX grompp -f compress.mdp -c "stage${{stage}}_in.gro" -p topol.top \
        -o "stage${{stage}}.tpr" -maxwarn 5
    $GMX mdrun -deffnm "stage${{stage}}" -ntmpi 1 -ntomp {cpus}
    current="stage${{stage}}.gro"
    $MB report "$current" --lipids {lipid}
done
cp "$current" compressed.gro

echo "== 4. solvate, and take out any water that reached the core =="
$GMX solvate -cp compressed.gro -cs spc216.gro -p topol.top -o solvated_raw.gro
$MB strip-core-water solvated_raw.gro -o solvated.gro --lipids {lipid} \
    --topology topol.top --margin 4

echo "== 5. minimize, warm, then let the area go =="
$GMX grompp -f minimize.mdp -c solvated.gro -p topol.top -o em1.tpr -maxwarn 5
$GMX mdrun -deffnm em1 -ntmpi 1 -ntomp {cpus}

echo q | $GMX make_ndx -f em1.gro -o index.ndx

$GMX grompp -f nvt.mdp -c em1.gro -p topol.top -n index.ndx -o nvt.tpr -maxwarn 5
$GMX mdrun -deffnm nvt -ntmpi 1 -ntomp {cpus} {gpu_flags}

$GMX grompp -f npt.mdp -c nvt.gro -t nvt.cpt -p topol.top -n index.ndx -o npt.tpr -maxwarn 5
$GMX mdrun -deffnm npt -ntmpi 1 -ntomp {cpus} {gpu_flags}

echo "== 6. what came out =="
$GMX energy -f npt.edr -o box.xvg <<< "Box-X
Box-Y
Box-Z
"
$MB report npt.gro --lipids {lipid} --chiral-center {chiral}
echo "The relaxed patch is npt.gro. Tile it with: membranebuilder build npt.gro --size ..."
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
) -> Path:
    """Write the directory for the relaxation of one patch.

    `area_now` is the area per lipid the patch was built at and `area_target`
    the density to compress it to before solvation.  The target only has to be
    close: the run with the barostat sets the real value.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    lipid = sorted(counts)[0]

    write_gro(directory / "patch.gro", patch, title="bilayer patch, before relaxation")
    write_pdb(directory / "patch.pdb", patch, remark="bilayer patch, before relaxation")

    factors = stages(area_now, area_target, step=area_step)
    (directory / "factors.txt").write_text("\n".join(f"{f:.6f}" for f in factors) + "\n")
    (directory / "counts.txt").write_text(
        "\n".join(f"{name} {number}" for name, number in sorted(counts.items())) + "\n"
    )

    groups = f"{lipid} Water"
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
        )
    )
    (directory / "npt.mdp").write_text(
        mdp.EQUILIBRATE_NPT.format(
            steps=int(round(npt_ns * 1000.0 / 0.002)),
            temperature=f"{temperature:g}",
            groups=groups,
            taus="1.0 1.0",
            refs=f"{temperature:g} {temperature:g}",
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
            gpu_flags=gpu_flags,
            chiral=chiral,
        )
    )
    os.chmod(script, 0o755)

    (directory / "README.txt").write_text(
        "Relaxation of a bilayer patch.\n\n"
        f"The patch was built at {area_now:.1f} A^2 per lipid, sparse enough that no two\n"
        f"atoms overlap. run.sh compresses it to about {area_target:.1f} A^2 in {len(factors)} dry\n"
        "stages, moving whole lipids closer and letting them relax at each new area, then\n"
        "solvates it and lets a barostat set the final area per lipid.\n\n"
        "Submit with: sbatch run.sh\n"
        "The answer is the area per lipid printed at the end, and npt.gro is the patch to tile.\n"
    )
    return directory
