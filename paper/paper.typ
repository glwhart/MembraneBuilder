// MembraneBuilder, applications note for Bioinformatics.
//
// Build:  typst compile --root . paper/paper.typ paper/paper.pdf
//
// Oxford allows four pages for an applications note, about 2,600 words, or
// 2,000 words plus one figure.  One figure here, so the text is held under
// 2,000.  The supplement is paper/supplement.typ.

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

#block(text(size: 9.5pt)[
*Summary:* Cryo-electron tomography now resolves molecular machines tens of nanometers across,
and simulations that include the membrane call for a bilayer of tens of thousands of lipids.
Established membrane builders either refuse a system that size or leave lipids overlapping, at
a density of lipids the user has to supply in advance. MembraneBuilder equilibrates one small patch and repeats it
periodically over the simulation cell. Because the patch spent its equilibration surrounded by its own
periodic images, the copies meet exactly at the edges, so no join has to relax and the area per lipid is
the one the patch equilibrated to rather than one supplied in advance. The patch is equilibrated
once per composition, an hour or two on one GPU. After that a membrane of fourteen million atoms is
laid down in under two seconds, and it is ready to run, with no close contact to remove and no
join to relax.

*Availability and implementation:* Source, tests and documentation at
#link("https://github.com/glwhart/MembraneBuilder")[github.com/glwhart/MembraneBuilder],
under the MIT license. Written in Python with NumPy and SciPy. The equilibration and
production runs it writes are GROMACS inputs.

*Contact:* gus.hart\@byu.edu

*Supplementary information:* Supplementary data are available at _Bioinformatics_ online.
])

#v(0.8em)

= Introduction

Membrane protein simulations have usually included only the lipids within a few nanometers of
the protein. Cryo-electron tomography has drastically increased that scale. Whole secretion
systems, pili and efflux pumps are now resolved inside intact cells, and one machine of this
kind is forty nanometers across. A bilayer wide enough to hold the machine, with a margin so
the protein does not see its own periodic image, needs on the order of a hundred thousand
lipids. Many molecular machines rely on being embedded in a membrane, so computational membranes
are important for molecular dynamics (MD).

This work began with simulations of the _Legionella pneumophila_ Dot/Icm type IV secretion
system (T4SS) @Dutka:2023, a complex about forty nanometers across that spans both bacterial
membranes. Simulating only its outer-membrane portion took a periodic box larger than 45 nm on
a side to keep the complex from seeing its own image, and a taller box again once we began
pulling proteins out through it with steered MD. At that scale the bilayer is most of the
system by atom count, water aside, so the lipids have to go in without the overlapping atoms
that crash a run.

The established builders meet this size badly. CHARMM-GUI, the most widely used of them, will
not accept a structure file over 100 MB or a system over three million atoms
@Jo:2008@Jo:2009@Wu:2014@CHARMMGUI_QA_2025. The T4SS protein alone is inside those limits and
the solvated system around it is not. Its build is a pipeline that maps the protein, finds the
polarity, inserts the lipids and then the ions, and on a system this size it ran for four or
five days and usually failed, at a different stage each time. The one build that finished came
apart in energy minimization, on clashes between the lipids it had inserted. PACKMOL
@Martinez:2009 is a general packing program rather than a membrane builder, and it is what
membrane tools reach for underneath, PACKMOL-Memgen @SchottVerdugo:2019 and Pestifer
@Pestifer:2026 among them. It has no size ceiling. It solves a global packing
problem instead, and at bilayer density that search leaves overlaps behind for a minimizer to
take out.

A bilayer has to be dense and free of overlaps at the same time, and satisfying both demands
requires a search for an arrangement that meets them together. The search does not have to
finish the job, because a minimizer can take out what it leaves, so the real cost of this route
is the packing and the repair together. We gave PACKMOL a bilayer of 312 lipids of one species,
POPC, whose area per lipid is known from scattering, so that its answer could be checked
against a measurement. It ran for 41 minutes and wrote a structure in which two heavy atoms of
different lipids are 0.5 Å apart, which is not a close contact but two atoms in the same place.
Raising the search effort four and then eight times did not improve it. PACKMOL-Memgen, which
wraps PACKMOL for membranes, packs the same bilayer in ten minutes and leaves 0.53 Å, and then
does what its documentation tells a user to do. It builds a topology and minimizes, and the
repair works. The closest contact comes out at 2.5 Å, and pack and repair together take a
quarter of an hour. At the sizes a membrane simulation usually needs, this route is a working
one. The repair is beyond GROMACS. A packed bilayer carries per-atom forces large enough to
overflow single precision, and GROMACS in its usual mixed-precision build then has no step it
can take. PACKMOL-Memgen repairs in sander instead, in double precision and under an Amber
lipid force field, so a user heading for GROMACS has to carry the membrane across.

