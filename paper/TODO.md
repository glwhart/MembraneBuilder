# What this draft still needs

The text is written and the numbers in it come from our own runs, recorded in
`../RESULTS.md`, except where noted below.

## Numbers taken from the literature, not yet checked against the papers

- **POPC, 64 to 68 Å² with phosphate planes 37 Å apart**, attributed to Kučerka,
  Nieh and Katsaras (2011). The journal, volume and pages are confirmed. The
  values are from memory and have to be read out of the paper.
- **POPE:POPG 3:1 near 57 Å² in CHARMM36**, attributed to Blanco-González *et al.*
  (2024). The paper is the right one and the reference is confirmed, but a search
  did not surface the number. Read the paper and quote what it says, or drop the
  comparison and say only that our value is where a bacterial inner membrane is
  expected to sit.
- **CHARMM-GUI's limits**, 100 MB and three million atoms, come from the Q&A page
  the published paper already cited. Check the page is still current and dated.
- **PACKMOL and the CHARMM36 lipid force field** are cited for what they are, not
  for a number, but neither has been read in this round.

## Decisions

- **Author list and order.** Kept as the published paper had it, Hamilton then
  Hart. Cayson originated the program, the name and the idea; the rewrite shares
  none of his code. Gus's call.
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
