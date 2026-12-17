"""Inputs for the one equilibration run the method needs.

The patch is built with more room than a membrane has, so it has to be let go
under lateral pressure before it is copied.  That run is what gives the
finished membrane its area per lipid, its thickness and its tail order, and it
is the reason the method can claim those properties at all: they are measured
on the patch, not asserted.

Nothing here runs GROMACS.  It writes the files a GROMACS run needs and a
script that calls it, so the run can go to a cluster and so the settings can be
read and checked.  The topology is written as a skeleton: this package does not
generate force-field parameters, and a lipid topology has to come from the
force field the user intends to simulate with.
"""

from __future__ import annotations

import os
from pathlib import Path

from .structure import Structure, write_gro, write_pdb

MINIMIZE = """; steepest-descent minimization of the freshly built patch
integrator              = steep
emtol                   = 100.0
emstep                  = 0.01
nsteps                  = 50000
cutoff-scheme           = Verlet
coulombtype             = PME
rcoulomb                = 1.2
rvdw                    = 1.2
vdw-modifier            = force-switch
rvdw-switch             = 1.0
pbc                     = xyz
"""

EQUILIBRATE_NVT = """; short run at fixed volume to warm the patch up
integrator              = md
dt                      = 0.001
nsteps                  = 125000          ; 125 ps
cutoff-scheme           = Verlet
coulombtype             = PME
rcoulomb                = 1.2
rvdw                    = 1.2
vdw-modifier            = force-switch
rvdw-switch             = 1.0
constraints             = h-bonds
constraint-algorithm    = LINCS
tcoupl                  = v-rescale
tc-grps                 = MEMB SOLV
tau-t                   = 1.0 1.0
ref-t                   = {temperature} {temperature}
pcoupl                  = no
gen-vel                 = yes
gen-temp                = {temperature}
gen-seed                = {seed}
pbc                     = xyz
nstxout-compressed      = 5000
"""

EQUILIBRATE_NPT = """; the run that sets the area per lipid
; The box is free to shrink in the plane while the pressure normal to the
; membrane is held, which is what semiisotropic coupling means.  The patch was
; built with more area than a membrane has, so this run pulls it in; the area
; per lipid at the end is a result, not a setting.
integrator              = md
dt                      = 0.002
nsteps                  = {steps}
cutoff-scheme           = Verlet
coulombtype             = PME
rcoulomb                = 1.2
rvdw                    = 1.2
vdw-modifier            = force-switch
rvdw-switch             = 1.0
constraints             = h-bonds
constraint-algorithm    = LINCS
tcoupl                  = v-rescale
tc-grps                 = MEMB SOLV
tau-t                   = 1.0 1.0
ref-t                   = {temperature} {temperature}
pcoupl                  = C-rescale
pcoupltype              = semiisotropic
tau-p                   = 5.0
ref-p                   = 1.0 1.0
compressibility         = 4.5e-5 4.5e-5
pbc                     = xyz
nstxout-compressed      = 5000
"""

RUN_SCRIPT = """#!/usr/bin/env bash
# Equilibrate the bilayer patch.  Run this once per lipid composition; every
# membrane built from this patch inherits the result.
#
# Before running, put a topology for each lipid in this directory and list it
# in topol.top where the file says so.  This package does not make force-field
# parameters.
set -euo pipefail

GMX=${{GMX:-gmx}}

"$GMX" editconf -f patch.gro -o boxed.gro -box {box_x:.4f} {box_y:.4f} {box_z:.4f}
"$GMX" solvate -cp boxed.gro -cs spc216.gro -p topol.top -o solvated.gro

"$GMX" grompp -f minimize.mdp -c solvated.gro -p topol.top -o em.tpr -maxwarn 2
"$GMX" mdrun -deffnm em

"$GMX" grompp -f nvt.mdp -c em.gro -p topol.top -n index.ndx -o nvt.tpr -maxwarn 2
"$GMX" mdrun -deffnm nvt

"$GMX" grompp -f npt.mdp -c nvt.gro -t nvt.cpt -p topol.top -n index.ndx -o npt.tpr -maxwarn 2
"$GMX" mdrun -deffnm npt

# The relaxed patch, with water removed, is what gets tiled.
echo "The equilibrated patch is npt.gro."
echo "Check the area per lipid before using it:"
echo "  membranebuilder report npt.gro --lipids {lipid_names}"
"""


def write_topology_skeleton(path, counts: dict[str, int], *, force_field: str = "charmm36.ff") -> None:
    """Write a topol.top that names the molecules and their counts.

    The include lines for the lipid topologies are left for the user, with a
    comment saying so, because a lipid's parameters belong to the force field
    being used and guessing them here would be the kind of silent default that
    makes a simulation wrong without complaint.
    """
    lines = [
        "; Topology for a bilayer patch built by membranebuilder.",
        "; Add the include line for each lipid below before running grompp.",
        "",
        f'#include "{force_field}/forcefield.itp"',
        "; #include \"path/to/<lipid>.itp\"   <- one line per lipid type",
        f'#include "{force_field}/tip3p.itp"',
        f'#include "{force_field}/ions.itp"',
        "",
        "[ system ]",
        "bilayer patch",
        "",
        "[ molecules ]",
    ]
    for name, count in sorted(counts.items()):
        lines.append(f"{name:<10s} {count:d}")
    lines.append("; SOL and ions are appended by gmx solvate and gmx genion")
    Path(path).write_text("\n".join(lines) + "\n")


def prepare_relaxation(
    directory,
    patch: Structure,
    counts: dict[str, int],
    *,
    temperature: float = 303.15,
    npt_steps: int = 5_000_000,
    seed: int = 1,
    force_field: str = "charmm36.ff",
) -> Path:
    """Write everything a GROMACS equilibration of the patch needs.

    Returns the directory.  Run `run.sh` in it, on a cluster if you like; the
    patch is small, so an equilibration of 10 ns is hours on a few cores, and
    it is run once per composition.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)

    write_gro(directory / "patch.gro", patch, title="bilayer patch, before relaxation")
    write_pdb(directory / "patch.pdb", patch, remark="bilayer patch, before relaxation")

    (directory / "minimize.mdp").write_text(MINIMIZE)
    (directory / "nvt.mdp").write_text(
        EQUILIBRATE_NVT.format(temperature=f"{temperature:g}", seed=seed)
    )
    (directory / "npt.mdp").write_text(
        EQUILIBRATE_NPT.format(temperature=f"{temperature:g}", steps=npt_steps)
    )
    write_topology_skeleton(directory / "topol.top", counts, force_field=force_field)

    box = patch.box
    script = directory / "run.sh"
    script.write_text(
        RUN_SCRIPT.format(
            box_x=box[0] / 10.0,
            box_y=box[1] / 10.0,
            box_z=box[2] / 10.0,
            lipid_names=" ".join(sorted(counts)),
        )
    )
    os.chmod(script, 0o755)

    (directory / "README.txt").write_text(
        "Equilibration of a bilayer patch.\n\n"
        "The patch here was built with more area per lipid than a membrane has, so that\n"
        "no two atoms start on top of each other. The run in run.sh lets it shrink under\n"
        "lateral pressure; npt.gro at the end is the patch to tile.\n\n"
        "You must supply a topology for each lipid and add the include line to topol.top.\n"
        "You also need an index.ndx with the groups MEMB and SOLV, for example\n"
        "  gmx make_ndx -f em.gro -o index.ndx\n"
        "and then combine the lipid groups into MEMB and water plus ions into SOLV.\n"
    )
    return directory
