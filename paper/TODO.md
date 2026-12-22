# What this draft still needs

The text is written and every number in it comes from our own runs, recorded with its date in
`../RESULTS.md`, except the two literature values, which were read out of the papers.

## Before submission

- **A tagged release and an archive DOI.** Bioinformatics wants the software available for two
  years after publication. The release is cut and the DOI minted once the numbers are final,
  not before.
- **Whether the paper points at `glwhart/MembraneBuilder` or `caysonjh/MembraneBuilder`.** It
  currently points at the first, where the rewrite lives on the `rewrite` branch. If the
  rewrite goes back as a pull request, the URL changes.
- **Cayson's agreement to the MIT license.** The file is in the repository with both authors
  and Brigham Young University on the copyright line.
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
