// MembraneBuilder, applications note for Bioinformatics.
//
// Build:  typst compile --root . paper/paper.typ paper/paper.pdf
//
// Oxford's limit for an applications note is four pages, which is about 2,600
// words, or 2,000 with one figure.  Two figures here, so the text is held near
// 1,600 words.  Word count:  typst query --root . paper/paper.typ "<body>"
// is not reliable; use  pandoc  on the exported text, or count by hand.

#set page(paper: "us-letter", margin: 1in, numbering: "1")
#set text(font: ("Times New Roman", "Times", "Liberation Serif"), size: 11pt)
#set par(justify: true, leading: 0.65em, first-line-indent: 1.5em)
#show heading: it => block(above: 1.2em, below: 0.6em, text(size: 11pt, weight: "bold", it.body))
#set heading(numbering: "1")
#show figure.caption: it => block(width: 100%, align(left, text(size: 9.5pt, it)))

#align(center)[
  #text(size: 14pt, weight: "bold")[
    MembraneBuilder: large lipid bilayers built by tiling one equilibrated patch
  ]
  #v(0.6em)
  #text(size: 11pt)[Cayson J. Hamilton#super[1] and Gus L. W. Hart#super[1,]#super[\*]]
  #v(0.3em)
  #text(size: 9.5pt)[#super[1]Department of Physics and Astronomy, Brigham Young University,
  Provo, UT 84602, United States]
  #v(0.2em)
  #text(size: 9.5pt)[#super[\*]To whom correspondence should be addressed.]
]

#v(0.8em)

#block(inset: (left: 0pt, right: 0pt), text(size: 9.5pt)[
*Summary:* Cryo-electron tomography now resolves machines that span both membranes of a
Gram-negative cell, and simulating one calls for a bilayer of tens of thousands of lipids.
Established builders stop well short of that size, and the ones that reach it hand back a
structure whose area per lipid is a setting rather than a measurement. MembraneBuilder
equilibrates one small periodic patch and tiles it. Because the patch was simulated against
its own periodic images, copies laid side by side meet exactly as the patch met those images,
so no seam has to relax. MembraneBuilder assembles a membrane of 13.9 million atoms in under two seconds, and the
equilibration behind it is paid once per lipid composition. Patches started at 80 and at 55 Å² per lipid finish
within about an Å² of each other, and a nine-fold tiling holds the patch's own value.

*Availability and implementation:* Source, tests and documentation at
#link("https://github.com/glwhart/MembraneBuilder")[github.com/glwhart/MembraneBuilder],
under the MIT license. Written in Python, with NumPy and SciPy; the equilibration and
production runs it writes are GROMACS inputs.

*Contact:* glh43\@byu.edu
])

#v(0.8em)

= Introduction

#figure(
  placement: auto,
  image("/figures/steps.svg", width: 95%),
  caption: [*The three steps, drawn at one scale.* A patch of 180 POPC lipids is placed loose
  enough that no two atoms overlap, at 90 Å² per lipid (1), equilibrated until it finds its own
  area, 63.1 Å² (2), and copied to whatever size is wanted (3). The lipids in the first two
  panels are the same 180 molecules, so the shrinking box is the whole of what the
  equilibration did. Head groups of one leaflet are shown; the grey lines in panel 3 mark
  where copies meet.],
) <fig:steps>

#figure(
  placement: auto,
  image("/figures/tiling.svg", width: 78%),
  caption: [*Why no seam appears.* (a) The relaxed patch, with one lipid marked near its
  right-hand edge. During the equilibration that lipid interacted with four molecules past that
  edge. The open circles inside the left edge are those molecules, and the open circles beyond
  the right edge are where periodicity puts them. (b) A copy of the patch laid alongside. The
  four are now really there, the copy's own lipids, at the same distances. The dashed line
  marks where the copies meet, and it is not visible in the lipids.],
) <fig:tiling>

