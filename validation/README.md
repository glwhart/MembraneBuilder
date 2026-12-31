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

## Flat entries and curved ones

This program builds a flat bilayer. The database also holds entries modeled in a curved
membrane, and an entry says which it is in its dummy beads: two distinct heights for a flat
membrane, hundreds for a curved one, whose surface can sit 600 Å from the zero a flat entry
uses. A curved entry is outside what the program is for, and `--membrane-at 0` asks for its
bilayer in the wrong place.

The test is a property of the entry and has nothing to do with whether a build succeeded, so
it can be applied before building. Of the 1,000, 983 are flat and 17 are curved.

## What the sweep of 1,000 found

Every one of the 983 flat entries finished with all three right. The closest pair is the
patch's own 2.53 Å in every one, and no carve left a lipid inside the 2.4 Å cutoff. The
proteins run from 41 to 144,312 atoms and the holes cut for them from 1 to 2,257 lipids; the
median build takes under three seconds.

Of the 17 curved entries, 4 built as well and 13 stopped, saying the protein is not in the
membrane and not on it. Given the mean height of their own surface in place of zero, all 13
build and pass the same three checks.

| | built clean | stopped |
|---|---|---|
| flat reference membrane (983) | 983 | 0 |
| curved reference membrane (17) | 4 | 13 |

## The same 1,000 from a second patch

The sweep was repeated with the seven to three POPC and cholesterol patch, the one shipped
patch where a third of the molecules carry no phosphorus, so the leaflet planes are found from
the outer heavy atoms rather than the phosphates, and whose own closest pair is 2.62 Å rather
than 2.53 Å.

The outcome is the same entry for entry: the same 983 flat ones finished, the same 13 stopped.
The closest pair is 2.62 Å in 985 of the 987 that finished and 2.63 Å in the other two, never
below the patch's own, and the closest approach runs 2.40 to 3.82 Å. What is measured here is
a property of the method rather than of the patch it was first run with.

Both runs are kept: `sweep_pope_popg.tsv` and `sweep_popc_chol.tsv`, one line per structure.

Reading the files was the harder half. Of the 1,000, 163 carry a side chain modeled in two
positions and 3 hold an ensemble of up to 32 models, both of which a reader that takes every
atom record turns into atoms that are not there. Seven use insertion codes, 46 leave the
element columns blank, and 244 declare a cell that is not rectangular. Every one of those is
a test in `tests/test_dialects.py` with its count from this sweep in the docstring.