MembraneBuilder does not ask for one step that satisfies both demands. Lipids are placed loose,
so that no search is needed, and lipids that would make contacts are simply left out. The
density is fixed afterward, by a constant-pressure simulation. Such a simulation is affordable
on a small system, so we equilibrate one periodic patch, a bilayer of a few hundred lipids in a
box of seven or eight nanometers, and build the large membrane by laying copies of it side by
side (@fig:main, panel a).

Building a membrane from a small equilibrated patch is established practice. The VMD membrane
plugin ships pre-equilibrated patches @Humphrey:1996, LipidWrapper cuts patches out of
equilibrated bilayers to make curved membranes @Durrant:2014, and Pestifer relaxes patches of
about a hundred lipids per leaflet and tiles them to the size a protein needs @Pestifer:2026.
What we add is the scale, and that the assembled membrane needs no repair.

No clashes appear where the copies meet, and the reason costs nothing. During its equilibration
the patch interacted with its own periodic images, so every lipid near an edge spent that run
surrounded by the molecules on the opposite edge. Laying a copy alongside puts those same
molecules in those same places, as real neighbors instead of images, at the same distances
(@fig:main, panel b). Every copy is the same clash-free patch, so no two lipids in the finished
membrane are closer together than the closest two in the patch. A tiled membrane has a seam
wherever a tile is cut, and Pestifer removes the lipids that overlap across one. We lay down
whole copies and carve the protein hole inside the sheet, so there is no cut anywhere and the
only new contacts in the membrane are at the hole.

The tests below use three systems. POPC's area per lipid is the best measured of any lipid. A
three to one mixture of POPE and POPG, a standard model of a bacterial inner membrane, is the
case where the density is hardest to guess in advance and where a published simulation value
exists to compare against. KcsA, a small channel whose orientation in a bilayer is tabulated,
stands in wherever a protein has to be let into the membrane.

#figure(
  placement: top,
  image("/figures/main.svg", width: 100%),
  caption: [*Building a membrane from one equilibrated patch.* (a) The three steps at one scale. The 180 lipids of panels 1 and 2 are the same molecules, so
  the shrinking box is the whole of what the equilibration did. Head groups of one leaflet are
  drawn, and the grey lines in panel 3 mark where copies meet. (b) One lipid, marked red,
  interacted during the equilibration with four molecules past the patch's right edge. Those
  four are the open circles, drawn both where they sit inside the left edge and where
  periodicity put them beyond the right edge. In the right-hand picture a copy of the patch is
  laid alongside and the four are really there, the copy's own lipids, at the same distances.
  The dashed line is where the copies meet. (c) Three programs asked for the same 400 Å
  footprint from the same POPC template. The horizontal axis is twice that footprint divided by
  the number of lipids each program placed. The band is the measured value for POPC at 303 K
  @Kucerka:2011. The vertical axis is the shortest distance between heavy atoms of two
  different lipids, with a dashed line at the length of a carbon–carbon bond.],
) <fig:main>

= Implementation

MembraneBuilder runs in three steps. The middle one is a GROMACS job that the program writes
and the user submits.

*Placement.* Lipids are placed on a lattice at a requested area per lipid, each leaflet filled
independently, with heights set by the head group so that the two leaflets meet at a common
midplane. Overlaps are checked on real atom distances with a k-d tree that includes the
periodic images, and a lipid that cannot be placed without a contact is left out.

*Relaxation.* The program writes the inputs for a GROMACS job that minimizes the patch,
compresses it in the plane toward the expected area in stages, solvates it, warms it, and
finishes with a constant-pressure run with the in-plane box free. The patch is deliberately
placed loose, which makes the first minimization easy. The in-plane box then contracts until
the pressure is balanced, and that is what determines the area per lipid.

*Tiling and carving.* Copies of the relaxed patch are laid side by side to the requested size. The
hole for a protein is cut on the protein's own atoms rather than on a bounding box: a lipid
goes if any of its heavy atoms comes within 2.4 Å of any protein heavy atom, whole lipids go
and never part of one, and the search is periodic in the plane. The protein is expected to
arrive with the bilayer normal along $z$, which is how the Orientations of Proteins in
Membranes database supplies it @Lomize:2012. The molecule list the topology needs is read off
the finished structure rather than asserted from the recipe, which matters because carving
splits a species into two runs and because `grompp` pairs structure with topology by position
alone.

= Results

*Area per lipid.* Five POPC patches of 180 lipids
were compressed to different starting areas and handed to the barostat. Three started at
66 Å², one at 80 and one at 55. They finish between 64.0 and 65.6 Å², and the two that started
farthest apart end within 1.1 Å² of each other. Scattering puts POPC at 64.3 ± 1.3 Å² at the
same temperature @Kucerka:2011, which every one of the five reproduces. Where the compression
stopped has no effect on the final area. The mixture behaves the same way. POPE and POPG
in a three to one ratio equilibrate to 56.2 ± 1.2 Å² against a published CHARMM36 value of
57.1 ± 0.6 Å² @BlancoGonzalez:2024.

