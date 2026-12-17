# What the method measures

Numbers from the runs, with the date they were taken. Written as they come in, so
the record is the file and not anybody's memory of it.

## 17 December 2026: the first three POPC patches

180 POPC lipids, CHARMM36 (July 2022 port), TIP3P, 303 K, semiisotropic pressure
coupling with the in-plane box free. The three runs differ in one number, when water
joins the compression, and in nothing else.

| run | water joins at | area per lipid | phosphate planes |
|---|---|---|---|
| dry | never, until the compression is over | 65.5 Å² | 38.0 Å |
| hybrid | 75 Å² per lipid | 64.0 Å² | 37.1 Å |
| wet | at once, 90 Å² per lipid | 65.0 Å² | 37.8 Å |

Area is the mean over the last fifth of the run; the planes are the peaks of the
phosphorus density along the normal.

Experiment puts POPC at 64 to 68 Å² and its phosphate planes 37 Å apart, and
CHARMM36 reproduces both. All three routes land there, so the choice between them
is not a choice about the answer. It is about how much of the run is spent getting
to it, and about how much water has to be taken back out of the core: the dry route
left 348 water molecules in the core at 66 Å², against 6,004 when the uncompressed
patch at 90 Å² was solvated.

The area is flat from the first nanosecond in all three runs, fluctuating between 63
and 66 Å² with no drift. Sixty nanoseconds was a guess and it is far more than this
needs.

### What the dry patch does not tell you

The compressed dry patch has its phosphate planes 27.8 Å apart, nine angstroms
thinner than the hydrated bilayer. The chains interdigitate across the midplane when
there is nothing holding the headgroups apart. Hydration recovers the full 38 Å, as
the volume arithmetic says it should: a hydrocarbon volume near 900 Å³ at 65 Å² per
lipid gives a core half-thickness of 13.8 Å.

## 17 December 2026: whether the barostat found the area or the compression set it

Every run above was compressed to 66 Å² before the barostat was switched on, and
every one stayed near 65. The number is right, but a reader is entitled to ask
which step produced it. Two more runs start far from the answer and are told
nothing else: one stops compressing at 80 Å² and the other is driven down to 55.

Partway through, from the half-nanosecond means:

```
from 80 Å²:  78.8  76.9  74.9  73.3  71.9  70.4  69.3  67.8  67.3  67.4  66.9
from 55 Å²:  56.4  57.7  58.2  59.0  60.4  61.0
```

One falls and the other climbs, and they are heading for the same place. The area
per lipid is the force field's, not the compression's.

## 17 December 2026: what the setup costs

Measured on one L40S, from the job starting to the barostat run beginning, for a
patch of 180 lipids and about 65,000 atoms.

| | stages | minimize, compress, solvate, warm |
|---|---|---|
| from 90 to 80 Å² | 3 | 9 minutes |
| from 90 to 70 Å², POPE:POPG with counterions | 5 | 8 minutes |
| from 90 to 55 Å² | 10 | 19 minutes |

A compression stage is 200 ps and costs about 80 seconds; the warm-up is 500 ps and
costs 200. Everything else is seconds. So a patch is ready for the barostat in
under twenty minutes however far it has to travel, and the barostat run is the only
remaining cost. The area is flat from the first nanosecond, so that run is minutes
rather than the hour the 60 ns we have been running takes.

This is the number the method should be judged on, and it is paid once per
composition. Building a membrane of any size from a relaxed patch is seconds.

## 17 December 2026: a bacterial inner membrane

POPE and POPG, three to one: 136 and 44 in a patch of 180, which is the composition
the T4SS sits in. Two things ran here for the first time. Each species got its own
topology from its own template, and genion put in 44 potassium ions against the 44
POPG charges, so the box is exactly neutral.

The templates had to be rebuilt first. The POPE and POPG files in circulation are
curled conformers, 19 to 23 Å tall and 5 Å wide, and a curled conformer sweeps a
disk of 80 Å² instead of a cylinder of 40. The builder cannot tile one into a
bilayer at any density: asked for 90 Å² it backed off to 130 and still left holes.
All three lipids carry the same chains, glycerol and phosphate under the same atom
names, so the extended conformer was taken from POPC for every shared atom, the
headgroup fitted onto it, and the result minimized against the force field. Both
are now 28 Å tall and under 4 Å wide, the same shape as the POPC template, with
every bond at its force-field length.

The area per lipid is a prediction here and not a setting. POPE runs near 59 Å² in
CHARMM36 and POPG near 65, so three to one should land around 61. The compression
stops at 70, well above that.

## Still open

- Whether a tiled membrane holds the patch's area. The 3×3 tiling of the relaxed
  patch, about 1,600 lipids, is queued behind the run that produces the patch.
- A protein in the hole: whether the lipids seal against it and what the area does
  near it.
- How short the barostat run can be. This is the whole cost argument and it is
  still set by a guess.
