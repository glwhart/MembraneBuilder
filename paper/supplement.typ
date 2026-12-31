// Supplementary material for the MembraneBuilder applications note.
//
// Build:  typst compile --root . paper/supplement.typ paper/supplement.pdf
//
// Everything here is measured, and the measurements are recorded with their
// dates in RESULTS.md in the repository.

#set page(paper: "us-letter", margin: 1in, numbering: "S1")
#set text(font: ("Times New Roman", "Times", "Liberation Serif"), size: 11pt)
#set par(justify: true, leading: 0.65em, first-line-indent: 1.5em)
#show heading: it => block(above: 1.2em, below: 0.6em, text(size: 11pt, weight: "bold", it.body))
#set heading(numbering: "S1")
#show figure.caption: it => block(width: 100%, align(left, text(size: 9.5pt, it)))

#align(center)[
  #text(size: 13pt, weight: "bold")[
    Supplementary material for \
    MembraneBuilder: large lipid bilayers built by tiling one equilibrated patch
  ]
  #v(0.5em)
  #text(size: 11pt)[Cayson J. Hamilton and Gus L. W. Hart]
]

#v(1em)

= Simulation settings

Every run used GROMACS @Abraham:2015 with the CHARMM36 July 2022 port and TIP3P water at
303.15 K. Electrostatics were treated with particle-mesh Ewald at a 1.2 nm real-space cutoff.
Van der Waals interactions used a force switch between 1.0 and 1.2 nm with no dispersion
correction, the combination the CHARMM36 lipid parameters were fitted with @Klauda:2010. Bonds
to hydrogen were constrained with LINCS and the timestep was 2 fs. Temperature was held by
velocity rescaling and pressure by the C-rescale barostat, coupled semiisotropically at 1 bar
with the in-plane box free, so the membrane sets its own area. The input files are written by
the program and are in the repository.

= The area per lipid does not remember the compression

