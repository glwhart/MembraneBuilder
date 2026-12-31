
## 2026-12-16 20:17-21:06  gushart@Gus-Mac-Pro  (session d29f4c80)
Files touched: 18
  - src/membranebuilder/__init__.py
  - src/membranebuilder/__pycache__/__init__.cpython-315.pyc
  - src/membranebuilder/__pycache__/analyze.cpython-315.pyc
  - src/membranebuilder/__pycache__/cli.cpython-315.pyc
  - src/membranebuilder/__pycache__/compress.cpython-315.pyc
  - src/membranebuilder/__pycache__/mdp.cpython-315.pyc
  - src/membranebuilder/__pycache__/patch.cpython-315.pyc
  - src/membranebuilder/__pycache__/relax.cpython-315.pyc
  - src/membranebuilder/__pycache__/structure.cpython-315.pyc
  - src/membranebuilder/analyze.py
  - src/membranebuilder/cli.py
  - src/membranebuilder/compress.py
  - src/membranebuilder/mdp.py
  - src/membranebuilder/patch.py
  - src/membranebuilder/relax.py
  - src/membranebuilder/structure.py
  - tests/__pycache__/test_assemble.cpython-315-pytest-9.2.0.pyc
  - tests/test_assemble.py
_Decisions: (not recorded -- ask Claude to log these before ending a session)_

## 2026-12-16 21:12-07:31  gushart@Gus-Mac-Pro  (session d29f4c80)
Files touched: 64
  - LICENSE
  - README.md
  - RESULTS.md
  - figures/README.md
  - figures/__pycache__/make_data.cpython-315.pyc
  - figures/compare.pdf
  - figures/compare.png
  - figures/compare.svg
  - figures/compare.typ
  - figures/hole.pdf
  - figures/hole.svg
  - figures/hole.typ
  - figures/main.pdf
  - figures/main.png
  - figures/main.svg
  - figures/main.typ
  - figures/make_data.py
  - figures/steps.pdf
  - figures/steps.png
  - figures/steps.svg
  - figures/steps.typ
  - figures/tiling.pdf
  - figures/tiling.png
  - figures/tiling.svg
  - figures/tiling.typ
  - paper/TODO.md
  - paper/build.sh
  - paper/make-oup.py
  - paper/oup/main.pdf
  - paper/oup/note.pdf
  - ... and 34 more
_Decisions: (not recorded -- ask Claude to log these before ending a session)_

## 2026-12-21  glh43@GLWH-MBP-859  (session d29f4c80, continued on the MacBook)
Files touched: paper/paper.typ, paper/supplement.typ, paper/TODO.md, paper/build.sh,
paper/markup.sh (new), figures/hole.typ, figures/hole.svg, figures/hole.pdf
_Decisions:_
  - **Second draft of the note**, from Gus's printed markup (scan at paper/scan_21dec_1552.pdf)
    plus his typed note that the paper "starts in the middle of the story." The Introduction now
    says we ran the established builders ourselves before writing another one, and a new closing
    paragraph names the three test systems and why each is there: POPC because its area per lipid
    is the best-measured of any lipid, POPE:POPG 3:1 because the density is hardest to guess there
    and a published value exists, KcsA because its orientation in a bilayer is tabulated. Eight
    AI tells he marked were rewritten. Body 1,656 words; Oxford template 4 pages.
  - **No revision history in the note** (reversing the 19 Dec decision). Both allusions to v.1 of
    the builder are gone. The grid data point stays, described by what the method does.
  - **The supplement's hole figure was right and unreadable.** 191/119/159/40 all match the drawn
    data, but both panels drew every kept lipid the same, so the 40 could not be seen. They are now
    drawn in the accent colour and the caption says so.
  - **Do not chase the Figure 7 force discrepancy in the IcmX paper** (1304.7 pN printed against
    ~3500 pN in the text, 7000 ps axis against 3400 ps in Methods). Those sans-membrane numbers
    are being replaced by membrane runs of our own. No note to Cayson.
  - **A ten-run membrane force campaign is queued** (omc_pull_rep.sh, new): five replicates at
    10 pm/ps, five at 1 pm/ps behind them, chained on afterok. Independence comes from fresh
    velocities, since one equilibrated structure is all we have.
  - **grompp trap recorded:** a pull group larger than half the box is refused unless
    pull-group1-pbcatom names a central atom and pull-pbc-ref-prev-step-com = yes.
  - **Page counts now come from Ghostscript's page-tree walk.** A /Count regex over raw bytes
    reports the largest node and called a 9-page merged PDF 12.
