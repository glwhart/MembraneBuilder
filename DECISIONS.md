# Decisions and reasoning

What we decided, and why, while getting the note ready. Newest entry at the bottom.
Measurements live in `RESULTS.md`; this file is the argument around them, so that
anyone picking the branch up can follow what was settled without having been in the
conversation.

## 23 December 2026

### Cayson's pull request is merged

His two commits are on `rewrite`, followed by one of ours that repairs four things in
them. The repairs, so nothing looks like it was changed silently:

- `Typst(_Legionella pneumophila_)` was a stray wrapper around the italics and would
  not have compiled as intended.
- `(cite Dr. Jensen Paper, Dutka et al)` is `@Dutka:2023`, already in `paper/paper.bib`
  with Jensen as an author.
- The box is written as 45 nm on a side rather than `45 x 45 x 45 nm`.
- One sentence used "simulations" three times.

The CHARMM-GUI and PACKMOL sentences were also reordered so that what the program does
comes before what it did to us. Two details from Cayson's email of this morning went in:
the build takes four or five days at this size, and the stage it fails at changes from
run to run. The note is still four pages in Oxford's template.

### The 41 minutes is ours, not Cayson's

Cayson's email remembered PACKMOL taking 41 minutes on the T4SS against CHARMM-GUI's
four or five days. That is also what PACKMOL took on our own 312-lipid test last week,
which was quoted to him in the message he was answering. Gus checked: Cayson does not
remember the figure independently. It stays out of the introduction's account of the
T4SS work and keeps its place in the PACKMOL measurement, where it was measured.

### Cayson's old speed figure is kept, but the comparison in it is not the one we need

`figures/speed_analysis.png` on `main`, from October 2025, is copied to
`paper/cayson-original/` with his original JOSS draft so it does not have to be dug out
of git again. It plots build time against protein size for CHARMM-GUI and for the first
version of MembraneBuilder, both axes logarithmic.

Two things about it decided what we do next. The comparison to the old MembraneBuilder
is no longer relevant, because this version assembles a membrane by a different route:
one small patch equilibrated once, then tiled. And the CHARMM-GUI curve stops at a
protein size of about 2 x 10^4 and a time of about 5,000 seconds, so the figure does not
contain the four-and-five-day failures Cayson describes. It shows CHARMM-GUI being about
a hundred times slower over the range where CHARMM-GUI still worked, and says nothing
about why its points stop.

### We are not rerunning CHARMM-GUI to reproduce those failures

The question was whether we could reproduce the four or five days, and the failures, and
put them in a figure. We decided against it, for reasons that are worth having written
down because the paper has to stand on this point.

CHARMM-GUI's Membrane Builder runs only on the Im lab's own servers. There is no offline
version and no API. Any time we record is therefore a time on someone else's shared
machine under whatever load it had that week, reached by clicking through a multi-step
wizard. A referee can fairly say that four days is a fact about their queue in December
2026 and not a property of the method, and we would have no answer to that. Cayson's
original figure has the same weakness.

Getting the shape of the curve would also mean submitting large builds that we expect to
fail, several times each, since the stage that fails changes from run to run. That is
days of their compute per point, spent deliberately, published as a benchmark of their
service failing. We would not do that without asking the Im lab first, and we could not
find a statement from them on whether scripted submission is allowed, so automating it
is out as well.

What we can defend without measuring anything is their published ceiling, 100 MB and
three million atoms, which is cited in the note already. Cayson's experience stays in
the text as experience, which is what it is, and is not plotted.

### What goes in the timing figure instead

Builders we can run ourselves, on our own hardware, with a clock we control. PACKMOL is
measured at five footprints already (`RESULTS.md`, 19 December): it stops without a
structure at 100, 150 and 200 Angstroms and gives up against a four-hour cap at 300 and
400, and what it does write has two heavy atoms between 0.15 and 0.48 Angstroms apart,
which no minimizer survives. PACKMOL-Memgen is the second comparator and is being set up
now. Our own builder's times at the same footprints are the third curve.

### One thing Cayson can do from anywhere

CHARMM-GUI emails you when a job finishes. If those messages are still in your mail,
Cayson, the submitted and completed timestamps in them would document the four or five
days with dates and job numbers, at no cost to anyone and without needing the computer
you left in California. That is better evidence than anything we could rerun.

### Addendum, same day: PACKMOL-Memgen is running after all

An earlier note in `RESULTS.md` said PACKMOL-Memgen could not be run because its
executable bit was unset. That was wrong, and the real obstacle is worth knowing if you
hit it: the wrapper's first line points at a Python in another user's conda environment
that we cannot read, so it fails before reaching its own code. The package is readable,
so it runs under an interpreter of our own. A 40 Angstrom bilayer builds in under two
minutes, with 1.90 Angstroms between the closest two heavy atoms of different residues.
The five footprints are queued as job 16663366.

With that, the timing figure has four curves, all measured here: this builder, the grid
program, PACKMOL and PACKMOL-Memgen. CHARMM-GUI appears in the text through its
published ceiling and through what the two of us saw, and not in the figure.

### The clash is the headline, not the clock

Gus, this morning, on the PACKMOL numbers: the scaling is interesting, but what matters is
that the structure is unusable when the run finishes. It dies in energy minimization. A
researcher who spends four or five days running PACKMOL again and again and never gets
something that runs has lost four or five days, and a faster builder that also failed would
not have helped.

Two things follow.

The introduction's PACKMOL paragraph now opens on what the search hands back rather than on
how long it takes, and ends on there being nothing to simulate at the end of it. The 41
minutes stays, because it is the honest cost of one attempt, but it is no longer the point of
the paragraph.