#figure(
  table(
    columns: (auto, auto, auto),
    align: (left, center, center),
    stroke: none,
    table.hline(),
    table.header[*Patch*][*Starting area (Å#super[2])*][*Equilibrated area (Å#super[2])*],
    table.hline(),
    [POPC, 180 lipids], [66], [64.7 ± 0.9],
    [POPC, 180 lipids], [66], [64.4 ± 1.4],
    [POPC, 180 lipids], [66], [64.0 ± 1.2],
    [POPC, 180 lipids], [80], [64.5 ± 0.6],
    [POPC, 180 lipids], [55], [65.6 ± 1.7],
    [POPC, 1,620 lipids, 3 × 3 tiling], [the relaxed patch], [63.7 ± 0.2],
    [POPE:POPG 3:1, 180 lipids], [70], [56.2 ± 1.2],
    table.hline(),
  ),
  caption: [Means and standard deviations over the last quarter of each run, 40 or 60 ns.
  Experiment puts POPC at 64.3 ± 1.3 Å#super[2] at this temperature @Kucerka:2011, and a
  published CHARMM36 study puts POPE:POPG 3:1 at 57.1 ± 0.6 Å#super[2] @BlancoGonzalez:2024.],
) <tab:areas>

= How large the patch should be

#figure(
  table(
    columns: (auto, auto, auto, auto, auto),
    align: (center, center, center, center, center),
    stroke: none,
    table.hline(),
    table.header[*Lipids*][*Atoms*][*ns/day*][*25 ns costs*][*Å#super[2] per lipid*],
    table.hline(),
    [32], [12,328], [1,563], [23 min], [67.3],
    [128], [48,817], [587], [61 min], [65.4],
    [180], [69,759], [430], [84 min], [64.2],
    [264], [103,623], [309], [116 min], [65.5],
    table.hline(),
  ),
  caption: [One L40S GPU, same protocol throughout. The three largest patches agree with each
  other and with experiment. The smallest is three Å#super[2] high and outside the experimental
  band, which is the finite-size error a box that small is expected to have. Two further sizes,
  48 and 72 lipids, did not complete: at that width the staged dry compression fails inside the
  GPU, and stripping water from the hydrophobic core of so thin a slab removes nearly all of
  it.],
) <tab:sizes>

A patch can also be too narrow for the molecules in it, and that sets the same floor as the
area does. Reassembling a lipid that the periodic box cut in two works by moving each atom to
the nearest image of the lipid's first atom, and that tells the two sides of the cut apart
only while the lipid is shorter than half the box. The 32-lipid patch is 32.8 Å square and a
POPC molecule reaches up to 28.6 Å, so 18 of its 32 lipids come back together wrongly. Tiled,
that patch reports a closest heavy-atom pair of 1.51 Å where the patch itself reports 2.68,
and nothing downstream can see why. At 128 lipids the box is 64.7 Å, no lipid reaches half of
it, and no atom is moved at all. The builder stops on a patch in the first state and says how
many of its molecules are in it.

= What the alternatives produce

PACKMOL @Martinez:2009 was given the standard leaflet constraints, a 2.0 Å tolerance, and the
experimental area per lipid. At every footprint it reported that it had ended without perfect
packing and wrote out the best structure it had found. That report is not by itself a failure.
PACKMOL-Memgen prints it at a 100 Å footprint too, and the structure is fine once its own
minimization has run.

@fig:scaling puts the routes side by side as the membrane grows. Build time is wall clock on
one AMD EPYC 7763 node. The contacts are counted with molecules identified by contiguous runs
of the residue field, because PDB residue numbers wrap at 9999 and a lipid in the Lipid21
convention is three bonded residues, so a count keyed on the residue number measures neither
the right molecules nor, in the second case, contacts between them at all.

#figure(
  image("/figures/scaling.svg", width: 100%),
  caption: [Building a POPC bilayer as the footprint grows. (a) Wall-clock build time. Laying
  down copies of a patch takes seconds and packing takes hours, but the comparison is only fair
  against the dashed line, the two GPU-hours the patch equilibration costs, which is paid once
  for a composition and not again for a larger membrane. The open circle is PACKMOL-Memgen's
  complete route, packing and topology and minimization together. (b) Pairs of heavy atoms
  belonging to two different lipids closer than 2 Å. Every route that searches leaves more of
  them as the membrane grows, faster than the area does, and the worst of them gets worse at
  the same time: PACKMOL's closest pair falls from 0.48 Å to 0.28 Å to 0.10 Å across these
  three footprints. Both are what @tab:boundary measures against. Tiling leaves no pair under
  2 Å at any size, because the lipids are the ones the patch equilibrated.],
) <fig:scaling>

#figure(
  table(
    columns: (auto, auto, auto, auto, auto),
    align: (center, center, center, center, center),
    stroke: none,
    table.hline(),
    table.header[*Footprint*][*Lipids*][*Search*][*Time*][*Closest pair (Å)*],
    table.hline(),
    [100 Å], [312], [default], [41 min], [0.48],
    [100 Å], [312], [4×], [21 min], [0.38],
    [100 Å], [312], [8×], [42 min], [0.48],
    [150 Å], [704], [default], [81 min], [0.34],
    [200 Å], [1,250], [default], [4 h], [0.15],
    [400 Å], [5,000], [4×], [4 h 53 min], [0.13],
    table.hline(),
  ),
  caption: [Searching harder does not help. The closest pair is the shortest distance between
  heavy atoms of two different lipids.],
) <tab:packmol>

The membranes from three builders were then put to the first test any built membrane has to
pass. The lipids were kept and everything else discarded, and the same steepest descents was
run on each.

