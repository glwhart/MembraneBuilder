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

## 17 December 2026: everything finished

| run | starts at | area per lipid | note |
|---|---|---|---|
| dry | 66 Å² | 64.69 ± 0.86 Å² | |
| hybrid | 66 Å² | 64.42 ± 1.40 Å² | |
| wet | 66 Å² | 63.98 ± 1.18 Å² | |
| from above | 80 Å² | 64.47 ± 0.56 Å² | |
| from below | 55 Å² | 65.59 ± 1.67 Å² | |
| tiled 3×3, 1620 lipids | the relaxed patch | 63.72 ± 0.22 Å² | planes 39.2 Å apart |
| POPE:POPG 3:1, 44 K⁺ | 70 Å² | 56.15 ± 1.24 Å² | |

Means over the last quarter of each run, 40 or 60 ns.

**The area is the force field's.** A patch compressed to 80 Å² and one driven to
55 arrive within a quarter of an angstrom squared of each other and of the three
that were handed 66. Nothing about where the compression stopped survives into the
answer.

**Tiling holds.** Nine copies of the relaxed patch, 1,620 lipids, hold 63.72 Å²
against the patch's 64.69, inside the patch's own fluctuation. The fluctuation
itself falls from 0.86 to 0.22 Å², which is the factor of three that nine times as
many lipids should give. All 1,620 lipids keep one handedness and the closest
heavy-atom pair is 2.39 Å.

**The mixture lands on the published value.** CHARMM36 puts POPE:POPG 3:1 near
57 Å² (Simulating Bacterial Membrane Models at the Atomistic Level, JCTC 2024);
this run gives 56.15. Counterions and two topologies both worked the first time.

### How long the run has to be, which depends on the lipid

POPC is flat from the first nanosecond. POPE:POPG is not:

```
 5-10 ns   62.20 Å²
10-20 ns   58.04
20-30 ns   55.25
30-40 ns   56.14
```

It takes about 25 ns to arrive. Phosphatidylethanolamine headgroups hydrogen-bond
to each other and the bilayer tightens slowly, so the equilibration a composition
needs is a property of that composition. The cost figure has to be quoted per
composition and measured, not assumed from POPC.

## Still open


- Whether a tiled membrane holds the patch's area. The 3×3 tiling of the relaxed
  patch, about 1,600 lipids, is queued behind the run that produces the patch.
- A protein in the hole: whether the lipids seal against it and what the area does
  near it.
- How short the barostat run can be. This is the whole cost argument and it is
  still set by a guess.

## 18 December 2026: the published program and this one, side by side

Both builders were run on the same node, an AMD EPYC 7763, building the same
thing: a pure POPC membrane of a given footprint with KcsA in the middle of it.
The published program places every lipid on a grid after squeezing it to 70% of
its width in the plane; this one lays down copies of one equilibrated patch.

| footprint | published | ours | lipids, published | lipids, ours |
|---|---|---|---|---|
| 150 Å | 13.5 s | 2.8 s | 784 | 644 |
| 200 Å | 20.7 s | 3.7 s | 1,328 | 1,542 |
| 300 Å | 41.5 s | 5.2 s | 3,164 | 2,804 |
| 400 Å | 69.2 s | 9.1 s | 5,712 | 6,404 |

Both are linear in the number of lipids. Most of our nine seconds at 400 Å is
writing a 68 MB PDB rather than placing anything, so the factor of eight is a
floor on the difference, not a measure of the placement itself.

Speed is not where the two differ. Density and clearance are:

| footprint | A²/lipid, published | A²/lipid, ours | closest lipid pair, published | ours |
|---|---|---|---|---|
| 100 Å | 49.6 | 74.4 | 1.48 Å | 2.68 Å |
| 200 Å | 56.9 | 68.7 | 1.48 Å | 2.68 Å |
| 300 Å | 55.1 | 66.6 | 1.48 Å | 2.68 Å |
| 400 Å | 55.0 | 65.0 | 1.48 Å | 2.68 Å |

The area is the phosphate bounding box of each leaflet divided by the number of
phosphates in it, measured the same way for both. It leaves out the half spacing
at each edge, so it reads high, by about 5% at 400 Å and more at 100 Å. Read that
way, the published program sits near 55 Å² where experiment puts POPC at 64
(Kučerka 2011), which is the same number Gus measured in December from the
defaults. Ours reads 65.0 at 400 Å against the patch's own 63.1.

