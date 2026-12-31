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
*Summary:* Cryo-electron tomography resolves molecular machines tens of nanometers across.
Simulations of these machines that include the membrane require a bilayer of tens of thousands
of lipids. Established membrane builders either refuse a system that size or produce a
structure that will not run. Packing the lipids to the density of a real membrane leaves
overlapping atoms that crash the first step, and spacing them out to avoid that leaves the
bilayer below its natural density, where holes open as it equilibrates.
MembraneBuilder equilibrates one small patch and repeats it periodically over the simulation
cell. The patch is surrounded by its own periodic images, so at the edges the copies meet
exactly, and the area per lipid is the one a constant-pressure run settled on.
The patch is equilibrated once per composition, an hour or two on one GPU. After that a membrane
of more than ten million atoms can be laid down in under two seconds, ready to run, with no
clashes to fix and no join to relax.

*Availability and implementation:* Source, tests and documentation at
#link("https://github.com/glwhart/MembraneBuilder")[github.com/glwhart/MembraneBuilder],
under the MIT license, and archived at #link("https://doi.org/10.5281/zenodo.25841682")[doi:10.5281/zenodo.25841682].
Written in Python with NumPy and SciPy. The equilibration and
production runs it writes are GROMACS inputs.

*Contact:* gus.hart\@byu.edu

*Supplementary information:* Supplementary data are available at _Bioinformatics_ online.
])

#v(0.8em)

= Introduction

Membrane protein simulations have usually included only the lipids within a few nanometers of
the protein. Cryo-electron tomography now resolves whole secretion
systems, pili and efflux pumps inside intact cells, and one machine of this kind may be forty
nanometers across. A bilayer wide enough to hold the machine, with a margin so
the protein does not see its own periodic image, needs on the order of tens of thousands of
lipids.

This work began with simulations of the _Legionella pneumophila_ Dot/Icm type IV secretion
system (T4SS) @Dutka:2023, a complex that spans both bacterial membranes. Simulating only its outer-membrane portion took a periodic box more than 45 nm on a
side, so that the complex would not see its own image, and held 6,884 lipids. The box also had
to be tall. We pull the protein that plugs the channel out through the membrane with steered
molecular dynamics, and it has to finish the pull clear of the bilayer and still surrounded by
water. The lipids have to go in without the overlapping atoms that crash a run.

The established builders handle these large sizes poorly. CHARMM-GUI is the most widely used of them,
and it will not handle a structure file larger than 100 MB or a system over three million atoms
@Jo:2008@Jo:2009@Wu:2014@CHARMMGUI_QA_2025. The T4SS protein is inside those limits, but not
once it is solvated. On a system this size, its build ran for four or five days and usually
failed, at a different stage each time. The one build that finished came apart in energy
minimization, because of clashes between the lipids it had inserted.

PACKMOL-Memgen @SchottVerdugo:2019 and Pestifer @Pestifer:2026 both do their packing with
PACKMOL @Martinez:2009, a general packing program rather than a membrane builder.
PACKMOL has no size ceiling. It solves a global packing problem, and at bilayer density that
search ends with overlaps still in the structure, for a minimizer to take out afterward. CHARMM-GUI leaves
them too.

A bilayer has to be at the density of a real membrane and free of overlaps, and finding one
arrangement that realistically meets both criteria can be challenging. We gave PACKMOL a bilayer of 312 POPC lipids, whose
density is known from scattering. It ran for 41 minutes and left 476 pairs of heavy atoms from
different lipids closer than 2 Å, the closest of them 0.5 Å apart, a third of a carbon–carbon
bond. Raising the search effort
four and then eight times did not improve it. A minimizer can remove a few pairs of clashes, but
it will almost always fail on thousands. The number rises faster than the membrane grows,
reaching 17,625 at a 400 Å footprint, where the structure no longer minimizes at all. The
supplement measures where the failure sets in. With the worst contact held at 0.3 Å, about
fourteen hundred bad contacts still minimize away and about forty-five hundred do not.