#figure(
  table(
    columns: (auto, auto, auto, auto),
    align: (left, center, center, left),
    stroke: none,
    table.hline(),
    table.header[*Builder*][*Lipids*][*Steps*][*Ended*],
    table.hline(),
    [MembraneBuilder], [1,542], [8], [converged, $F_"max" < 1000$],
    [grid placement], [1,328], [372], [converged, $F_"max" < 1000$],
    [PACKMOL], [1,250], [11], [stalled at machine precision],
    table.hline(),
  ),
  caption: [Our membrane is already a minimum, because the lipids are the ones the patch
  equilibrated and tiling does not move them relative to each other. The grid structure settles
  an order of magnitude higher in energy as its constricted bonds relax. PACKMOL's does not
  move: GROMACS reports its largest force as infinity and the run ends with every overlap in
  place.],
) <tab:minimize>

= Where minimization fails

The stall above is an arithmetic overflow and not a line search that needs tuning. The three
structures that stopped were run again with a first step ten times larger, fifty times larger
and a hundred times smaller, and with l-bfgs in place of steepest descents. All twelve runs
ended the same way, at machine precision with the largest force still reported as infinity and
not one atom moved.

Whether a membrane overflows depends on two things, and they trade off against each other. We
measured the boundary on our own membranes rather than on anyone's packed output, so that the
two could be varied independently: lipids drawn from the whole bilayer were translated rigidly
until each sat a chosen distance from a neighbor, and any move that would have taken a pair
below that distance was undone. The worst contact is therefore the chosen one by construction
and only the count changes. Moving one lipid makes about fifteen bad contacts, because the
whole flank of it moves at once. All of it was done on membranes of one size, so the count
and the number per unit area rise together and these runs cannot tell the two apart. The
mechanism points to the local one. Forces are summed per atom, so overflow happens at an atom pressed
from several sides at once, and a tally over the whole membrane reaches no atom in particular.

#figure(
  table(
    columns: (auto, auto, auto, auto),
    align: (center, center, center, left),
    stroke: none,
    table.hline(),
    table.header[*Worst contact*][*Pairs < 2 Å*][*Steps*][*Ended*],
    table.hline(),
    [0.30 Å], [1,357], [1,593], [converged, nothing left under 2 Å],
    [0.30 Å], [4,518], [11], [overflow],
    [0.30 Å], [12,515], [11], [overflow],
    [0.20 Å], [1,492], [1,382], [converged, nothing left under 2 Å],
    [0.20 Å], [4,921], [11], [overflow],
    [0.20 Å], [13,475], [11], [overflow],
    table.hline(),
    [0.20 Å], [13], [85], [converged, nothing left under 2 Å],
    [0.14 Å], [17], [137], [converged, nothing left under 2 Å],
    [0.12 Å], [17], [11], [overflow],
    [0.09 Å], [17], [11], [overflow],
    table.hline(),
  ),
  caption: [The boundary is a curve in both variables. Fifteen bad contacts repair down to
  about 0.13 Å, fifteen hundred still repair at 0.2 Å, and forty-five hundred overflow at
  0.3 Å, a separation that is harmless on its own. Forces are summed per atom, so an atom
  pressed from several sides overflows where an atom pressed from one side does not.],
) <tab:boundary>

A packed bilayer sits on the far side of this boundary at every size we built, and a tiled one
is nowhere near it. None of it is a statement about the membranes. Double precision repairs the
same structures, and PACKMOL-Memgen's route does exactly that with sander. We could not run the
other half of the comparison, a double-precision GROMACS, because the cluster has no such build.

= Cutting the hole for a protein

