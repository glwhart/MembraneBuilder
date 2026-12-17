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

## Still open

- Whether the barostat found 65 Å² or the compression put it there. Two runs start
  far from it, one at 80 Å² and one at 55 Å², and converge or they do not.
- Whether a tiled membrane holds the patch's area.
- The bacterial inner membrane, POPE and POPG three to one, which is the
  composition the T4SS sits in.