*Tiling.* Nine copies of the relaxed patch, 1,620 lipids, run under the same conditions
give 63.7 ± 0.2 Å² against the patch's own 64.7 ± 0.9. The fluctuation falls by about the
factor of three that nine times as many lipids should give, which is what a membrane with no
seam looks like.

*Clearances.* In a 4.7-million-atom membrane tiled around
KcsA, the closest pair of lipid heavy atoms is 2.68 Å and the closest lipid atom to the protein
is 2.40 Å, both with the periodic images included. Neither number is the outcome of a search.
The first is the patch's own, since tiling cannot bring two lipids closer than the patch
already had them, and the second is the cutoff the carving used.

*Minimization.* @fig:main, panel c, puts three programs on the same membrane, each structure
taken as the program writes it. PACKMOL reaches the right density and leaves heavy atoms
0.13 Å apart. Grid placement, which reaches a
requested area by constricting each lipid in the plane, keeps lipids further apart but pays for
its density by distorting the molecule, landing at 56 Å². Steepest descents on the three structures ends differently in each
case. Ours converges in 8 steps and the grid structure in 372 at ten times the energy.
PACKMOL's does not move at all. GROMACS reports the largest force in it as infinity, so no
step is defined. Scaling the first step from a hundredth to fifty times its value changes
nothing, and neither does l-bfgs in place of steepest descents. Whether a membrane overflows
depends on how many bad contacts it carries as well as on how close the worst of them is,
because forces are summed per atom, and we locate that boundary in the supplement. The
membrane itself is not the problem. PACKMOL-Memgen's own route minimizes with sander in double
precision and repairs what GROMACS cannot, taking its 400 Å membrane from a 0.09 Å contact and
7,305 pairs closer than 2 Å to a closest contact of 1.02 Å. The tiled membrane goes to GROMACS as written,
with nothing to repair.

*Cost.* What the method costs is the patch equilibration. That cost scales with the patch
rather than with the membrane, and it is paid once per composition. A patch of 180 lipids and
70,000 atoms runs at 430 ns/day on one L40S GPU, so the 25 ns it needs costs an hour and a
half. How long the barostat needs is a property of the lipid rather than of the method. POPC is
flat from the first nanosecond. POPE:POPG takes about 25 ns, because phosphatidylethanolamine
head groups hydrogen-bond to one another and the bilayer tightens slowly. Assembling the
membrane afterward involves no simulation at all and costs nothing by comparison. Tiling a
relaxed patch to 13.9 million atoms takes 1.7 s on one laptop core, and building a
four-million-atom system with a protein hole, from reading the patch to writing the file, takes
about a minute.

= Conclusion

How large the patch should be is settled by the density. Patches of
128, 180 and 264 lipids give areas per lipid of 65.4, 64.2 and 65.5 Å², all inside the experimental band, while a
32-lipid patch gives 67.3 Å² and falls outside it. Across that range the equilibration costs
between twenty minutes and two hours for each composition, so there is little to gain by going
small and a measurable error if one goes too small.

Size comes at the cost of variety. The copies are
identical when the large system starts, so the configuration carries an artificial periodicity
at the patch's own width, about 7.5 nm here. Thermal motion removes it, and the tiled run above
shows that the area per lipid is unaffected. A measurement that reaches that wavelength still
needs a patch wider than the feature of interest, and an undulation spectrum is the usual
case. One
patch also carries one composition and one leaflet asymmetry, so a membrane whose two leaflets
differ needs a patch built that way.

Because the equilibration is done once per composition, it need not be done by every user. A patch is a few megabytes, so a library of relaxed patches, one per composition and
force field, turns the cost of a large membrane into the cost of copying coordinates. We
distribute the patches used here with the program and intend to add others.

#v(1em)

#text(size: 9.5pt)[
*Acknowledgements.* We acknowledge the Brigham Young University Office of Research
Computing for the computational resources that supported this work. We also thank the
College of Computational, Mathematical, and Physical Sciences at BYU for supporting
undergraduate student participation in this research. We thank Samuel Bills
and Brenden Stark for the Type IV secretion system simulations that the builder was written
for, and Dennis Della Corte and Grant J. Jensen for discussions.

*Funding.* This research was funded in part by the Chan Zuckerberg Initiative (CZI).

*Conflict of interest.* None declared.
]

#v(1em)
#set text(size: 9.5pt)
#bibliography("paper.bib", title: "References", style: "harvard-cite-them-right")
