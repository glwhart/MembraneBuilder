# membranebuilder

Build a membrane of millions of atoms by relaxing one small patch and copying it.

## Why this way

A membrane is easy to make badly. Stack lipid templates on a grid until the box
is full and the result has the right number of lipids and nothing else right:
atoms sit on top of each other, the area per lipid is whatever the grid spacing
happened to be, and the simulation has to spend its first nanoseconds undoing
the construction. Squeeze the lipids to make more of them fit and every bond
with an in-plane component starts short, which the minimizer then has to pay
off.

The way out is to notice that a membrane is the same thing everywhere. What has
to be got right is one patch of it, a few hundred lipids, and that patch is
small enough to equilibrate properly. Once it has found its own area per lipid
and thickness under lateral pressure, copies of it laid side by side are a
membrane of any size, already relaxed, with no seam: the patch is periodic, so
a copy meets its neighbor exactly as the patch meets its own image.

So the method is three steps.

1. **Place** a few hundred lipids in a small periodic patch, with more area each
   than a membrane really has, so that no two atoms start on top of each other.
2. **Relax** that patch in a short GROMACS run with semiisotropic pressure
   coupling. The box shrinks in the plane until the lipids are as close as they
   want to be. The area per lipid at the end is a measurement, not a setting.
3. **Tile** the relaxed patch to the size wanted, and cut a hole in it for the
   protein, on the protein's own atoms.

Steps 1 and 3 are this package and take seconds. Step 2 is a GROMACS run whose
inputs this package writes; it costs hours, once per lipid composition, and
every membrane built from that patch inherits the result.

## What it refuses to do

**It never reflects a molecule.** Turning a lipid upside down for the lower
leaflet by negating z is a reflection, and a reflection exchanges the two mirror
images of every stereocenter: glycerol C2 in a phospholipid, all eight centers
of cholesterol. The force field does not put them back, and a leaflet of
mirror-image lipids meets a protein differently from a real one. The correct
operation is a rotation by 180° about x, and every matrix that reaches a
molecule in this package is checked for a determinant of +1 first
(`geometry.assert_proper`).

**It never scales a lipid.** A lipid in the finished membrane is a rigid copy of
the molecule in its template file. The room it needs comes from the box, and the
equilibration run takes the room back.

**It never writes a number too wide for its column.** The PDB format gives the
atom serial five columns and the residue number four. A membrane of more than
9999 lipids overflows the residue field, and everything after it on the line
moves right, so a reader going by columns returns wrong coordinates. Both
numbers are wrapped here, as GROMACS does, and a test builds a membrane of
40,000 residues and reads every line back by column.

## Install

```
pip install -e .
```

It needs numpy and scipy, and GROMACS for the relaxation step.

## Use

Build a patch and the GROMACS inputs for its equilibration:

```
membranebuilder patch --lipid POPC.pdb --ratio 1 \
    --box 70 --area 80 -o patch.pdb --prepare-relaxation relax/
```

A mixture, and an asymmetric one:

```
membranebuilder patch --lipid POPC.pdb --ratio 7 --lipid CHL1.pdb --ratio 3 \
    --lower-ratio 9 --lower-ratio 1 -o patch.pdb
```

Then run `relax/run.sh`, which needs a topology for each lipid; this package
does not make force-field parameters. The equilibrated patch, `npt.gro`, is what
gets tiled.

Measure a patch before using it:

```
membranebuilder report patch.pdb --lipids POPC \
    --chiral-center POPC C2 O21 C1 C3
```

Build the finished system, and the inputs to equilibrate it:

```
membranebuilder build relax/npt.gro --size 900 \
    --protein channel.pdb --protein-z -2 -o system.pdb \
    --prepare-run system/ --relaxation relax/
```

`system/` then holds the tiled membrane, the lipid topologies the patch was
relaxed with, the mdp files and a script. The script puts the protein through
pdb2gmx, adds the membrane to the topology pdb2gmx wrote, joins the two
coordinate files in the order the topology gives, solvates, adds counterions,
and equilibrates with the protein restrained and then released. Nothing in it
has to be assembled by hand, which matters more than it sounds: a GROMACS
topology is a list of molecule counts, and grompp pairs it with the coordinates
by position alone, so a membrane whose molecule list is written out by hand is
one transposition away from being simulated as a different membrane.

The patch's own water and counterions are left behind when it is tiled. The box
grows taller to hold the protein, so the water has to be topped up either way,
and leaving it out gives a molecule list anyone can read. Pass `--keep-solvent`
to tile them too.

## What it reports

Every build prints what it made, because a builder that reports nothing leaves
the user to find out from the simulation whether the start was any good:

```
patch 70.0 x 70.0 x 101.3 A, 112 lipids (POPC 112), 87.5 A^2 per lipid before
relaxation, closest heavy-atom pair 2.00 A, 0 sites left empty, 2 passes

system 910.0 x 910.0 x 101.3 A from 13 x 13 copies of the patch, 18928 lipids,
2536352 atoms, closest pair of lipid heavy atoms 2.04 A
```

## Speed

On one core of a 2019 Mac Pro, with a 70 Å POPC patch of 112 lipids: the patch
is placed in 0.1 s, a 910 Å membrane of 18,928 lipids and 2.5 million atoms is
tiled in 2 s, and written as a PDB in 22 s. The equilibration of the patch is
the only expensive step, and it is paid once per composition.

## What it does not do

- It does not generate force-field parameters. A lipid topology has to come from
  the force field you intend to simulate with.
- It does not check for a lipid tail threaded through a ring (a cholesterol
  ring, an aromatic side chain). A patch built at 80 Å² and relaxed is unlikely
  to have one, but it is not ruled out.
- It does not solvate or add ions. `gmx solvate` and `gmx genion` do that, and
  the scripts written by `--prepare-relaxation` and `--prepare-run` call them.
- It does not orient the protein. A membrane protein structure comes already
  oriented along the membrane normal, and guessing a new orientation would be
  worse than letting you give one with `--protein-z`.

## What the user should have to pay

The equilibration is the only expensive step, and it is once per lipid composition, not once per
system. So the common compositions should not cost the user anything at all: a library of relaxed
patches ships with the package, and building a membrane from one is seconds.

That also sets the comparison the method should be judged on. Time to place lipids is the wrong
measure, because a built membrane is not ready to simulate whichever way it was built: a CHARMM-GUI
system comes with its own equilibration protocol to run. The right measure is wall-clock from nothing
to a production-ready membrane of a given size, equilibration included. On that measure the saving is
not in the placing. It is that we relax a patch of 65,000 atoms where the conventional route relaxes
the whole system, which for a 14-million-atom membrane is 200 times more atoms.

## Where the record is

`RESULTS.md` holds the measurements, dated, with the conditions each was taken under.
`DECISIONS.md` holds what was decided and why, including the choices behind the paper.
Read the second one first if you are picking the branch up after being away.