#figure(
  image("/figures/hole.svg", width: 92%),
  caption: [*How the hole for a protein is decided.* Both panels hold the same membrane, a
  2 × 2 tiling of the relaxed patch, and the same protein, KcsA, drawn as the cross section of
  its heavy atoms through the bilayer. The dots are the head groups of one leaflet, and the
  window held 191 of them before the protein went in. (a) A lipid is removed if any of its atoms
  falls inside the rectangle spanning the protein's extreme $x$ and $y$, which leaves the 119
  drawn here; the dashed line is that rectangle. (b) A lipid is removed if one of its heavy atoms
  comes within 2.4 Å of the protein, which leaves 159. The 40 dots drawn dark in (b) are the
  ones that are not in (a): lipids the rectangle takes out and the protein is not in the way
  of, so that the three counts can be read off the picture. Removing them
  leaves about 2,500 Å#super[2] of bare membrane per leaflet that has to close during
  equilibration, and the gap grows for a complex that is not convex. The closest lipid heavy
  atom to the protein is 2.4 Å in (b) and 3.2 Å in (a), so the extra space the rectangle clears
  is not clearance.],
) <fig:hole>

= A thousand structures from the database <sec:sweep>

Everything else here is measured on proteins we chose. This section is the same measurements
on 1,000 we did not: entries drawn at random from the 8,915 primary structures of the
Orientations of Proteins in Membranes database @Lomize:2012, each one supplied already
oriented along the membrane normal with its bilayer midplane at zero. That holds for an entry
whose reference membrane is flat. The database also holds entries modeled in a curved
membrane, where the dummy beads that mark the leaflets take hundreds of distinct heights
rather than two and the surface sits far from zero. This program builds a flat bilayer, so a
curved entry is outside what it is for, and 17 of the 1,000 are curved by that test. The list
of 1,000 and the script that builds them are in `validation/` in the repository. The dummy beads that
mark the leaflets were stripped, the membrane was sized to the protein's own footprint plus
40 Å up to a cap of 420 Å, and the patch was a 73.5 Å square of POPE, POPC and POPG in a five
to three to two ratio, equilibrated under the settings above. The whole set was built in 55 min, one after another, a median of 2.7 s each
and 18.5 s for the largest. The proteins run from 41 to 144,312 atoms and the holes cut for
them from 1 to 2,257 lipids.

Three things were measured on every build, each of them something a build can get wrong
without failing.

#figure(
  table(
    columns: (auto, auto, auto),
    align: (left, left, right),
    stroke: none,
    table.hline(),
    table.header([*Measurement*], [*What would be wrong*], [*Range over 987*]),
    table.hline(),
    [closest pair of lipid heavy atoms], [tiling brought two lipids together at a join], [2.53 Å, every one],
    [closest lipid atom to the protein], [the carve missed a lipid inside the cutoff], [2.40 to 4.58 Å],
    [atoms in the file against the report], [a column overflowed and atoms were lost], [equal, every one],
    table.hline(),
  ),
  caption: [*What was checked on each of the 1,000 builds.* The closest pair is the patch's
  own 2.53 Å in all 987 that finished, which is what tiling with no relaxed join should give:
  copies laid side by side cannot bring two lipids closer than the patch already had them. The
  closest approach never falls below the 2.4 Å the carve was told to clear.],
) <tab:sweep>

Every one of the 983 flat entries finished and met all three. The 17 curved ones split: four
finished as well, and 13 stopped, each with the message that the protein is not in the
membrane and not on it. The surface of a curved entry sits between 26 and 600 Å from zero.
Six of them bend a membrane themselves: the
BAR domains of Bin1/amphiphysin and of PACSIN 1, 2 and 3, and the mechanosensitive channel
MscS in both its open and its closed form. The rest are large respiratory and photosynthetic
assemblies modeled in curved membranes. A flat bilayer is the wrong reference for any of them,
and the message is the one a user needs. Given the mean height of its own curved surface in
place of zero, every one of the 13 builds and meets the three measurements of @tab:sweep.

The whole set was then built a second time from a different patch, the seven to three POPC and
cholesterol square. It is the one shipped patch where a third of the molecules carry no
phosphorus, so the leaflet planes come from the outer heavy atoms rather than the phosphates,
and its own closest pair is 2.62 Å rather than 2.53 Å. The outcome is the same entry for
entry: the same 983 flat ones finished and the same 13 stopped. The closest pair is the
patch's own 2.62 Å in 985 of the 987 that finished and 2.63 Å in the other two, never below
it, and the closest approach runs 2.40 to 3.82 Å. What the sweep measures is therefore a
property of the method and not of the one patch it was first run with.