The closest pair is between heavy atoms of two different lipids. The published
program leaves two of them 1.48 Å apart, shorter than a carbon-carbon bond, at
every size, because the grid spacing is fixed and does not depend on the
footprint. Ours leaves 2.68 Å at every size, which is the equilibrated patch's
own minimum and cannot be made worse by tiling. The closest lipid atom to the
protein is 2.40 Å in ours by construction, and between 2.2 and 5.2 Å in the
published program depending on where the bounding rectangle happens to fall.

## 18 December 2026: what one tile costs to relax, against how big it is

Six patches, built the same way and taken through the same pipeline one after
another on one V100. The rate is from the constant-pressure run at the end, cut
to half a nanosecond here because what is wanted is the rate and not the answer.
The wall clock is the whole pipeline: minimize, compress in stages, solvate,
warm, then that half nanosecond.

| lipids | atoms | ns/day | pipeline | atoms × ns/day |
|---|---|---|---|---|
| 32 | — | — | died in the GPU | — |
| 48 | — | — | died in the GPU | — |
| 72 | 28,119 | 414 | 19 min | 11.6 M |
| 128 | 48,595 | 253 | 23 min | 12.3 M |
| 180 | 69,840 | 187 | 34 min | 13.1 M |
| 264 | 104,040 | 129 | 47 min | 13.4 M |

The last column is the test of linearity. If the cost per atom were constant it
would be constant too. It rises by 15% across a range of 3.7 in size, which is
the GPU being kept busier by the larger tiles. So over this range the
relaxation is linear in atoms to within 15%, and halving the tile's footprint
very nearly halves the wall clock the equilibration takes.

Most of a tile is water. The 180-lipid tile is 69,840 atoms of which 45,720 are
water, because the slab's thickness is set by hydration while its footprint is
what shrinking changes, so atoms fall with the area and nothing else.

The two smallest tiles, 32 and 48 lipids, both stopped during the dry
compression with a CUDA illegal memory access rather than a GROMACS error, so
what failed was the run and not obviously the idea. They are being repeated
with the integrator on the host.

## 18 December 2026: PACKMOL on the same bilayers

Pure POPC, no protein, packed at the experimental 64 Å² per lipid with the
standard leaflet constraints and PACKMOL's default 2.0 Å tolerance.

| footprint | lipids | time | verdict |
|---|---|---|---|
| 100 Å | 312 | 41 min | ended without perfect packing |
| 150 Å | 704 | 81 min | ended without perfect packing |

Both wrote a structure, because PACKMOL writes the best solution it found
whether or not that solution meets the tolerance, and both printed its advice
for the case: raise nloop and run again. That is the loop the paper describes,
and here it starts at 312 lipids and 41 minutes, on a membrane a twentieth the
footprint of the one this method is for.

Two runs are open on that. One repeats the 100 Å bilayer with four and eight
times the search, to see whether more searching fixes it. The other gives a
400 Å bilayer four times the search and a week of wall clock.

## 19 December 2026: how big the tile should be

The same six patches, this time taken all the way through on an L40S with the
constant-pressure run at its full 25 ns, which is what a tile really costs.

| lipids | atoms | ns/day | the 25 ns run | A²/lipid | phosphate planes | closest pair |
|---|---|---|---|---|---|---|
| 32 | 12,328 | 1,563 | 23 min | 67.3 | 37.5 Å | 2.42 Å |
| 48 | — | — | crashed | — | — | — |
| 72 | — | — | never hydrated | — | — | — |
| 128 | 48,817 | 587 | 61 min | 65.4 | 38.3 Å | 2.46 Å |
| 180 | 69,759 | 430 | 84 min | 64.2 | 38.9 Å | 2.45 Å |
| 264 | 103,623 | 309 | 116 min | 65.5 | 38.4 Å | 2.43 Å |

Three things come out of it.

The answer converges by 128 lipids. At 128, 180 and 264 the area per lipid is
65.4, 64.2 and 65.5 Å² and the phosphate planes are 38.3, 38.9 and 38.4 Å
apart, all inside the experimental 64.3 ± 1.3 Å² (Kučerka 2011). The 32-lipid
tile gives 67.3 Å², three above the converged value and outside that band,
which is the finite-size error a box that small is expected to have.

