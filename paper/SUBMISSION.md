# What the submission form asks for

**Submitted 31 December 2026. Manuscript ID BIOINF-2026-4596.**

Everything here is settled. Cayson approved the submission by phone on 31 December 2026, and
this file records what went in, so a revision can be prepared against it.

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

## What went in, 31 December 2026

Through ScholarOne, as an Applications Note in Structural bioinformatics. Manuscript ID
**BIOINF-2026-4596**.

- **Files.** `note.pdf` as Main Document, `supplement.pdf` as Supplementary Material for Review
  and Online Publication. The LaTeX source was not uploaded; the journal wants it zipped and
  only later.
- **Portal keywords.** Molecular dynamics, Structural bioinformatics, Software.
- **Counts declared.** 4 pages, 0 tables, 1 figure.
- **Four reviewers were suggested.** Who they are belongs to the editorial process, not to a
  public repository, so the list is in the private review queue rather than here.
- **The software checklist.** Yes to the repository link, the installation guide and listed
  dependencies, the test data and instructions, and the documented data sources. **No** to
  "someone not familiar with the tool has tested its installation and use prior to submission",
  which is true: the continuous integration installs it on four Pythons, but nobody outside the
  authors has run it. Worth fixing before a revision.
- **Unpublished work.** Answered no. The note cites one preprint, on the Dot/Icm T4SS, which
  never appeared in a journal, but it is public with a DOI, so there is nothing a reviewer
  cannot read.
- **AI disclosure.** Gus's own statement, in the submission form and in the Acknowledgements.
