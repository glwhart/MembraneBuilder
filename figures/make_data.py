"""Regenerate the numbers the figures are drawn from.

The figures are Typst sources with their data written into them, so they can be
edited by hand without running anything.  This script is how that data was
produced in the first place, and how to produce it again from a different patch.

It needs two things: a patch as it comes back from the equilibration run, given
on the command line, and the package itself, to rebuild the same patch as it was
placed.  It prints the data blocks; paste them into tiling.typ and steps.typ, or
read them here to check that the numbers in those files are the real ones.

    python figures/make_data.py path/to/npt.gro
"""

from __future__ import annotations

import sys

import numpy as np

from membranebuilder import structure as sm
from membranebuilder.lipid import load_lipid
from membranebuilder.patch import build_patch

CUTOFF = 13.0


def upper_leaflet(structure, resname="POPC", atom="P"):
    """Head-group positions of one leaflet, wrapped into the box."""
    lipids = structure[structure.resname == resname]
    heads = lipids[lipids.name == atom]
    z = heads.coord[:, 2]
    edge = float(structure.box[0])
    return heads.coord[z > z.mean()][:, :2] % edge, lipids.n_residues, edge


def neighbors_over_the_right_edge(points, edge, cutoff=CUTOFF):
    """A lipid near the right edge, and the molecules it reaches past it.

    Those molecules are at the patch's own left edge: periodicity is what puts
    them within reach.  Lipids whose shell also wraps in y are skipped, so the
    picture is about one boundary and not two.
    """
    chosen = None
    for i in np.argsort(-points[:, 0])[:20]:
        delta = points - points[i]
        shift = -edge * np.round(delta / edge)
        close = delta + shift
        near = np.flatnonzero(
            (np.hypot(close[:, 0], close[:, 1]) < cutoff) & (np.arange(len(points)) != i)
        )
        if np.abs(shift[near, 1]).max(initial=0.0) > 1e-6:
            continue
        over = int((shift[near, 0] > 1e-6).sum())
        if over >= 2 and (chosen is None or over > chosen[1]):
            chosen = (int(i), over, near, shift)
    if chosen is None:
        raise SystemExit("no lipid near the right edge has a shell that wraps only in x")
    i, _, near, shift = chosen
    inside = [points[j] for j in near if shift[j, 0] <= 1e-6]
    source = [points[j] for j in near if shift[j, 0] > 1e-6]
    image = [p + np.array([edge, 0.0]) for p in source]
    return points[i], inside, source, image


def block(name, points):
    rows = [f"({p[0]:.2f}, {p[1]:.2f})" for p in points]
    lines = [", ".join(rows[k:k + 6]) + "," for k in range(0, len(rows), 6)]
    return f"#let {name} = (\n  " + "\n  ".join(lines) + "\n)"


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    relaxed = sm.read(argv[1])
    points, n_lipids, edge = upper_leaflet(relaxed)
    area = 2.0 * edge * edge / n_lipids

    marked, inside, source, image = neighbors_over_the_right_edge(points, edge)

    print(f"// relaxed: {n_lipids} lipids, box {edge:.2f} A, {area:.1f} A^2 per lipid")
    print(block("upper", points))
    print(f"#let marked = ({marked[0]:.2f}, {marked[1]:.2f})")
    print(block("inside", inside))
    print(block("source", source))
    print(block("image", image))

    # The same patch as it was placed, before any of the relaxation.
    built, report = build_patch(
        [load_lipid("tests/data/POPC.pdb")], [1.0],
        box_x=90.0, box_y=90.0, area_per_lipid=90.0, seed=1,
    )
    heads = built[built.name == "P"]
    placed = heads.coord[heads.coord[:, 2] > heads.coord[:, 2].mean()][:, :2] % built.box[0]
    print(f"// placed: {built.n_residues} lipids, box {built.box[0]:.2f} A, "
          f"{report.area_per_lipid:.1f} A^2 per lipid")
    print(block("placed", placed))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