A smaller tile does save wall clock, but less than its size suggests. Going
from 128 lipids to 32 takes four times as many atoms out and cuts the run from
61 minutes to 23, a factor of 2.7. The reason is that the GPU stops being given
enough work to fill a step: atoms times ns/day is 28.7, 30.0 and 32.1 million at
128, 180 and 264 lipids and only 19.3 million at 32. So the shortfall is real,
and it is a caveat on shrinking the tile rather than a reason to grow it. In
wall clock the big tile costs more, 116 minutes against 23.

Below 128 lipids the pipeline is not reliable. The 48-lipid tile stopped during
a dry compression stage with a CUDA illegal memory access, on the L40S under
GROMACS 2025.3 and again on a V100 under 2024.3 with the integrator moved to
the host, so it is the small box rather than one machine. The 72-lipid tile ran
to the end but came out with 92 water molecules in it, because the dry patch at
that size is thin enough that taking the water out of the core takes nearly all
of it, and the result is an interdigitated bilayer at 57.5 Å² with its
phosphate planes 31.9 Å apart and leaflets of 39 and 33.

So the tile should be at least 128 lipids, and 180 is the size we use. The
whole range costs between 20 minutes and 2 hours of one GPU, once per
composition, which is small next to everything else in setting up a run, so the
size should be chosen on the density and the period rather than on the clock.
Going larger costs proportionally more wall clock and buys only a longer period
in the finished membrane, and we have no measurement saying we need one.

## 19 December 2026: what PACKMOL hands back

The structures from the runs above, measured the same way as everything else.

| footprint | lipids | search | time | verdict | A²/lipid | closest pair |
|---|---|---|---|---|---|---|
| 100 Å | 312 | default | 41 min | no perfect packing | 62.7 | 0.48 Å |
| 100 Å | 312 | 4× | 21 min | no perfect packing | 62.9 | 0.38 Å |
| 100 Å | 312 | 8× | 42 min | no perfect packing | 62.7 | 0.48 Å |
| 150 Å | 704 | default | 81 min | no perfect packing | 64.9 | 0.34 Å |
| 200 Å | 1,250 | default | 4 h, stopped | no structure finished | 64.4 | 0.15 Å |

The density is right, which is the thing PACKMOL is good at and the thing the
grid route gets wrong. What it cannot do is the other half. Two heavy atoms of
different lipids end up between 0.15 and 0.48 Å apart, which is not a close
contact but two atoms in the same place, and nothing that starts there survives
a minimization. PACKMOL knows it has failed and says so, writes its best
attempt anyway, and advises raising nloop and running again. Taking that advice
at four and eight times the search changed the closest contact from 0.48 Å to
0.38 and back to 0.48. The loop does not converge, and that is the cost the
paper is really describing.

For comparison, on the same measure, the published grid program leaves 1.48 Å
and this one leaves 2.68 Å.

PACKMOL-Memgen is installed on the cluster and could not be run. Corrected on
23 December: the executable bit is set. What stops it is its first line, which
names a Python inside another user's conda environment that we have no
permission to read, so it exits before any of its own code runs. The package
itself is readable, so it runs under an interpreter of our own (see
`memgen/memgen_run.sh`). A 40 Angstrom test bilayer builds in under two
minutes and its closest pair of heavy atoms from different residues is
1.90 Angstroms, against 2.68 for ours and 0.15 to 0.48 for PACKMOL. The five
footprints are queued as job 16663366, with the same four-hour cap per size
that PACKMOL was given.

## 19 December 2026: the first minimization

The membranes from all three builders at a 200 Å footprint, the lipids kept and
everything else thrown away, the same steepest descents for each, on CPU.

| builder | lipids | steps | potential energy | ended |
|---|---|---|---|---|
| this one | 1,542 | 8 | 4.6 × 10⁴ kJ/mol | converged, Fmax < 1000 |
| the grid program | 1,328 | 372 | 4.5 × 10⁵ kJ/mol | converged, Fmax < 1000 |
| PACKMOL | 1,250 | 11 | 2.8 × 10¹⁷ kJ/mol | stalled at machine precision |

Our membrane is already a minimum: eight steps and it is there, because the
lipids are the ones the patch equilibrated and tiling does not move them
relative to each other. The grid program's needs 372 steps and settles an order
of magnitude higher, which is the squeezed bonds relaxing. PACKMOL's cannot be
minimized at all. Two atoms a fifth of an angstrom apart put the energy at
10¹⁷ kJ/mol, where the forces are large enough that a step of any size
overshoots, so the minimizer stops against machine precision with the overlap
still there. That is the structure that kills the run, measured.

## 19 December 2026: PACKMOL on a membrane the size we need

