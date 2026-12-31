# What the submission form asks for

Everything here is settled. Cayson approved the submission by phone on 31 December 2026.

## The journal

*Bioinformatics* (Oxford), Applications Note, section **Structural bioinformatics**.

## Title

MembraneBuilder: large lipid bilayers built by tiling one equilibrated patch

## Authors, in order

| | name | ORCID | affiliation |
|---|---|---|---|
| 1 | Cayson J. Hamilton | 0009-0009-2254-6841 | Department of Physics and Astronomy, Brigham Young University, Provo, UT 84602 |
| 2 | Gus L. W. Hart (corresponding) | 0000-0002-6149-9234 | the same |

Both ORCIDs were checked against orcid.org and return the right names. They come from
Cayson's own author block in `paper/cayson-original/paper.md`.

Corresponding author: Gus L. W. Hart, gus.hart@byu.edu.

## Files to upload

| what | file |
|---|---|
| the note | `paper/oup/note.pdf` (4 pages, Oxford's oup-authoring-template) |
| LaTeX source, if asked for it | `paper/oup/note.tex` with `paper/oup/paper.bib` |
| supplementary information | `paper/supplement.pdf` (7 pages) |
| cover letter | `paper/submission-cover-letter.txt`, paste-ready, not in git |

`paper/paper.pdf` and `paper/review.pdf` are our own reading copies, not for upload.
`paper/markup.pdf` is the double-spaced line-numbered copy, for a referee round if one asks.

## Statements the form will want

- **Funding.** Funded in part by the Chan Zuckerberg Initiative (CZI). No award number; no
  grant supported this work directly.
- **Competing interests.** None.
- **Data and software availability.** github.com/glwhart/MembraneBuilder, MIT license, release
  v1.0.0 tagged. Archived at doi 10.5281/zenodo.25841682, a Zenodo draft with a reserved DOI
  that publishes at acceptance. The reviewer preview link is in
  `paper/.zenodo-preview-link`, which git ignores because the repository is public.
- **Preprint.** An earlier version is on bioRxiv, doi 10.1101/2025.11.20.689436, under the
  title "MembraneBuilder: High-speed membrane construction for large molecular dynamics
  simulations". It describes the method this note replaces. The cover letter says so.
- **Not under consideration elsewhere, both authors approved.** True as of 31 December 2026.

## Still to do, after the submission goes

- Post a bioRxiv v2 so the live preprint describes the method in the note. Cayson posted the
  original, so the revision goes through him.
- Publish the Zenodo record at acceptance, with `~/mb_zenodo.py` on the cluster.