The tools built on PACKMOL do not stop there. PACKMOL-Memgen packs the same bilayer
in ten minutes and leaves 0.53 Å, then builds a topology and minimizes, and the minimization takes the
clashes out. The closest contact comes out at 2.5 Å, and pack and repair together take a quarter
of an hour, most of it the packing. At the sizes a membrane simulation usually needs, this route
works. The repair cannot be done in GROMACS, though. A packed bilayer carries per-atom forces
large enough to overflow single precision, and GROMACS in its usual mixed-precision build then
has no step to take. PACKMOL-Memgen does the repair with sander, the molecular dynamics engine
in Amber, in double precision and under an Amber lipid force field, so anyone running
GROMACS has to convert the files, and gets an Amber lipid force field whether or not the rest
of the system uses one.

MembraneBuilder separates the two requirements, reaching the right density and removing the
clashes. Lipids are placed on a lattice loose enough that overlaps are rare, and the few that
would overlap are dropped. The density is fixed afterward by a constant-pressure simulation. We
equilibrate one periodic patch of a few hundred lipids, in a box seven or eight nanometers
across, and build the large membrane by laying copies of it side by side (@fig:main, panel b).
The barostat sets the area per lipid, not the value we compress toward. A composition nobody has
measured therefore needs one patch equilibration, an hour or two on one GPU, to settle its
area.

Building a membrane from a small equilibrated patch is established practice. The VMD membrane
plugin ships pre-equilibrated patches @Humphrey:1996, LipidWrapper cuts patches out of
equilibrated bilayers to make curved membranes @Durrant:2014, and Pestifer relaxes patches of
about a hundred lipids per leaflet and tiles them to the size a protein needs @Pestifer:2026.
We take the same idea to a hundred thousand lipids, and the membrane needs no repair.

Clashes do not occur at the edges of patches when they are joined together, because of the
periodic boundary conditions. A patch interacted with its periodic images during its
equilibration, so every lipid near an edge spent that run surrounded by the molecules on the
opposite edge (@fig:main, panel c). Laying a copy alongside puts those same molecules in those
same places, as real neighbors instead of images, at the same distances. Every copy is the same
clash-free patch, so no two lipids in the finished membrane are closer together than the closest
two in the patch.

A tiled membrane has a seam wherever a tile is cut, and Pestifer removes the lipids that overlap
across one. We lay down whole copies and cut nothing, so there is no seam. The hole for the
protein is then the only place where new contacts appear. We carve it on the protein's own
atoms, taking out whole lipids the protein is in the way of. Around KcsA that removes 32 of the
191 lipids in a leaflet's window and leaves about 2,500 Å#super[2] of bare membrane per leaflet,
which closes during the equilibration of the assembled system.

The tests below use three systems. POPC's area per lipid is the best measured of any lipid. A three to
one mixture of POPE and POPG is a standard model of a bacterial inner membrane, and the case
where the density is hardest to guess in advance and a published simulation value exists to
compare against. KcsA is a small channel whose orientation in a bilayer is tabulated, so it
stands in wherever a protein has to be let into the membrane.

#figure(
  placement: top,
  image("/figures/main.svg", width: 100%),
  caption: [*The machine, and building a membrane from one equilibrated patch.* (a) The
  _Legionella pneumophila_ Dot/Icm type IV secretion system the builder was written for, modeled
  on the structure of Dutka et al. @Dutka:2023 and shown in cross section. The red band across
  the top is the outer membrane and the green band is the inner membrane. The machine crosses
  both and reaches into the cytoplasm below. It is about 40 nm from side to side. There is no
  scale bar because the rendering's camera was not recorded with it. (b) The three steps at one scale. The 180 lipids of panels 1 and 2 are the same molecules, so
  the shrinking box is the whole of what the equilibration did. Head groups of one leaflet are
  drawn, and the grey lines in panel 3 mark where copies meet. (c) One lipid, marked red,
  interacted during the equilibration with four molecules past the patch's right edge. Those
  four are the open circles, drawn both where they sit inside the left edge and where
  periodicity put them beyond the right edge. In the right-hand picture a copy of the patch is
  laid alongside and the four are really there, the copy's own lipids, at the same distances.
  The dashed line is where the copies meet. (d) Three programs asked for the same 400 Å
  footprint from the same POPC template. The horizontal axis is twice that footprint divided by
  the number of lipids each program placed. The band is the measured value for POPC at 303 K
  @Kucerka:2011. The vertical axis is the shortest distance between heavy atoms of two
  different lipids, with a dashed line at the length of a carbon–carbon bond.],
) <fig:main>