The 400 Å bilayer, 5,000 lipids, with four times the default search, ran for
4 hours 53 minutes and ended without perfect packing. It stopped on its own
rather than running out of wall clock, so more time would not have helped. Four
footprints, from 100 Å to 400 Å, and it never once satisfied its own tolerance.

## 23 December 2026: how bad does one overlap have to be? (job 16668292)

We had been saying that a structure with heavy atoms a few tenths of an
angstrom apart cannot be minimized, and drawing the line at 2 Å because that is
PACKMOL's default packing tolerance. That is a setting in a packer, not a
measurement of anything. This measures it. One of our own 200 Å membranes,
1,542 lipids, with a single lipid translated rigidly along the line joining its
closest external pair until that pair sits at a chosen separation. Nothing else
differs between the runs: same steepest descents, same force field, same box.

| separation | steps | ended | final Fmax (kJ/mol/nm) |
|---|---|---|---|
| 0.2 Å | 76 | converged | 984 |
| 0.4 Å | 128 | converged | 801 |
| 0.6 Å | 77 | converged | 616 |
| 0.8 Å | 63 | converged | 669 |
| 1.0 Å | 45 | converged | 866 |
| 1.2 Å | 47 | converged | 991 |
| 1.4 Å | 45 | converged | 791 |
| 1.6 Å | 75 | converged | 669 |
| 1.8 Å | 39 | converged | 896 |
| 2.0 Å | 44 | converged | 722 |
| 2.4 Å | 56 | converged | 923 |

Every one converged, and the cost does not grow as the overlap gets worse. The
2 Å threshold we had been quoting is not where anything happens.

The reason is in how GROMACS takes a steepest-descents step. The displacement
is scaled by the largest force in the system, so a huge force does not produce
a huge move. It produces a bounded move of the one atom that has it, while
everything else stays put. One atom pressed into another has somewhere to go,
the step that takes it there lowers the energy, and the minimizer keeps the
step size it had.

Two things this does not show, and neither should be claimed from it. The lipid
was moved at most 2.7 Å as a rigid body, so the test says nothing about lipids
that are interlocked rather than merely too close. POPC has no ring, so there is
no hard topological trap here of the kind cholesterol allows, but a tail laid
between another lipid's two tails still has to be pulled back out, and a
minimizer going downhill will not do that. And this is one overlap in an
otherwise relaxed membrane, where some direction always relieves it. That is not
the situation a packer leaves.

## 24 December 2026: how many overlaps does it take? (jobs 16688530, 16689153)

The companion test. Hold the separation at 0.5 Å, which the single-lipid run
fixed in 77 steps, and raise the count: 1, 3, 10, 30, 100, 300, 700 and 1,500
lipids of the same 1,542 squeezed rigidly against a neighbor. Then fill in the
plane, with 30, 300 and 1,500 lipids at 0.3, 0.2 and 0.1 Å as well, because the
structures that actually failed had their closest pairs at a tenth of an
angstrom rather than a half.

Note that squeezing one lipid makes more than one bad contact. The lipid slides
in as a rigid body, so its whole flank arrives at once: one lipid gives 8 pairs
closer than 2 Å, and the count stays near 8 per lipid as more are moved.

First five points, from job 16688530 before it was resubmitted:

| lipids moved | pairs < 2 Å | steps | ended | pairs < 2 Å after |
|---|---|---|---|---|
| 1 | 8 | 338 | converged | 0 |
| 3 | 24 | 309 | converged | 0 |
| 10 | 84 | 224 | converged | 0 |
| 30 | 247 | 501 | converged | 0 |
| 100 | 931 | 493 | converged | 0 |

931 bad pairs is twice what PACKMOL leaves at a 100 Å footprint, and the
minimizer clears all of them in under 500 steps and 36 seconds. So count alone
does not explain the failures either, at least not at this severity. The
structures that stalled had closest pairs at 0.28 Å and 0.15 Å, not 0.5, and
the boundary has to lie somewhere between 931 pairs at 0.5 Å, which is fine,
and PACKMOL's 1,871 pairs at 0.28 Å, which is not.

Job 16688530 was cancelled and resubmitted as 16689153 with the whole sweep in
one script, after the squeeze step turned out to take 18 minutes for 100 lipids.
It was copying the 2 MB heavy-atom array once per neighbor examined.

The real-world version of the same question is already running: PACKMOL-Memgen's
own route at a 400 Å footprint, job 16675102, which starts from 7,305 bad pairs
at 0.09 Å.