The files themselves needed more care than the membranes. Of the 1,000, 163 carry a side
chain modeled in two positions, both present and told apart only by the letter in column 17
of the atom record. Three hold an ensemble, of 10, 20 and 32 models of the whole protein.
Seven use insertion codes to keep residues apart that share a number, and 46 leave the
element columns blank. Taking every atom record returns a protein with atoms that are not there, which the
carve then cuts the membrane around, and no later step can tell. The reader keeps the first
alternate location of each atom and the first model, finds the element from the atom name
when the columns are blank, and counts residues off the atom names repeating when the residue
column has overflowed into asterisks or hybrid-36. A further 244 declare a unit cell that is
not rectangular, which is read as no cell at all rather than as a rectangle of its
diagonal.

= How long a tiled membrane goes on looking tiled <sec:decay>

The copies are identical when the large system starts, so the configuration carries an
artificial periodicity at the patch's width. Nothing can take that away faster than lipids
diffuse, and here is how long it takes. Fold every phosphorus into one tile and the copies of
a lipid land on top of each other, because they began as copies. The measure is the mean
resultant length of the phases of the $n^2$ copies of one lipid,

$ R = abs( 1/n^2 sum_"copies" exp(2 pi i n x \/ L_x) ) $

averaged over the lipids of one tile and over $x$ and $y$, with $n$ the number of tiles
across. $R$ is 1 when the copies coincide and falls to what $n^2$ random phases give, 0.297
for nine copies and 0.450 for four. Which lipids are copies of each other follows from the
order in which tiling writes them; at the first frame of the run they still coincide to
$R = 0.967$ and $R = 0.990$.

Two membranes were run for 100 ns at constant pressure: 1,152 POPC tiled three by three from
the 128-lipid patch, 6.4 nm across, and 1,056 POPC tiled two by two from the 264-lipid patch,
9.2 nm across.

#figure(
  caption: [How much of the tiling a membrane still carries, normalized so that 1 is the start
  and 0 is lipids with no relation to each other. An exponential fit gives 91 ns for the
  narrower tiling and 157 ns for the wider one.],
  table(
    columns: 3, align: (right, right, right), stroke: none,
    table.hline(),
    [time], [6.4 nm tiles], [9.2 nm tiles],
    table.hline(),
    [1 ns], [0.99], [0.99],
    [10 ns], [0.90], [0.95],
    [25 ns], [0.73], [0.85],
    [50 ns], [0.54], [0.67],
    [100 ns], [0.32], [0.51],
    table.hline(),
  ),
) <tab:decay>

The wider tiling decays more slowly because two copies of a lipid have to move a larger
fraction of a tile apart before their phases separate. Neither reaches the random value inside
100 ns, so a measurement read off lipid positions should discard that stretch of the run. The
area per lipid is not affected: it settles in the first nanosecond and does not move after.

= Why the molecule list is read from the structure

A GROMACS topology's `[ molecules ]` section is a list of names and counts, and `grompp` walks
the coordinate file alongside it by position alone. If a mixed membrane comes out with its
species interleaved while the topology lists them grouped, every molecule past the first
disagreement is given another species' parameters. `grompp` does notice, but it reports all of
it under a single warning, which `-maxwarn` then suppresses along with the warnings a user
means to allow. MembraneBuilder therefore groups the finished structure by species and derives
the molecule list from that structure rather than from the recipe, which also covers the case
where carving a protein hole splits one species into two runs. The run script it writes stops
on that particular warning instead of passing it.

#v(1em)
#set text(size: 9.5pt)
#bibliography("paper.bib", title: "References", style: "harvard-cite-them-right")