#figure(
  placement: auto,
  image("/figures/hole.svg", width: 78%),
  caption: [*How the hole for a protein is decided.* Both panels hold the same membrane, a
  2 × 2 tiling of the relaxed patch, and the same protein, KcsA, drawn as the cross section of
  its heavy atoms through the bilayer. The dots are the head groups of one leaflet, 191 of them
  in the window shown. (a) A lipid goes if any of its atoms falls inside the rectangle spanning
  the protein's extreme $x$ and $y$; the dashed line is that rectangle. (b) A lipid goes if one
  of its heavy atoms comes within 2.4 Å of the protein. The rectangle takes out 72 lipids where
  32 are in the way.],
) <fig:hole>

#figure(
  placement: auto,
  table(
    columns: (auto, auto, auto),
    align: (left, center, center),
    stroke: none,
    table.hline(),
    table.header[*Patch*][*Starting area (Å²)*][*Equilibrated area (Å²)*],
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
  caption: [*The equilibrated area per lipid does not remember where the compression stopped.*
  Means and standard deviations over the last quarter of each run, 40 or 60 ns, at 303 K under
  semiisotropic pressure coupling with the in-plane box free. Experiment puts POPC at 64 to
  68 Å² @Kucerka:2011; CHARMM36 puts POPE:POPG 3:1 near 57 Å² @BlancoGonzalez:2024.],
) <tab:areas>



A simulation of a membrane protein used to mean a protein and the lipids within a few
nanometers of it. Cryo-electron tomography has changed what is on offer. Whole secretion
systems, pili and efflux pumps are now resolved in place, spanning both membranes of a
Gram-negative cell, and the structure that comes with them is forty nanometers across rather
than four. A bilayer wide enough to hold one, with a margin so the protein does not see its
own image, needs on the order of a hundred thousand lipids.

The established builders were not written for that. CHARMM-GUI, the most widely used of them,
will not accept a structure file over 100 MB or a system over three million atoms
@Jo:2008@Jo:2009@Wu:2014@CHARMMGUI_QA_2025. Packing programs such as PACKMOL
@Martinez:2009 have no such ceiling but solve a global packing problem whose cost grows
steeply with the number of molecules.

The obvious response is to place lipids faster, and it misses where the cost is. Placing is
cheap. What is expensive is turning placed lipids into a bilayer. A freshly stacked set of
lipid templates is not a membrane at any density. Its chains are ordered the way the template
was, its area per lipid is whatever the person building it typed, and nothing about it is a
property of the force field until it has been equilibrated. Equilibrating a hundred thousand
lipids is the cost one was trying to avoid.

Our goal is to pay that cost once, on a system small enough that it is cheap, and then reuse
it. We equilibrate one small periodic patch, a bilayer of a few hundred lipids in a box of
seven or eight nanometers, and build the large membrane by laying copies of it side by side (@fig:steps).

Why should that work at the joins? Because of what periodic boundary conditions already did.
During its equilibration the patch interacted with its own periodic images, so every lipid
near an edge spent that run surrounded by the molecules on the opposite edge. Laying a copy
alongside puts those same molecules in those same places, as real neighbors instead of images,
at the same distances. The join is not a place where anything has to relax. @fig:tiling shows
this for one lipid.

= Approach

MembraneBuilder runs in three steps, and the middle one is a GROMACS job the program writes
and the user submits.

*Place.* Lipids are placed on a lattice at a requested area per lipid, each leaflet filled
independently, with heights set by the head group so that the two leaflets meet at a common
midplane. Overlaps are checked on real atom distances with a k-d tree that includes the
periodic images, not on molecular bounding boxes, and a lipid that cannot be placed without a
contact is dropped rather than squeezed. The lower leaflet is made by rotation and never by
reflection, which would invert the glycerol C2 stereocenter and every stereocenter in
cholesterol.

*Relax.* The program writes a directory that runs minimization, a staged in-plane compression
toward the expected area, solvation, warming, and a constant-pressure run with the in-plane
box free. The patch is deliberately placed loose, which makes the first minimization easy, and the
barostat then finds the area the force field wants.

*Tile and carve.* Copies of the relaxed patch are laid side by side to the requested size. A
hole for the protein is cut on the protein's own atoms, and whole lipids are removed, never
part of one. The molecule list the topology needs is read off the finished structure rather
than asserted from the recipe, which matters because carving splits a species into two runs.