The timing figure changes shape. Wall clock against system size, with every curve rising,
invites the reader to compare slopes, and the slope is not the argument. What the figure has
to show is which of these runs produced a membrane anyone could use. The plan is the closest
pair of heavy atoms against the number of lipids, with the region below about 2 Angstroms
marked as the region where minimization fails, and the build time carried as a label on each
point rather than as the vertical axis. On that picture PACKMOL and the grid program sit in
the failing region at every size, and the tiled membranes sit above it. The design is settled
once PACKMOL-Memgen's five footprints come back.

### What our side of the comparison actually costs

Gus caught a slip in how the comparison was being described in conversation. Quoting 2.8 to
9.1 seconds for this builder against PACKMOL's 41 minutes counts only the placement, and
placement is not what this method costs. The patch has to be equilibrated first, and before
that compressed in stages, solvated and warmed.

The honest accounting, from `RESULTS.md`:

- A 180-lipid patch of about 70,000 atoms runs at 430 ns/day on one L40S, so its 25 ns of
  constant-pressure equilibration takes an hour and a half. The steps before it, minimization,
  the staged dry compression, solvation and warming, add roughly half an hour. Call it two
  hours of one GPU.
- That is paid once per composition, not once per membrane, and the relaxed patches ship with
  the package, so for a composition in the library it is already paid.
- Tiling afterward is the 2.8 to 9.1 seconds. A 13.9-million-atom membrane takes 1.7 s on a
  laptop core, and a four-million-atom system with a protein hole about a minute.

So on a small membrane PACKMOL is not slower than we are. At 312 lipids it answers in 41
minutes and the first POPC membrane costs us two hours. The two claims we can make are
different ones: what we hand back can be simulated and what PACKMOL hands back cannot, and our
cost does not grow with the membrane while theirs does until it stops finishing at all.

The note's Cost paragraph already states this correctly, and says that the patch equilibration
is what the method costs. The error was in conversation, not on the page, but it is the kind of
comparison that is easy to make by accident and worth having written down.

### Three corrections to our own argument, 23 December

Gus pushed on three things in a row and all three stick. Writing them down before any of
them reaches the paper.

**The 2 Angstrom line was not measured.** It came from PACKMOL's default tolerance, which is
a packing setting and not a statement about minimization. What we have measured is a bracket.
PACKMOL's structures, with closest heavy-atom pairs of 0.15 to 0.48 Angstroms, stall against
machine precision. The grid program's, at 1.48, converges in 372 steps. So the point where
steepest descents stops working is somewhere between about 0.5 and 1.5 Angstroms, and we do
not know where, and it is not one number anyway since it depends on the force field and on the
minimizer's step limit. No figure should carry a band at 2 Angstroms until something is
measured.

**We may be beating PACKMOL in a regime nobody uses it in.** PACKMOL is a general packing
program with something like 8,000 citations, not a membrane builder. People who build
membranes with it mostly reach it through a wrapper: PACKMOL-Memgen in AmberTools, or
Pestifer, and those wrappers pack something small. PACKMOL-Memgen's own help says a packed
system may crash on the first MD step and recommends that minimization be done on CPUs with
its `--minimize` flag. So the field knows the output comes out tight and has a procedure for
it, and we have not run that procedure. Until we do, "cannot be minimized" is our result with
our minimizer and not a statement about what a user of the tool would experience.

**Patch-and-tile is not new, and we have to say so.** Pestifer builds a small bilayer patch
with PACKMOL, 100 lipids per leaflet by default, and replicates it in x and y into what its
documentation calls a quilt, with one relaxation protocol for the patch and another for the
quilt. LipidWrapper takes patches out of pre-equilibrated planar bilayers to build curved
coarse-grained membranes. Replicating an equilibrated patch with `gmx genconf` is routine.
The note currently reads as though laying copies of a relaxed patch side by side is the new
idea. It is not, and a referee will know that.

What may still be ours, stated carefully and checked before it goes in: that the assembled
membrane needs no relaxation of its own, because the patch spent its equilibration against
its own periodic images and the joins reproduce those contacts, where Pestifer relaxes the
quilt; the scale, all-atom and about 100,000 lipids; carving the protein by shape rather than
by a bounding rectangle; and shipping relaxed patches so that the only expensive step is
already paid for common compositions.

Three things to do before the introduction can be trusted. Read Pestifer and cite it. Put
PACKMOL-Memgen's structures through the minimization its authors recommend. Measure where
minimization actually fails.

### What Pestifer actually does, and what is left for us