### The sweep, and why it did not measure what it was built to measure

| lipids moved | target | worst pair reached | pairs < 2 Å | steps | ended | pairs < 2 Å after |
|---|---|---|---|---|---|---|
| 1 | 0.5 Å | 0.500 Å | 8 | 338 | converged | 0 |
| 3 | 0.5 Å | 0.500 Å | 24 | 309 | converged | 0 |
| 10 | 0.5 Å | 0.500 Å | 84 | 224 | converged | 0 |
| 30 | 0.5 Å | 0.500 Å | 247 | 501 | converged | 0 |
| 100 | 0.5 Å | 0.500 Å | 931 | 493 | converged | 0 |
| 300 | 0.5 Å | 0.081 Å | 3,208 | 11 | machine precision | 3,209 |
| 700 | 0.5 Å | 0.079 Å | 7,831 | 11 | machine precision | 7,831 |
| 1,500 | 0.5 Å | 0.045 Å | 16,281 | 11 | machine precision | 16,256 |
| 30 | 0.3 Å | 0.300 Å | 351 | 359 | converged | 0 |
| 300 | 0.3 Å | 0.029 Å | 3,966 | 11 | machine precision | 3,969 |
| 1,500 | 0.3 Å | 0.027 Å | 18,753 | 11 | machine precision | 18,735 |
| 30 | 0.2 Å | 0.200 Å | 406 | 602 | converged | 0 |
| 300 | 0.2 Å | 0.013 Å | 4,332 | 11 | machine precision | 4,335 |
| 1,500 | 0.2 Å | 0.012 Å | 19,778 | 11 | machine precision | 19,778 |
| 30 | 0.1 Å | 0.100 Å | 450 | 11 | machine precision | 450 |
| 300 | 0.1 Å | 0.003 Å | 4,753 | 11 | machine precision | — |
| 1,500 | 0.1 Å | 0.003 Å | 20,806 | 11 | machine precision | — |

The design has a flaw. Lipids were drawn from the slab nearest the midplane, so
once a few hundred of them were moving they ran into each other and the worst
pair fell far below the target. The count and the severity therefore rose
together and the sweep cannot separate them.

What it does show is that the worst pair, not the count, predicts every row. Every
structure whose worst pair reached 0.2 Å or more converged and came out with
nothing closer than 2 Å. Every structure at 0.1 Å or below stopped in 11 steps
with the count unchanged, including the one with only 450 bad pairs. The
minimizer did not partly fix those. It did not move at all.

That inverts what we had been saying, and it is the opposite of what the new
figure's second panel argues. It also explains the eleven-point test: that run
stopped at 0.2 Å, which is the last separation that works.

Job 16689834 separates the two properly, holding the worst pair at 0.3 and 0.2 Å
while the count runs to the whole membrane, and walking one lipid from 0.20 Å
down to 0.09 Å to find the edge.

### 24 December: PACKMOL-Memgen's full route at 400 Å (job 16675102)

It worked, and it undercuts the threshold above.

| | lipids | heavy atoms | closest | pairs < 2 Å |
|---|---|---|---|---|
| as packed | 4,776 | 248,352 | 0.09 Å | 7,305 |
| after sander | 4,776 | 248,352 | 1.02 Å | 3 |

A structure with 7,305 bad pairs and a 0.09 Å worst contact, which stops GROMACS
steepest descents in 11 steps, is repaired by sander. So the 0.1 to 0.2 Å edge
measured above belongs to a minimizer and not to a membrane, and nothing in the
note may say that a packed structure cannot be repaired.

### 24 December: the boundary, with the two variables separated (job 16689834)

Lipids drawn from the whole membrane this time, and a move undone whenever it
would take any pair below the target, so the worst contact is the target by
construction and only the count changes.

| worst pair | pairs < 2 Å | steps | ended | pairs < 2 Å after |
|---|---|---|---|---|
| 0.30 Å | 1,357 | 1,593 | converged | 0 |
| 0.30 Å | 4,518 | 11 | machine precision | 4,510 |
| 0.30 Å | 12,515 | 11 | machine precision | 12,527 |
| 0.20 Å | 1,492 | 1,382 | converged | 0 |
| 0.20 Å | 4,921 | 11 | machine precision | 4,918 |
| 0.20 Å | 13,475 | 11 | machine precision | 13,475 |

And one lipid moved, which makes 13 to 17 bad pairs, walked down to the edge:

