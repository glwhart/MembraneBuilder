# What this draft still needs

The text is written and the numbers in it come from our own runs, recorded in
`../RESULTS.md`, except the two below, which have now been read out of the papers.

## Checked, 17 December 2026

- **POPC, 64.3 ± 1.3 Å² at 30 °C.** Kučerka, Nieh and Katsaras (2011), Table 1,
  read in full. The table gives 62.7, 64.3, 67.3 and 68.1 Å² at 20, 30, 50 and
  60 °C. Our runs are at 303 K, so 64.3 is the right column. The draft used to
  claim their phosphate planes are 37 Å apart as well; that number is not in the
  paper's tables, which report the Luzzati thickness instead, so the thickness
  comparison has been dropped rather than guessed.
- **POPE:POPG 3:1 at 57.1 ± 0.6 Å² in CHARMM36.** Blanco-González *et al.* (2024),
  read in full. Their words: the POPE:POPG (3:1) system ranges "from 57.14 ± 0.57
  Å² in CHARMM to 61.55 ± 0.77 Å² in Slipids". Note that they ran CHARMM36 under
  two parameter sets, which they call CHARMM and CHARMM-O, and the quoted 57.14 is
  the first. The difference matters for POPE, where pure-lipid values are 54.55
  and 57.16 Å². Which set is closer to ours has not been checked.

## Still open

- **The motivation paragraph rests on our own experience, not on a measurement.**
  It says a packing search can run for days and still return a structure that
  stops the first minimization. That is what happened to us, and a referee may ask
  for a number. A head-to-head against the grid-and-constrict program this one
  replaces would give one, but that program is a co-author's, so running it as a
  comparison is Gus's call.
- **Length.** 1,561 words with three figures and a table. Oxford allows about
  2,000 words plus one figure in four pages, so this will need trimming or a
  figure moved to the supplement.

## Decisions

- **Author list and order.** Hamilton then Hart, as the published paper had it
  (Gus, 17 Dec 2026).
- **Which repository the paper points at.** It currently points at
  `glwhart/MembraneBuilder`, where the rewrite lives on the `rewrite` branch. If
  the rewrite goes back to `caysonjh/MembraneBuilder` as a pull request, the URL
  changes.

## Before submission

- A tagged release and a Zenodo DOI, so the availability statement points at a
  version and not a branch.
- Acknowledgements and funding.
- A supplement with the full validation table, the equilibration protocol and the
  mdp files.
