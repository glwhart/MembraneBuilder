# What this draft still needs

The text is written and every number in it comes from our own runs, recorded with its date in
`../RESULTS.md`, except the two literature values, which were read out of the papers.

## Before submission

- **A tagged release and an archive DOI.** Done, 31 December 2026. Release `v1.0.0` is tagged
  and released on GitHub, and the Zenodo draft 25841682 holds its source archive under the
  reserved doi 10.5281/zenodo.25841682, which publishes at acceptance.
- **Whether the paper points at `glwhart/MembraneBuilder` or `caysonjh/MembraneBuilder`.**
  Settled: `glwhart/MembraneBuilder`, whose default branch is now the rewrite itself rather
  than the program it replaced.
- **Cayson's agreement to the MIT license.** Given, by phone, 31 December 2026, together with
  his approval of the submission.
- **Format: checked, it fits.** `python3 paper/make-oup.py` sets the note in Oxford's
  oup-authoring-template, which ships with TeX Live, and compiles it. At the full-page trim
  Bioinformatics uses it comes to four pages with the last one nearly empty, so there is room.
  At the smallest, book-sized trim, which the journal does not use, the references spill onto a
  fifth page. The Typst file stays the source; the LaTeX is generated and not committed.

## Judgement calls worth a second opinion

- **The supplement names KcsA's hole figure and four tables.** If the note runs long in
  Oxford's template, the first thing to move is the cost paragraph's detail.

## Checked, 17 December 2026

- **POPC, 64.3 ± 1.3 Å² at 30 °C.** Kučerka, Nieh and Katsaras (2011), Table 1, read in full.
  Our runs are at 303 K, so 64.3 is the right column. An earlier draft also claimed their
  phosphate planes are 37 Å apart; that number is not in the paper's tables, which report the
  Luzzati thickness instead, so the thickness comparison was dropped rather than guessed.
- **POPE:POPG 3:1 at 57.1 ± 0.6 Å² in CHARMM36.** Blanco-González *et al.* (2024), read in
  full. They ran CHARMM36 under two parameter sets, which they call CHARMM and CHARMM-O, and
  57.14 is the first. Which set is closer to our protocol has not been checked.

## Decisions

- **Fourth draft, from the red/blue markup** (`paper/scan_22dec_1438.pdf`, marks on the second
  -> third draft diff). The Summary no longer blames established builders for taking a density
  from the user: "not a problem in and of itself. The bad placement is the problem." Its
  "13.9 million atoms" is rounded to fourteen million ("too specific" for a summary; the exact
  figure stays in Results). "Simulated against its own periodic images" was queried with
  "against?" and is now "spent its equilibration surrounded by". The figure caption gets a
  plain title back: "you can still have a title/heading, just don't use this style, which is a
  strong AI tell" -- the tell was the three-part announcement, not the bold run-in.
- **Area per lipid is not a density** (judgment call, 22 Dec). In the Conclusion he inserted
  "densities of" before "65.4, 64.2 and 65.5 A^2". Those numbers are areas, so the insertion
  went in as "areas per lipid of". The Summary's "a density of lipids" is his wording and is
  dimensionally right, so it stands.
- **Third draft, from the 22 December markup** (`paper/scan_22dec_0938.pdf`). Six more AI tells
  rewritten. The stereocenter sentence in Implementation and the handedness sentence in Results
  are both gone, struck together: "why say this?" beside the second once the first was cut. The
  run-in heads are nouns throughout now (Placement, Relaxation, Tiling and carving), and the
  figure caption's bold run-in title is dropped. "Builders" was marked as jargon, so the word is
  "membrane builders" where it stands alone and "programs" in the comparison.
- **The force field does not decide the area per lipid** (Gus, 22 Dec). Beside "the area per
  lipid is the one the force field settles on" he wrote "the force field doesn't decide, the
  researcher does." The claim stays, since it is the paper's point, but without the
  personification: the area is "the one the patch equilibrated to rather than one supplied in
  advance."
- **"On this size problem the established membrane builders are inadequate."** Gus struck the
  sentence that said we ran the established builders ourselves and offered four verbs in the
  margin, "encompass?", "fail?", "don't work?", "are inadequate?". Took the last as the most
  measured. The evidence that we ran them is still there, in the PACKMOL test.
- **Figure 1, panel a is stacked** (Gus, 22 Dec: "maybe show 2 in a below rather than beside
  1"). Steps 1 and 2 are the same 180 molecules, so putting them one above the other at one
  scale makes the shrink a direct comparison, and step 3 sits beside both. The lipid dots in
  panels a and b are darker, which he also asked for.

- **Venue.** Bioinformatics applications note (Gus, 17 Dec 2026). Four pages, about 2,000 words
  with one figure, title page and short structured abstract and then text, software free to
  non-commercial users and available for two years.
- **Author list and order.** Hamilton then Hart (Gus, 17 Dec 2026).
- **One figure, three panels** (Gus, 19 Dec 2026). The protein-hole figure and the tables moved
  to the supplement.
- **Acknowledgements and funding** (Gus, 19 Dec 2026). No grant supported this work directly,
  but CZI funded the group for two years and the work is cryo-EM related, so the funding line
  follows MotorBench: "funded in part by the Chan Zuckerberg Initiative (CZI)", no award number.
  Acknowledgements credit BYU's Office of Research Computing, the College for undergraduate
  participation, Samuel Bills and Brenden Stark, and Dennis Della Corte and Grant J. Jensen.
- **No revision history in the note** (Gus, 21 Dec 2026, reversing 19 Dec). Beside the Results
  clause that called grid placement "how an earlier version of this program worked" he wrote
  "no history please", and beside "dropped rather than squeezed" in Implementation, "Are we
  referring to v.1 of membrane builder? The reader does not know about that." Both allusions
  are gone. The grid data point in panel c stays, described by what the method does and not by
  whose program it was, which is how the supplement already had it.
