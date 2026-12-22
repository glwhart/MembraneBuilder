"""GROMACS settings for the three runs the method needs.

The cutoff and electrostatics settings are the ones CHARMM36 is parameterized
with: a force switch between 10 and 12 angstroms on the van der Waals term and
particle-mesh Ewald beyond 12 for the electrostatics.  Changing them changes
the force field.
"""

from __future__ import annotations

_COMMON = """cutoff-scheme           = Verlet
coulombtype             = PME
rcoulomb                = 1.2
rvdw                    = 1.2
vdw-modifier            = force-switch
rvdw-switch             = 1.0
DispCorr                = no
pbc                     = xyz
"""

MINIMIZE = (
    """; steepest descent, to take the edge off the built structure
integrator              = steep
emtol                   = 200.0
emstep                  = 0.005
nsteps                  = 20000
"""
    + _COMMON
)

# One stage of the dry compression: the lipids have just been moved closer as
# rigid bodies and need to find a conformation at the new area.  No barostat,
# because the area is what we are setting; no water, so nothing can reach the
# core while the bilayer is still open.
COMPRESS = (
    """; relax the dry bilayer at a fixed area
integrator              = md
dt                      = 0.001
nsteps                  = {steps}
tcoupl                  = v-rescale
tc-grps                 = System
tau-t                   = 0.5
ref-t                   = {temperature}
pcoupl                  = no
gen-vel                 = {gen_vel}
gen-temp                = {temperature}
gen-seed                = {seed}
constraints             = h-bonds
constraint-algorithm    = LINCS
nstlist                 = 20
nstxout-compressed      = 0
"""
    + _COMMON
)

EQUILIBRATE_NVT = (
    """; warm the solvated patch at fixed volume
{define}integrator              = md
dt                      = 0.001
nsteps                  = {steps}
tcoupl                  = v-rescale
tc-grps                 = {groups}
tau-t                   = {taus}
ref-t                   = {refs}
pcoupl                  = no
gen-vel                 = yes
gen-temp                = {temperature}
gen-seed                = {seed}
constraints             = h-bonds
constraint-algorithm    = LINCS
nstxout-compressed      = 5000
"""
    + _COMMON
)

# The run that sets the area per lipid.  Semiisotropic coupling lets the box
# change in the plane and along the normal separately, which is what a membrane
# needs: the area is free while the pressure across the bilayer is held.  The
# area at the end is a result of this run, not a setting anywhere.
#
# Whoever sets {define} to -DPOSRES must also set {refcoord} to
# "refcoord-scaling = com".  Position restraints hold atoms to absolute
# reference coordinates, and if those references do not scale with the box,
# every contraction pulls the restrained atoms off them.  The restraint forces
# then push the pressure further down and the barostat contracts again.  We
# watched that collapse a 5.3-million-atom box: the per-step scaling went from
# 0.988 to 0.932 in two hundred steps and the run segfaulted.  grompp warns
# about it, but the warning arrives among others this protocol means to allow,
# and -maxwarn swallows the lot.
EQUILIBRATE_NPT = (
    """; the run that sets the area per lipid
{define}integrator              = md
dt                      = 0.002
nsteps                  = {steps}
tcoupl                  = v-rescale
tc-grps                 = {groups}
tau-t                   = {taus}
ref-t                   = {refs}
pcoupl                  = C-rescale
pcoupltype              = semiisotropic
tau-p                   = 5.0
ref-p                   = 1.0 1.0
compressibility         = 4.5e-5 4.5e-5
{refcoord}constraints             = h-bonds
constraint-algorithm    = LINCS
nstxout-compressed      = 5000
nstenergy               = 1000
"""
    + _COMMON
)


# One stage of the compression once water is present.  The area is ours to set,
# so the box is frozen in the plane by giving it zero compressibility there,
# while z and the water pressure are left to the barostat.  Shrinking in the
# plane with z held fixed would crush the water instead.
COMPRESS_WET = (
    """; relax the solvated bilayer at a fixed area, letting the thickness find itself
integrator              = md
dt                      = 0.001
nsteps                  = {steps}
tcoupl                  = v-rescale
tc-grps                 = {groups}
tau-t                   = 1.0 1.0
ref-t                   = {temperature} {temperature}
pcoupl                  = C-rescale
pcoupltype              = semiisotropic
tau-p                   = 2.0
ref-p                   = 1.0 1.0
compressibility         = 0 4.5e-5
gen-vel                 = yes
gen-temp                = {temperature}
gen-seed                = {seed}
constraints             = h-bonds
constraint-algorithm    = LINCS
nstlist                 = 20
nstxout-compressed      = 0
"""
    + _COMMON
)