| worst pair | steps | ended |
|---|---|---|
| 0.20 Å | 85 | converged |
| 0.18 Å | 300 | converged |
| 0.16 Å | 108 | converged |
| 0.14 Å | 137 | converged |
| 0.12 Å | 11 | machine precision |
| 0.10 Å | 11 | machine precision |
| 0.09 Å | 11 | machine precision |

Both variables matter and the boundary is a curve. With a dozen bad contacts it
runs between 0.12 and 0.14 Å. With fifteen hundred the membrane still repairs at
0.2 Å. With forty-five hundred it fails at 0.3 Å, a separation that is harmless
on its own.

The two trade off because these are per-atom forces. One atom squeezed from one
side has a force that single precision can hold. Raise the count and atoms start
being squeezed from several sides at once, and the sum overflows.

### 24 December: the stall is an overflow, not a line search (job 16689872)

Every stalled run reports `Maximum force = inf`. The three structures that
stopped were given a first step ten times larger, fifty times larger, a hundred
times smaller, and the l-bfgs minimizer in place of steepest descents. All twelve
runs ended the same way, at machine precision with the force still infinite and
not one atom moved.

So this is not a minimizer that needs tuning. The force overflows single
precision before any minimizer sees it, and no setting in an .mdp file recovers
from that. There is no double-precision GROMACS on the cluster to test against,
and sander, which is double precision, repairs the 400 Å memgen membrane from
0.09 Å. That is the whole of the explanation. A packed bilayer is repairable, and
the standard GROMACS route is the thing that cannot repair it.

## 29 December 2026: how long a tiled membrane goes on looking tiled (no new runs)

The Conclusion says the copies are identical when the large system starts, so the
configuration carries an artificial periodicity at the patch's width, and that thermal motion
removes it. We had never measured how long that takes. Two 100 ns runs from 20 December were
sitting unanalyzed in `~/membranebuilder/period`: `run128`, 1,152 POPC tiled 3x3 from a
128-lipid patch, 414,042 atoms, and `run264`, 1,056 POPC tiled 2x2 from a 264-lipid patch,
393,828 atoms. Both completed the full 100 ns.

**The measurement.** Fold every phosphorus into one tile and the copies of a lipid land on top
of each other, because they started as copies. As the run goes on they wander apart, and when
they are indistinguishable from unrelated lipids the membrane has forgotten it was tiled. The
measure is the mean resultant length of the copies' phases,

    R = | mean over the copies of exp(2 pi i n x / Lx) |

averaged over the lipids of one tile and over x and y, with n the number of tiles across. R is
1 when the copies coincide and falls to what n^2 random phases give, 0.297 for nine copies and
0.450 for four. Which lipids are copies of each other comes from the order tiling writes them
in, one whole tile after another; checked at the first frame, where the copies still coincide
to R = 0.967 and R = 0.990.

**It lasts about as long as the run.**

| time | run128, 3x3, 6.4 nm tiles | run264, 2x2, 9.2 nm tiles |
|---|---|---|
| 0 | 1.00 | 1.00 |
| 1 ns | 0.99 | 0.99 |
| 10 ns | 0.90 | 0.95 |
| 25 ns | 0.73 | 0.85 |
| 50 ns | 0.54 | 0.67 |
| 100 ns | 0.32 | 0.51 |

(normalized so that 1 is the start and 0 is unrelated lipids). An exponential fit gives a decay
time of 91 ns for the 6.4 nm tiles and 157 ns for the 9.2 nm tiles. Neither reaches the random
value inside 100 ns.

**Why it is slow, and why the larger patch is slower.** Nothing can erase the memory faster
than lipids diffuse. Two copies of a lipid have to move an appreciable fraction of a tile apart
before their phases separate, and a bigger tile needs a bigger displacement, so the 9.2 nm
tiling decays more slowly than the 6.4 nm one. This is a property of the lipid, not of the
builder, and no change to the method would speed it up.

**What it means for the paper.** "Thermal motion removes it" is true but is not the whole
truth, and on its own it reads as though the periodicity is gone by the time production starts.
It is not: after 100 ns a third to a half of it is still there. Anything read off lipid
positions inside the first hundred nanoseconds is not independent across tiles. The Conclusion
has to say so, and should say what to do about it, which is to discard that stretch or to use
a patch wider than the feature being measured.

Scripts: `period/tilemem.sh` extracts the phosphorus tracks and the box, `period/tiledecay.py`
does the measurement and writes `tiledecay_run128.npz` and `tiledecay_run264.npz`.