= Implementation

MembraneBuilder runs in three steps. It places the lipids, relaxes them, and then builds the
full membrane out of copies of the relaxed patch. The middle step is a GROMACS job that the
program writes and the user submits.

*Placement.* Lipids are placed on a lattice at a requested area per lipid, each leaflet filled
independently, with heights set by the head group so that the two leaflets meet at a common
midplane. Overlaps are checked on real atom distances with a k-d tree that includes the
periodic images, and a lipid that cannot be placed without a contact is left out.

*Relaxation.* The program writes the inputs for a GROMACS job that minimizes the patch,
compresses it in the plane toward the expected area in stages, solvates it, warms it, and
finishes with a constant-pressure run with the in-plane box free. The patch is deliberately
placed loose, which makes the first minimization easy. The in-plane box then contracts until
the pressure is balanced, which sets the area per lipid.

*Tiling and carving.* Copies of the relaxed patch are laid side by side to the requested size. The
hole for a protein is cut on the protein's own atoms rather than on a bounding box: a whole
lipid is removed if any of its heavy atoms comes within 2.4 Å of any protein heavy atom, and
the search is periodic in the plane. The protein is expected with the bilayer normal along $z$,
which is how the Orientations of Proteins in Membranes database supplies it @Lomize:2012. The
molecule list the topology needs is counted off the finished structure rather than taken from
the composition the user asked for, because carving splits a species into two runs and because `grompp` pairs structure with topology by position
alone.

= Results

*Area per lipid.* Five POPC patches of 180 lipids
were compressed to different starting areas and handed to the barostat. Three started at
66 Å², one at 80 and one at 55. They finish between 64.0 and 65.6 Å². Scattering puts POPC at 64.3 ± 1.3 Å² at the
same temperature @Kucerka:2011, which every one of the five reproduces. Where the compression
stopped has no effect on the final area. The mixture behaves the same way. POPE and POPG
in a three to one ratio equilibrate to 56.2 ± 1.2 Å² against a published CHARMM36 value of
57.1 ± 0.6 Å² @BlancoGonzalez:2024.

*Tiling.* Nine copies of the relaxed patch, 1,620 lipids, run under the same conditions
give 63.7 ± 0.2 Å² against the patch's own 64.7 ± 0.9. The fluctuation falls by about the
factor of three that nine times as many lipids should give, as it would in a membrane with no
seam.

*Clearances.* In a 4.7-million-atom membrane tiled around
KcsA, the closest pair of lipid heavy atoms is 2.68 Å and the closest lipid atom to the protein
is 2.40 Å, both with the periodic images included. Both numbers were fixed before the tiling started.
The first is the patch's own, since tiling cannot bring two lipids closer than the patch
already had them, and the second is the cutoff the carving used.

*Structures from the database.* The clearances just given are from one protein, KcsA, which
we chose. We measured the same three on 1,000 we did not: entries drawn at random from the
Orientations of Proteins in Membranes database @Lomize:2012, each with a membrane sized to
its own footprint, tiled from a patch of POPE, POPC and POPG in a five to three to two ratio.
The program builds a flat bilayer, and each entry says whether its own reference membrane is
flat in the dummy beads that mark the leaflet boundaries, two heights for a flat membrane and
hundreds for a curved one. Of the 1,000, 983 are flat, and all 983 finished with the closest
pair of lipid heavy atoms no closer than the patch's own, no lipid within the carving cutoff
of the protein, and the atom count in the file equal to the one reported. The other 17 are
curved, their surface as much as 600 Å from the zero the database uses for a flat entry. Four
of those built as well. The other 13 stopped and said that the protein is not in the membrane
and not on it, and each of them builds and meets the same three measurements when it is given
the mean height of its own curved surface.

