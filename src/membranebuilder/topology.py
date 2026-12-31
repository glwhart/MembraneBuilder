"""The molecule list a tiled membrane needs, read off the structure itself.

A GROMACS topology does not say which molecule each residue is.  Its
`[ molecules ]` section is a list of names and counts, and grompp walks the
coordinate file alongside it: the first count tells it how many molecules at the
front of the file carry the first topology, and so on.  Nothing in either file
ties a residue to its parameters, so the two orders have to agree, and when they
do not, every molecule past the first disagreement is simulated as something
else.

So the list is derived here rather than asserted.  `molecule_runs` reads the
finished structure and reports what is actually in it, in the order it is in,
which is the only description grompp will agree with.
"""

from __future__ import annotations

import numpy as np

from .structure import Structure


def molecule_runs(structure: Structure) -> list[tuple[str, int]]:
    """Residue names in file order, consecutive repeats gathered into counts.

    A tiled membrane gives one run per species per copy of the patch, because a
    copy holds the patch's species blocks and the next copy starts them again.
    That is not a defect to be tidied away: it is what the structure says, and a
    topology that claimed one long run of each species would describe a
    different file.
    """
    if len(structure) == 0:
        return []
    names = structure.resname[structure.residue_start]
    runs: list[tuple[str, int]] = []
    for name in names:
        if runs and runs[-1][0] == name:
            runs[-1] = (name, runs[-1][1] + 1)
        else:
            runs.append((str(name), 1))
    return runs


def write_molecule_list(path, runs: list[tuple[str, int]]) -> None:
    """One `name count` line per run, for the script that builds topol.top."""
    text = "\n".join(f"{name} {count:d}" for name, count in runs)
    with open(path, "w") as handle:
        handle.write(text + "\n")


def read_molecule_list(path) -> list[tuple[str, int]]:
    runs = []
    with open(path) as handle:
        for line in handle:
            if not line.strip():
                continue
            name, count = line.split()
            runs.append((name, int(count)))
    return runs


def species(runs: list[tuple[str, int]]) -> list[str]:
    """The distinct molecule names, in the order they first appear."""
    seen = []
    for name, _ in runs:
        if name not in seen:
            seen.append(name)
    return seen


def total_residues(runs: list[tuple[str, int]]) -> int:
    return int(np.sum([count for _, count in runs])) if runs else 0
