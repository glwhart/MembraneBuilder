# Validation against the database

The tests in `tests/` are built from files we wrote. This directory is the other half: the
builder run against structures nobody here chose, from the Orientations of Proteins in
Membranes database, which supplies each entry already oriented along the membrane normal with
its bilayer midplane at zero.

`opm_sample.tsv` is the sample of 1,000 the paper reports, one PDB id and name per line, drawn
at random from the 8,915 primary structures the database listed on 30 December 2026. It is
kept so the sweep can be repeated rather than redrawn.

    python3 validation/fetch.py struct/
    python3 validation/build.py struct/ data/patches/pope_popg_3to1_180.pdb \
        --patch-pair 2.53 -o sweep/

`fetch.py --sample N` draws a fresh sample instead. `build.py` writes one line per structure
and `results.tsv` at the end.

## What is measured

Each build is held to three things, and each of them is something a build can get wrong
without failing. Nothing downstream would catch any of them: GROMACS minimizes whatever it is
given.

| measurement | what would be wrong |
|---|---|
| closest pair of lipid heavy atoms | tiling brought two lipids together at a join |
| closest lipid atom to the protein | the carve missed a lipid inside the cutoff |
| atoms in the file against the number reported | a column overflowed and atoms were lost |

The first has a value to compare against: tiling cannot bring two lipids closer than the patch
already had them, so the membrane's closest pair should be the patch's own, which is what
`--patch-pair` names.

## What the sweep of 1,000 found

987 finished with all three right. The closest pair is the patch's own 2.53 Å in every one of
them, and no carve left a lipid inside the 2.4 Å cutoff. The proteins run from 41 to 144,312
atoms and the holes cut for them from 1 to 2,257 lipids; the median build takes under three
seconds.

The other 13 stopped and said the protein is not in the membrane and not on it. All 13 are
entries whose reference membrane is curved rather than flat: their dummy beads take hundreds
of distinct heights instead of the two a flat bilayer has, and the surface sits as much as
600 Å from zero, so `--membrane-at 0` asks for the bilayer in the wrong place. Given the mean
height of their own surface instead, all 13 build and pass the same three checks.

Reading the files was the harder half. Of the 1,000, 163 carry a side chain modeled in two
positions and 3 hold an ensemble of up to 32 models, both of which a reader that takes every
atom record turns into atoms that are not there. Seven use insertion codes, 46 leave the
element columns blank, and 244 declare a cell that is not rectangular. Every one of those is
a test in `tests/test_dialects.py` with its count from this sweep in the docstring.