Reading the files took more care than building the membranes. Of the 1,000, 163 model part of
a side chain in two positions and carry both, and three hold an ensemble of as many as 32
models of the whole protein. A reader that takes every atom record returns atoms that are not
there, and the carve then cuts the membrane around them.

*Minimization.* @fig:main, panel d, compares three programs on the same membrane, each
structure taken as the program writes it. PACKMOL reaches the right density and leaves
overlaps. Grid placement constricts each lipid in the plane to reach a requested area. The
lipids stay apart, but the molecules come out distorted and the area lands short of the
measured one. Steepest descents on the three structures ends differently in each case. Ours
converges in 8 steps and the grid structure in 372 at ten times the energy. PACKMOL's does not
move at all. GROMACS reports the largest force in it as infinity, so no step is defined. A
first step a hundredth of the default, or fifty times it, changes nothing, and neither does
l-bfgs in place of steepest descents. Forces are summed per atom, so whether a membrane
overflows depends on how many bad contacts it carries as well as on how close the worst of them
is. Neither failure is permanent. Double precision repairs the same structures, and
PACKMOL-Memgen's own route minimizes with sander, which takes its 400 Å membrane from 7,305
pairs closer than 2 Å to a closest contact of 1.02 Å. The tiled membrane goes to GROMACS as
written, with nothing to repair.

*Cost.* The method simulates one patch and nothing else. The GPU time scales with the patch
rather than with the membrane, and it is spent once per composition. A patch of 180 lipids runs
at 430 ns/day on one L40S GPU, so 25 ns takes an hour and a half. How long the barostat needs is a property of the lipid rather than of the method. POPC is
flat from the first nanosecond. POPE:POPG takes about 25 ns, because phosphatidylethanolamine
head groups hydrogen-bond to one another and the bilayer tightens slowly. Assembling the
membrane afterward involves no simulation. Tiling a
relaxed patch to 13.9 million atoms takes 1.7 s on one laptop core, and building a
four-million-atom system with a protein hole, from reading the patch to writing the file, takes
about a minute.

= Conclusion

The patch has to be large enough to reproduce the measured density. Patches of
128, 180 and 264 lipids give areas per lipid of 65.4, 64.2 and 65.5 Å², all inside the experimental band, while a
32-lipid patch gives 67.3 Å² and falls outside it. Across that range the equilibration takes
between twenty minutes and two hours for each composition, so there is little to gain by going
small.

Tiling has limits, and they come from the copies being
identical. When the large system starts, the configuration carries an artificial periodicity at
the patch's own width, about 7.5 nm here. Thermal motion removes it, but only as fast as lipids
diffuse, which takes about a hundred nanoseconds here. The area per lipid is unaffected
throughout. A measurement that reaches that wavelength still needs a patch
wider than the feature of interest, and an undulation spectrum is the usual case. One
patch also carries one composition and one leaflet asymmetry, so a membrane whose two leaflets
differ needs a patch built that way.

The equilibration is done once per composition, so it need not be done by every user. A patch is a few megabytes, so a library of relaxed patches, one per composition and
force field, would reduce building a large membrane to copying coordinates. We
distribute the patches used here with the program and intend to add others.

#v(1em)

#text(size: 9.5pt)[
*Acknowledgements.* We acknowledge the Brigham Young University Office of Research
Computing for the computational resources that supported this work. We also thank the
College of Computational, Mathematical, and Physical Sciences at BYU for supporting
undergraduate student participation in this research. We thank Samuel Bills
and Brenden Stark for the Type IV secretion system simulations that the builder was written
for, and Dennis Della Corte and Grant J. Jensen for discussions.

*Generative AI disclosure.* Claude (Anthropic) was used to draft and revise text and, under
the direction of the authors, to write and test the code. The authors supervised the validation
and take full responsibility for the content.

*Funding.* This research was funded in part by the Chan Zuckerberg Initiative (CZI).

*Conflict of interest.* None declared.
]

#v(1em)
#set text(size: 9.5pt)
#bibliography("paper.bib", title: "References", style: "harvard-cite-them-right")