A GROMACS topology lists molecule names and counts, and `grompp` walks the coordinate file
alongside it by position alone. If a mixed membrane comes out with its species interleaved
while the topology lists them grouped, every molecule past the first disagreement is simulated
with another species' parameters. `grompp` reports all of it under a single warning, which `-maxwarn`
suppresses. MembraneBuilder therefore groups the structure by species and derives the list
from the structure, and the run script it writes stops on that warning rather than
passing it.

= Results

*The area per lipid is the force field's, not the builder's.* Five POPC patches of 180 lipids
were compressed to different starting areas and then handed to the barostat. Three started at
66 Å², one at 80 and one at 55. They arrive at 64.0 to 65.6 Å², and the two that started
farthest apart finish within 1.1 Å² of each other (@tab:areas). Experiment puts POPC at 64 to
68 Å² with its phosphate planes 37 Å apart @Kucerka:2011, and the patches reproduce
both. Nothing about where the compression stopped survives into the answer.

*Tiling holds.* Nine copies of the relaxed patch, 1,620 lipids, run under the same conditions
give 63.7 ± 0.2 Å² against the patch's own 64.7 ± 0.9. The fluctuation falls by about the
factor of three that nine times as many lipids should give, which is what a membrane with no
seam looks like. All 1,620 lipids keep one handedness and the closest pair of heavy atoms is
2.39 Å.

*A mixture lands where the literature puts it.* POPE and POPG in a three to one ratio, the
composition of a bacterial inner membrane, equilibrate to 56.2 ± 1.2 Å² against a published
CHARMM36 value near 57 Å² @BlancoGonzalez:2024. Counterions are added for the charged head
groups so the box is neutral.

*The hole for a protein follows the protein.* @fig:hole compares two rules for deciding which
lipids come out, applied to the same membrane and the same protein. A bounding rectangle,
which is what a builder that works from a grid can afford, removes 72 lipids from the drawn
leaflet where 32 are in the way. The 40 extra leave about 2,500 Å² of bare membrane that has
to close during equilibration, and the gap grows for a complex that is not convex. Cutting on the protein's atoms leaves the closest lipid heavy atom 2.4 Å from the
protein, so the extra space the rectangle clears is not clearance.

*Cost.* Tiling a relaxed patch to 13.9 million atoms takes 1.7 s on one laptop core, and
building a four-million-atom system with a protein hole, from reading the patch to writing the
file, takes about a minute. The equilibration behind it is paid once per composition. A patch
of 180 lipids and 63,000 atoms reaches the barostat in under twenty minutes on one L40S GPU
whatever area it starts from, and runs at 436 ns/day after that. How long the barostat needs
is a property of the lipid. POPC is flat from the first nanosecond. POPE:POPG is not, and takes
about 25 ns to arrive, because phosphatidylethanolamine head groups hydrogen-bond to one
another and the bilayer tightens slowly. So the figure is minutes for POPC and about an
hour and a half for POPE:POPG, paid once, for a membrane of any size.

= Discussion

Size comes at the cost of variety, and the cost is worth stating plainly. The copies are
identical when the large system starts, so the configuration carries an artificial
periodicity at the patch's own width, about 7.5 nm here. Thermal motion removes it, and the
tiled run above shows the area per lipid is unaffected, but any measurement made at that
wavelength, an undulation spectrum for instance, should use a patch wider than the feature of
interest. One patch also carries one composition and one leaflet asymmetry, so a membrane whose
two leaflets differ needs a patch built that way.

The practical consequence of paying the equilibration once is that it can be paid by someone
else. A patch is a few megabytes, so a library of relaxed patches, one per composition and
force field, turns the cost of a large membrane into the cost of copying coordinates. We
distribute the patches used here with the program and intend to add others.

#v(1em)

#text(size: 9.5pt)[
*Acknowledgements.* TBD.

*Funding.* TBD.

*Conflict of interest.* None declared.
]

#v(1em)
#set text(size: 9.5pt)
#bibliography("paper.bib", title: "References", style: "harvard-cite-them-right")