Read properly (documentation for version 3.34.1,
https://pestifer.readthedocs.io/en/stable/subs/buildtasks/make_membrane_system.html).

Since version 3.30 Pestifer builds a membrane from patches of about 100 lipids per leaflet,
grid-packed on an orthohexagonal lattice, relaxed by MD, and then tiled to full size and
cropped to the protein's footprint plus a margin. Its own word for the result is a quilt. It
is the route we take, arrived at independently, and it is in a released tool.

It goes further than we have in two places. It handles asymmetric bilayers, tiling each
leaflet from a patch of its own composition, and it measures the differential stress that
leaves. And it deals with what happens at a crop seam, where a lipid near one edge meets the
image of a lipid near the other: it scans the assembled membrane, deletes any lipid that
threads a ring or comes within 0.3 Angstroms across a seam, keeps a 2 Angstrom empty strip
along each seam, and rebalances the leaflets so the deletions do not leave a built-in stress.

Pestifer's documentation also states the principle our joins argument rests on: "When the box
holds a whole number of tiles in a direction, that direction has no seam." So that is not our
observation to claim. What differs is that Pestifer crops to the protein footprint and
therefore has seams to repair, while we tile whole copies and carve the protein hole inside
the tiled sheet, so the only new contacts in our membrane are at the hole. We should say this
plainly and cite them for the principle.

Pestifer is also careful to say that the protocol it automates, sizing each leaflet to the
equilibrium area of a symmetric bilayer of the same composition, is long-standing prior art
surveyed by Chaisson, Heberle and Doktorova (Membranes 13:629, 2023) and recommended by Park,
Im and Pastor (Biophys. J. 2021), and that what it contributes is the automation. That is the
right posture and ours should match it.

So the note's claim has to be rewritten. Tiling a relaxed patch is established practice. What
we can show is the scale, all-atom and about 100,000 lipids where these tools are used on
systems orders of magnitude smaller, the absence of any seam at all rather than seam repair,
carving the protein by shape, and a shipped library of relaxed patches so that the one
expensive step is already paid. An applications note that says exactly that is still worth
publishing. It is not the note we have written.

### Is there enough here for a paper? An honest inventory

Gus asked the question directly, so here is the inventory, for Cayson as much as for us.

**Not new.** Assembling a large membrane from one small equilibrated patch. The VMD membrane
plugin has shipped pre-equilibrated patches for years, LipidWrapper cuts patches out of
equilibrated bilayers, and Pestifer relaxes patches and tiles them. Shipping a library of
relaxed patches is not new either, for the same reason. Nor is the principle that a box
holding a whole number of tiles has no seam, which Pestifer's documentation states. Carving a
hole for a protein is in every builder.

**Defensible.** The scale: all-atom, about 100,000 lipids, 13.9 million atoms, with the
assembly itself taking seconds. These tools are normally used on systems orders of magnitude
smaller. No seam repair at all, because whole copies are laid down and the hole is carved
inside the sheet, where a builder that crops tiles to a protein's footprint has cuts to mend.
GROMACS-native rather than NAMD and psfgen. And one quantitative result we have not found
anywhere else: how small the tile can be. Patches of 128, 180 and 264 lipids all give areas
per lipid inside the experimental band, 32 lipids misses it by 3 square Angstroms, and below
128 the pipeline is unreliable for a reason we can name. Anyone doing patch-and-tile needs
that number.

**Undecided, and being measured.** Whether the standard route's structures are usable after
the careful minimization their authors recommend. If they are, our comparison weakens to
speed at sizes nobody else targets. If they are not, the note has a real result to stand on.

**Venue.** Bioinformatics judges a tool on usefulness and validation rather than novelty, so
an applications note is still reasonable if it is honest about what is established. JOSS
judges the software and makes no novelty claim at all, and its six-month public-development
rule may already be met, since the repository has been public since October 2025. The
introduction has now been rewritten to be accurate either way, with the prior art cited in
the text rather than left for a referee to supply.

**And a process note, which is mine.** The prior-art check should have happened in the first
hour of this work, before a draft was written around a claim, and it happened only because
Gus asked whether we were attacking a straw man. Measuring the competitors was not the same
as reading what they do, and I treated the first as if it covered the second.

### PACKMOL-Memgen after its own minimization

The measurement is in, and it goes against us. We ran PACKMOL-Memgen's recommended route on a
100 Angstrom POPC footprint, the whole thing: pack, parametrize through LEaP with lipid21,
ff14SB and tip3p, then minimize with sander. It took 963 seconds on one CPU node. Out of the
packer the closest heavy-atom pair belonging to two different lipids is 0.53 Angstroms. After
the minimization it is 1.48. The energy fell to -1.85e5 kcal/mol with an RMS gradient of 1.5,
and it stopped at the 500-step cap their script sets rather than at a convergence criterion,
but nothing blew up.

So at this size the standard route works, and the sentence we were building the note around,
that the packing route hands back a structure no one can run, is wrong. A researcher who uses
PACKMOL-Memgen the way its authors tell you to gets a usable membrane in a quarter of an hour.

Two details worth having. First, PACKMOL ends its 100 Angstrom run with "ENDED WITHOUT PERFECT
PACKING" and writes a second file marked FORCED, and the result is still fine after
minimization. Failing to reach the packing tolerance is normal for this tool and is not by
itself evidence of anything. We should not quote it as a failure. Second, the packer's output
gets worse as the box grows, not better: the closest inter-lipid pair is 0.53, 0.62, 0.29,
0.20 and 0.09 Angstroms at footprints of 100, 150, 200, 300 and 400 Angstroms, and the packing
time goes from 601 to 9,395 seconds over that range. We have only run their full route at 100
Angstroms. Whether the minimization still repairs a 400 Angstrom box, and whether LEaP will
parametrize one at all, are separate measurements and we should not guess at them.

What this leaves is a comparison about scale and cost rather than about usability. At the
sizes people normally build, PACKMOL-Memgen is a working tool and we should say so in the
note.

### Correcting the memgen number, and the full corrected table

The 1.48 Å I reported for PACKMOL-Memgen's minimized structure came from the old `closest.py`,
which keys molecules on the residue number. A lipid in the Lipid21 convention is written as
three residues, a headgroup and two tails bonded to each other, so that script was measuring
the bonds inside each lipid and calling them contacts between lipids. Measured properly, the
structure PACKMOL-Memgen's own route produces has its closest inter-lipid heavy-atom pair at
2.54 Å. That is a clean membrane, no worse than ours.

Everything re-measured with molecules identified correctly, closest inter-lipid heavy-atom pair
in Angstroms:

| footprint | ours | grid program | PACKMOL | memgen, packed | memgen, after its minimization |
|---|---|---|---|---|---|
| 100 Å | 2.68 | 1.48 | 0.48 | 0.53 | 2.54 |
| 200 Å | 2.68 | 1.48 | 0.28 | 0.29 | not run |
| 400 Å | 2.68 | 1.48 | 0.10 | 0.09 | running, job 16675102 |

Ours is 2.68 Å at every size because the worst contact is inside the patch and tiling cannot
make one closer, which is the claim the note makes and this is the measurement of it. The grid
program is 1.48 Å at every size, and every lipid in it has exactly one partner at that
distance, which is the grid spacing showing through.

The number that matters for the note is not the worst pair but how many bad ones there are.
One overlap in a relaxed neighborhood minimizes away at any separation we tested, down to
0.2 Å, which is measured in `RESULTS.md` under the eleven-point test. Pairs closer than 2.0 Å:

| footprint | ours | grid program | PACKMOL | memgen, packed |
|---|---|---|---|---|
| 100 Å | 0 | 176 | 476 | 253 |
| 200 Å | 0 | 664 | 1,871 | 1,341 |
| 400 Å | 0 | 2,856 | 17,625 | 7,305 |

The grid program's count is exactly half its lipid count at every size, so it is the lattice
again and not disorder. The two packers grow faster than the area does: PACKMOL's count rises
by 37 times between 100 and 400 Å while the membrane grows by 16, and memgen's by 29. That is
the scale argument, and it is now a measurement rather than an assertion.

### Why Cayson's build-time figure is being retired, and what takes its place

Cayson asked for his original figure back, build time against protein size with CHARMM-GUI in
red and MembraneBuilder in blue. Gus decided on 23 December to replace it. The reasons are
about what the note now argues, not about the figure's quality.

The old figure compares against one tool we cannot rerun. CHARMM-GUI runs only on the Im lab's
servers, so any time we recorded would be partly their queue rather than their method, and the
curve in the figure contains none of the four-or-five-day failures Cayson described, which are
the part of his experience worth showing. The data, the script and the R source are all gone;
only the PNG survives, in `paper/cayson-original/`, and it stays there.

It also compares the wrong things. The note's argument is no longer that the other tools are
slow, and it is no longer that they produce something unusable, because PACKMOL-Memgen's own
route produces a clean membrane in a quarter of an hour at a 100 Å footprint. The argument is
about what happens as the membrane grows.

The replacement is `figures/scaling.typ`, drawn the same way as the other figures, with every
number written into the file. Panel a is build time against footprint for the three routes we
can run, with a dashed line at the two GPU-hours our patch equilibration costs, so the reader
can see that we are not free either and that we are more expensive than anyone below about a
150 Å footprint. Panel b is the count of inter-lipid pairs closer than 2 Å. We used to
argue from the worst pair, and the eleven-point test took that argument away: one lipid pushed
to 0.2 Å from its neighbor minimizes in 76 steps. What the test does not cover is a lipid
threaded through another, which no minimizer can undo, and we have not looked for those in a
packed structure. Job 16688530 holds the separation at 0.5 Å and raises the number of bad
contacts instead, to measure where a membrane stops being repairable. Ours is zero at every size. PACKMOL's rises by 37 times between 100 and 400 Å while the
membrane grows by 16.

CHARMM-GUI's limit is cited rather than drawn, because its published ceiling is in atoms and
this figure's axis is a bilayer footprint. Putting a line on these axes would invite the reader
to compare a thin slab with the tall solvated box the T4SS actually needs.

The figure is in the supplement. The note has one figure and four pages in Oxford's template,
and both are still true with this added.

### What a packed membrane can and cannot become, and what the note now argues

Cayson's experience was that builds died in energy minimization on lipid clashes. Gus asked on
24 December why, if a single overlap minimizes away, that kept happening. Chasing it changed
the note's argument, so the measurements are worth having in full. They are in `RESULTS.md`
under the three entries dated 23 and 24 December.

The short version. GROMACS steepest descents stops dead on a packed bilayer, and the reason is
not a line search that overshoots, which is what we had been writing. The largest force in the
system is reported as infinity. It has overflowed single precision before any minimizer sees
it, and nothing in an `.mdp` file recovers from that: a first step a hundred times smaller, ten
and fifty times larger, and l-bfgs instead of steepest descents all end identically, at machine
precision with no atom moved.

Where the overflow happens depends on two things together, not on the worst contact alone and
not on the count alone. Holding the worst contact fixed by construction and varying the number
of bad contacts, fifteen of them repair down to about 0.13 Å, fifteen hundred still repair at
0.2 Å, and forty-five hundred overflow at 0.3 Å, which is a separation that is harmless on its
own. Forces are summed per atom, so an atom pressed from several sides overflows where an atom
pressed from one side does not.

None of that is a statement about membranes. PACKMOL-Memgen's full route at a 400 Å footprint,
4,776 lipids, takes a structure with 7,305 pairs under 2 Å and a 0.09 Å worst contact and
repairs it to a 1.02 Å worst contact with three pairs left. sander is double precision. So a
packed bilayer is usable at every size we have built, and what cannot repair it is the
standard GROMACS route.

This is almost certainly what Cayson ran into. A stalled `gmx` minimization tells a user
nothing about whether the structure was salvageable, and the message it gives looks the same
whether the membrane is beyond help or one program away from being fine.

What the note says now. The comparison is no longer that the packing routes produce something
unusable. It is that they need a repair step, in a second program and under a second lipid
force field, and that a user heading for GROMACS has to carry the membrane across from Amber.
Ours is handed to GROMACS as written and converges in eight steps. The boundary and the
overflow are a new supplement section, "Where a minimizer gives up", with the table; the note
itself gives two sentences and points at it.

Two things we could not do. There is no double-precision GROMACS on the cluster, so the
natural control is missing, and we say so in the supplement. And the boundary was measured on
our own membranes with lipids pushed together deliberately, not on packed output, because that
is the only way to vary the two quantities independently.

### Venue: Bioinformatics, as an Applications Note

Gus decided on 25 December, after the last measurement the decision was waiting on came back.
JOSS was the alternative and is not needed. The Applications Note category is judged on
usefulness and validation rather than novelty, and the validation is now measurements against
three other routes rather than assertions about them.

One thing has to change before submission. Oxford allows about 2,000 words of main text
alongside one figure, and the note runs 2,089. Roughly a hundred words have to come out, and
the place to find them is the introduction, which now carries both the PACKMOL measurements
and the overflow explanation.

### 29 December 2026: Gus's handwritten pass over pages 1–3

Gus read the note on paper and marked the first three pages. The photographs are in his own
Drive folder, not the repository; what he asked for is recorded here, because several of his
marks are arguments and not wording.

**The density objection, and the answer the note now gives.** Against the Summary's complaint
that other builders want "a density of lipids the user has to supply in advance" he wrote *why
is that bad? what else would you do?*, and beside our own claim, *it equilibrated to that
precisely b/c we supplied the density in advance*. He is right that the patch is compressed
toward an estimate, so the Summary cannot simply contrast "supplied" with "equilibrated". It
now says why a supplied area is a problem, that the membrane comes out at the chosen area
whether or not the force field agrees, and the Introduction states the evidence that ours does
not depend on the input: patches started at 55 and at 80 Å² equilibrate to the same 64 Å².

**One clash is not the argument; the count is.** Beside PACKMOL's 0.5 Å pair he wrote *just one
clash — is that a problem?* and, against the sentence that called it a third of a
carbon–carbon bond, *dramatic — not scholarly*. Our own boundary measurement says he is right:
a single overlap minimizes away, and fifteen of them repair down to 0.13 Å. The Introduction
now reports what PACKMOL leaves as a count, 476 pairs under 2 Å at a 100 Å footprint and 17,625
at 400 Å, and says plainly that the count is what matters.

**Atom count has nothing to do with clashes.** He circled "so the lipids" in "the bilayer is
most of the system by atom count, water aside, so the lipids have to go in without the
overlapping atoms that crash a run" and asked *why does B follow from A?* It does not. The
clause is gone.

**Other changes he asked for.** "The established builders handle this size poorly", not "meet
this size badly". The PACKMOL sentence reversed so the tools come before the program. A
paragraph break and a segue before PACKMOL-Memgen. "Like CHARMM-GUI" added where we say a
search leaves overlaps behind, because CHARMM-GUI leaves them too. The cost of the repair
stated ("most of it the packing"). "Taller box" said what it is taller than. "We add the scale,
and an assembled membrane that needs no repair" marked *awkward, AI tell* and rewritten.
"Nothing clashes where the copies meet, because of what the patch's own equilibration already
did" marked *doesn't sound like a scientist* and replaced with his own sentence: clashes do not
occur at the edges of patches when they are joined together, because of the periodic boundary
conditions. The seam and the protein hole marked *two different ideas* and split into two
paragraphs, with the amount he asked for about removing lipids that overlap the protein: 32 of
the 191 lipids in a leaflet's window around KcsA, leaving about 2,500 Å² of bare membrane per
leaflet. The Implementation opening now names the first step before the middle one.

**Still open.** He asked whether Figure 1 should include a picture of the T4SS itself. And the
main text now runs 2,119 words against the 2,000-word guideline, though the Oxford template
still lays it out in four pages, which is the limit Oxford enforces.

### 29 December 2026: cholesterol

Gus asked for a cholesterol patch. The force field already had the molecule: CHL1 is in
`charmm36-jul2022.ff/lipid.rtp` with its charges and bonds. What was missing was coordinates,
and nothing on the cluster or in the repository contained a cholesterol.

The renaming we expected to have to do turned out to be one atom. The PDB chemical component
dictionary entry for cholesterol, CLR, names its atoms in the IUPAC steroid numbering, C1
through C27 with the hydroxyl oxygen, and CHARMM uses the same numbering. The two heavy-atom
name sets match exactly except that the oxygen is O1 there and O3 here. We took the ideal
coordinates from the component definition, dropped its hydrogens, renamed that one atom, and
let `pdb2gmx` put the hydrogens back from the residue topology. It built 74 atoms, 386.66
a.m.u. and zero net charge, which is C27H46O. The template is `tests/data/CHL1.pdb`.

`patch` gained an `--area-target`. The staged compression had a fixed target of 66 Å², which
is a phospholipid number. A bilayer at 30 mol% cholesterol condenses to about 50, so without
the flag the compression stops well short and the barostat has to walk the box a long way. The
default is unchanged, so nothing that worked before changes.

The first mixture is POPC with cholesterol at 7:3, 214 molecules, which compresses from a
112 Å box to about 73. Job 16839998, one L40S.

### 29 December 2026: what the note says the problem is

Two framings got written into the Summary and then taken out again, both on Gus's reading, and
they are recorded here so they do not come back.

The first was tension. The note said that building at an area per lipid the user supplies
leaves the bilayer at that area "whether or not the force field agrees", which was meant to say
that a wrong area is held against the force field's own equilibrium value. Under semi-isotropic
constant pressure, which is what these systems run under, the barostat relaxes the box to the
force field's area whatever the build started at, so no tension survives. The claim only holds
under constant area or constant volume, which is not our case, and we have no measurement
behind it. Out.

The second was not knowing the density. Gus: "I think in general, people know the approximate
density. The thing we kept running into is that our simulations would crash." Our own runs bear
that out. We gave PACKMOL the measured POPC area and it still left 476 pairs under 2 Å, so the
overlaps come from the packing search and not from a bad guess at the density.

What the note claims now is the thing we actually hit. A builder has to hand back a structure
that will run. Pack the lipids tight enough for bilayer density and atoms are left on top of
each other, which crashes the first step. Place them loose enough to avoid that and the bilayer
has holes in it, which is why our own placement is followed by staged compression. That
dilemma, not the density and not the tension, is what one equilibrated patch gets around.

## 29 December 2026: panel (d), and why panel (c)'s labels were small

Gus asked whether panel (d) earns the area it takes, and then whether its
vertical axis measures what matters, given the note says a single clash
minimizes away and it is the number of clashes that defeats a minimizer.

**The axis stays the closest heavy-atom pair.** The alternative was plotted and
thrown away. Putting the number of pairs closer than 2 Å on the axis needs a
threshold line to mean anything, and that line is not horizontal: the boundary
runs in the supplement held the worst contact at 0.2 to 0.3 Å and varied only
the count, so "about 4,500 fails" is a statement at that severity. Grid
placement's worst contact is 1.48 Å and its 2,856 pairs minimize in 372 steps.
One rule drawn across all three points would have put grid placement just under
a cliff it is nowhere near. Both variables rank the three programs the same way
here, so the tie goes to the measure that needs no threshold and does not scale
with the size of the membrane: 17,625 pairs is a fact about a 400 Å membrane
and means nothing to someone building 200 Å.

**Panel (d) is smaller and panel (c) is wider,** and the real cause of panel
(c)'s tiny lettering was neither. A panel width in main.typ is a scale factor,
not a size. tiling.svg was drawn 419 pt wide and placed at 285, so its 8.5 pt
labels printed at 5.8 pt. Both panels are now drawn at close to the size they
are placed at, by `ang` in tiling.typ and `w` and `h` in compare.typ, and their
lettering matches the rest of the figure. The figure is 470 × 368 pt, shorter
than the 470 × 381 it replaces.

**The numbers panel (d) plots are out of the Minimization paragraph.** PACKMOL's
0.13 Å contact and grid placement's 56 Å² were in the figure and in the text.
The text now says what the figure cannot: that PACKMOL leaves overlaps, that
grid placement constricts each lipid in the plane, and that its molecules come
out distorted. Eight words, not the twenty-five hoped for; that paragraph was
already lean.

## 29 December 2026: four more systems from the literature, and the two bugs they found

Gus asked for builds on published systems at the same scale, as tests in the
wild. Structures come from the OPM database, which publishes membrane-oriented
coordinates, so the bilayer plane is given rather than inferred the way we had
to infer it for the Legionella OMC. All five use the same 5:3:2 POPE:POPC:POPG
patch, so what varies is the protein and not the lipid.

| system | PDB | protein atoms | membrane | lipids kept | removed | closest lipid to protein | closest lipid pair |
|---|---|---|---|---|---|---|---|
| GspD secretin, type II secretion | 5WQ7 | 62,602 | 220 A | 1,005 | 615 | 2.48 A | 2.53 A |
| R388 type IV secretion core complex | 6GYB | 71,016 | 294 A | 2,007 | 873 | 2.43 A | 2.53 A |
| membrane attack complex | 6H03 | 114,344 | 367 A | 3,584 | 916 | 2.42 A | 2.53 A |
| gasdermin-D pore | 6VFE | 74,964 | 367 A | 2,947 | 1,553 | 2.41 A | 2.53 A |
| Legionella Dot/Icm OMC | Dutka 2023 | 424,975 | 514 A | 6,884 | 968 | 2.40 A | 2.53 A |

The closest pair of lipid heavy atoms is 2.53 A in every one of them, which is
the patch's own value, so tiling introduces no contact in any of the five. Each
build takes between six and forty-five seconds.

**Two real bugs, neither of which the Legionella case could have found.**

*Residue numbers over 9,999.* The PDB residue column holds four digits, and a
depositor who overflows it writes `****`. Both of the two largest entries do.
`read_pdb` called `int()` on that and stopped. It now rebuilds the numbering,
starting a new residue when an atom name repeats, since names are unique within
a residue. This is the same class of problem as the atom-serial cap that made us
read by extension rather than as PDB, and it is worth one sentence in the note.

*The protein was placed at the middle of the box, not on the bilayer.*
`center_protein` put the protein's heavy-atom center at `0.5 * box[2]`, with a
docstring saying that this is the midplane of the bilayer. It is not, because
the box is then made taller to hold the protein and the bilayer stays where the
patch left it. With a tall protein the two could be a hundred angstroms apart,
and the build then quietly removed no lipids at all. The midplane is now
measured from the phosphate planes of the tiled membrane, the protein is placed
against that, and the two are lifted together so the water above and below is
equal. A new `--membrane-at Z` names the height in the protein's own file that
belongs at the midplane, which for anything out of OPM is zero.

## 30 December 2026: run the tests on the cluster, because this Mac cannot

Changing `center_protein` to take the measured midplane broke its three
callers, two tests and `figures/make_data.py`, and the break went out in a
push because there is no pytest on the Mac the work is done on and the build
was being used as the only check. A build exercises one path; it says nothing
about the rest of the suite.

There is pytest in the cluster venv now, and the whole repository goes over
with rsync:

```
rsync -a --delete --exclude .git --exclude __pycache__ --exclude paper \
      ./ ssh.rc.byu.edu:membranebuilder/mbtest/
ssh ssh.rc.byu.edu 'cd ~/membranebuilder/mbtest && \
    PYTHONPATH=src ~/membranebuilder/memgen/venv/bin/python -m pytest -q'
```

47 tests, 25 seconds. Run it before every push.

Two tests came out of the defect itself. One stretches the box to three times
the membrane's height and insists the protein still lands on the lipids, which
is the case that put the membrane attack complex a hundred angstroms off. The
other checks that `--membrane-at 0` sends z = 0 in the protein's own file to
the midplane, which is what a structure from OPM needs.

## 30 December 2026: a thousand structures from the OPM database

The sweep that had run on 150 structures was widened to 1,000, drawn at random with seed 7
from the 8,915 primary structures of the OPM database. Each one is stripped of its dummy
beads, given a membrane sized to its own footprint plus 40 Å up to a 420 Å cap, and built
from the 5:3:2 POPE:POPC:POPG patch at `~/icmx/memb/patch.gro`. The scripts are
`~/opm_fetch.py` and `~/opm_more.py` to download, `~/opm_build.py` to build, and the output
is in `~/membranebuilder/sweep/sweep.out` and `sweep.tsv` on the cluster.

**987 of the 1,000 built clean.** In every one of them the closest pair of lipid heavy atoms
is 2.53 Å, the patch's own, so tiling never made a contact worse anywhere in the set. No
carve left a lipid inside the 2.4 Å cutoff. No atom count disagreed with the report. The
whole set took 55 min on four cores.

**The 13 that stopped are all curved-membrane entries, and the guard is right about them.**
The message was the one added with `check_placement`: the protein is not in the membrane and
not on it. Checking their dummy beads settles why. A flat OPM entry has beads at exactly two
heights, ±15 Å, with the midplane at zero. All 13 of these have beads at hundreds of distinct
heights and a surface sitting 26 to 600 Å from zero, so `--membrane-at 0` asks for the
bilayer in the wrong place. Six are proteins that bend membranes (Bin1/amphiphysin, PACSIN
1/2/3, MscS open and closed); the rest are large respiratory and photosynthetic assemblies
modeled curved. `~/recheck.py` rebuilds all 13 at the mean height of their own curved
surface, and all 13 then build and pass the same three checks. So the real count is 1,000 of
1,000, with 13 of them needing to be told where their membrane is.

**Reading the files was the weak point, not building the membranes.** Counting the dialects
across the 1,000 (`~/dialects.py`) found that 163 carry alternate locations, three are
ensembles of 10, 20 and 32 models, seven use insertion codes, 46 leave the element columns
blank, and 244 declare a cell that is not rectangular. The reader took every atom record, so
those 163 were built with two copies of part of the protein about a bond length apart and
those three with up to 32 superimposed copies. Nothing crashes. The carve cuts the membrane
around atoms that are not there and the build reports a clearance it does not have.

That is fixed in `read_pdb`: the first alternate location of each atom wins, reading stops at
the first `ENDMDL`, a cell whose angles are not right angles leaves the box unset rather than
being rounded to its diagonal, and `.gz` input is decompressed on the way in. `read_gro` now
refuses a triclinic box instead of silently keeping its diagonal. `tests/test_dialects.py`
holds one test per case with the count from the sweep in its docstring, so the reason each
one is there is on the page.

**The lesson for the rest of the work.** The 150-structure sweep passed 150 of 150 and told
us nothing about any of this, because every check it made was on the membrane and none on
the protein that was read. A check is only worth what it looks at.

## 30 December 2026: the 32-lipid tiling anomaly, run down

The open question was why tiling the 32-lipid POPC patch gives a closest heavy-atom pair of
1.51 Å when the patch itself reports 2.68, and why nothing like it happens at 128 lipids or
above. It is not a tiling defect. It is `make_whole` being used outside the range its own
docstring gives for it.

A lipid that the periodic box cut in two is put back together by moving each atom to the
nearest periodic image of the lipid's first atom. That rule tells the two sides of the cut
apart only while the molecule is shorter than half the box. The 32-lipid patch is 32.8 Å
square, so half is 16.4 Å, and a POPC molecule reaches up to 28.6 Å. 18 of its 32 lipids are
over the limit, and `make_whole` moves atoms in them by as much as a full box length onto the
wrong side. The 128-lipid patch is 64.7 Å square, no molecule reaches half of it, and
`make_whole` moves nothing at all, which is why the anomaly stops there.

`make_whole` now raises when a molecule it moved still reaches past half the box, which is
the one case the rule cannot resolve. A molecule that was cut and correctly reassembled comes
out spanning much less than half, so the test does not fire on the normal case; the two tests
in `tests/test_pathologies.py` hold both. The real `popc_32.pdb` now stops with "18 of 32
molecules reach further than half the 32.8 by 32.8 A box".

This gives a second, independent reason for the patch floor already argued from the area per
lipid, and it lands in the same place: about 60 Å across, about a hundred lipids. It is in
the supplement and in `data/patches/README.md`.

## 30 December 2026, afternoon: the sweep repeated against the fixed code

Everything above was found by the first pass, which ran with the reader that took both
alternate locations and the neighbor search that wrapped in z. The whole sweep was run again
against the fixed code and the counts are unchanged: 0 CRASH, 0 SUSPECT, 12 GUARD, 1 RESTING,
987 of 1,000 clean, closest lipid pair exactly 2.53 Å in all 987 and no carve inside 2.4 Å.
The first pass is kept as `sweep1000_firstpass.out` on the cluster for the comparison.

What did change is what the guard says. With the wrap gone it reports the real distance, so
PACSIN 2 now reads 476 Å instead of 53 and Respiratory complex I 291 Å instead of 52. The
old numbers were the distance to the wrapped image, which is the defect, and they happened to
be over the 10 Å threshold anyway, which is why the guard fired on the right 13 structures
for the wrong reason.

Three numbers in the supplement moved with the rerun and are corrected there: the smallest
hole is 1 lipid rather than 2, the largest approach 4.58 Å rather than 4.47, and the slowest
build 18.5 s rather than 19.0.

## 31 December 2026: the sweep reported by what the program is for

Two changes to how the thousand-structure sweep is reported, neither of them a change to the
sweep.

**The holes are not there when the lipids are placed.** The Summary said that spacing lipids
out to avoid overlaps "leaves holes in the bilayer." Gus: spacing them does not cause holes
immediately, the holes emerge after equilibration. It now says the spacing leaves the bilayer
below its natural density, where holes open as it equilibrates. The cover letter said the same
thing and is corrected with it.

**983 of 983, not 987 of 1,000.** The note reported 987 clean builds out of 1,000 and then
explained the 13 that stopped, which reads as a 1.3% failure rate with a caveat attached. It
is not one. This program builds a flat bilayer, and an OPM entry says whether its own
reference membrane is flat in its dummy beads: two distinct heights for a flat membrane,
hundreds for a curved one. That test is a property of the entry and has nothing to do with
whether our build succeeded, so it can be applied first.

Cross-tabulated over all 1,000 (`~/flatcheck.py`):

| | built clean | stopped |
|---|---|---|
| flat reference membrane (983) | 983 | 0 |
| curved reference membrane (17) | 4 | 13 |

Every flat entry built, with no exceptions. Four of the curved ones built as well, which is a
bonus and not a claim we make. So the note now states the scope first and reports 983 of 983,
with the 17 curved entries named as outside what the program builds and the guard catching 13
of them. The numbers reconcile exactly with the earlier reporting: 987 = 983 + 4.

The supplement carries the same framing, and @tab:sweep still ranges over the 987 that
finished, since that is the set the three measurements were taken on.

## 31 December 2026: the sweep repeated from the cholesterol patch

The POPC and cholesterol patch is shipped with the program and had been built exactly once. It
is the one shipped patch where a third of the molecules carry no phosphorus, so it is the only
one that takes the fallback path when the leaflet planes are found. Job 16955671 ran the same
1,000 OPM entries against it, 1 h 15 min.

The outcome is the same entry for entry as the POPE:POPG sweep. The same 983 flat entries
finished, the same 12 hit the guard and the same one (7ain) was reported as resting on the
membrane rather than crossing it. The closest pair is the patch's own 2.62 A in 985 of the 987
that finished and 2.63 A in the other two, never below it. The closest approach runs 2.40 to
3.82 A, with nothing under the 2.4 A cutoff. Holes cut run 3 to 2,622 lipids and the slowest
build is 22.4 s.

Two sweeps that agree entry for entry, on patches with different compositions, different
closest pairs and different routes to the leaflet planes, say the result is a property of the
method and not of the patch. Both result files are shipped in `validation/`.

## 31 December 2026: version 1.0.0, and the rewrite becomes the repository

The note was ready to submit, and submitting it means pointing a reader at
`github.com/glwhart/MembraneBuilder`. The default branch there was still the
original program. Anyone following the link would have arrived at the code the
rewrite replaced, the one that mirrors the lower leaflet and writes coordinates
that cannot be read past 9,999 lipids, with a half-written JOSS submission
beside it.

So `main` now holds the rewrite's content, as commit `ebeae5c`. It is a merge
with two parents, the old `main` and the rewrite, so the whole of the original
history is still reachable and no commit was deleted or rewritten. The `rewrite`
branch still exists and points at the same tree.

The version string had been `0.1.0` since the first commit of the rewrite. The
release that accompanies the note is the first one anyone outside is asked to
install, so it is `1.0.0`, in `pyproject.toml` and in
`src/membranebuilder/__init__.py`. It is tagged `v1.0.0` and released on GitHub
at https://github.com/glwhart/MembraneBuilder/releases/tag/v1.0.0, and the test
suite passed on Python 3.10 through 3.13 on that commit.

The archive DOI the cover letter still carries as `TODO-DOI` is the one piece
left. Zenodo mints it from a GitHub release once the repository is linked to a
Zenodo account, which only the account holder can do.

## 31 December 2026: the Zenodo archive, as a draft with a reserved DOI

The same arrangement as the last two submissions. Zenodo record 25841682 is a
draft, not published. Its DOI, 10.5281/zenodo.25841682, is reserved, so the note
and the cover letter can cite it now, and it resolves when the record publishes
at acceptance. The record holds the v1.0.0 source archive, 31,553,809 bytes,
taken from the GitHub tag.

A reviewer who wants the archived copy rather than the repository can use a
preview link. That link is deliberately not in the repository, which is public;
it sits in `paper/.zenodo-preview-link`, which `.gitignore` excludes. It is also
less needed here than it was for the other two papers, since the code is already
public at the tagged release.

The script that made the draft is `~/mb_zenodo.py` on the cluster, which reads
the token from `~/.zenodo_token` there. It has no publish command, on purpose.
