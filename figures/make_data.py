"""Regenerate the numbers the figures are drawn from.

The figures are Typst sources with their data written into them, so they can be
edited by hand without running anything.  This script is how that data was
produced in the first place, and how to produce it again from a different patch.

It needs two things: a patch as it comes back from the equilibration run, given
on the command line, and the package itself, to rebuild the same patch as it was
placed.  It prints the data blocks; paste them into tiling.typ, steps.typ and
hole.typ, or read them here to check that the numbers in those files are the
real ones.

    python figures/make_data.py path/to/npt.gro
"""

from __future__ import annotations

import sys

import numpy as np
from scipy.spatial import cKDTree

from membranebuilder import structure as sm
from membranebuilder.lipid import load_lipid
from membranebuilder.patch import build_patch
from membranebuilder.assemble import (
    carve, center_protein, closest_approach, drop_solvent, midplane_of, tile,
)
from membranebuilder.structure import make_whole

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


def block(name, points, per=6):
    rows = [f"({p[0]:.2f}, {p[1]:.2f})" for p in points]
    lines = [", ".join(rows[k:k + per]) + "," for k in range(0, len(rows), per)]
    return f"#let {name} = (\n  " + "\n  ".join(lines) + "\n)"


def heads_of_upper_leaflet(membrane, midplane, atom="P"):
    """Head-group positions of the upper leaflet, in the plane.

    The leaflets are split at a midplane given from outside, so that a carved
    membrane and the membrane it was carved from are divided in the same place
    and their lipids can be counted against each other.
    """
    heads = membrane[membrane.name == atom]
    return heads.coord[heads.coord[:, 2] > midplane][:, :2]


def bounding_rectangle(protein, mid, lipid_height, tolerance=10.0):
    """The published program's hole: a rectangle around the protein.

    It took the extreme x and y of the protein's atoms in a slab about a given
    z, did that at the midplane and half a lipid height either side, and threw
    away any lipid with an atom in any of the three rectangles.  Reproduced
    here so the two rules can be compared on the same membrane.
    """
    atoms = protein.coord[protein.heavy]
    corners = []
    for z in (mid, mid + lipid_height / 2, mid - lipid_height / 2):
        near = atoms[np.abs(atoms[:, 2] - z) < tolerance]
        if len(near):
            corners.append((near[:, 0].min(), near[:, 0].max(),
                            near[:, 1].min(), near[:, 1].max()))
    return (min(c[0] for c in corners), min(c[2] for c in corners),
            max(c[1] for c in corners), max(c[3] for c in corners))


def hole(relaxed, protein_path="tests/data/1bl8.pdb", window=112.0, cutoff=2.4):
    """The two holes, cut in the same membrane with the same protein."""
    membrane = tile(make_whole(drop_solvent(relaxed)), 2, 2)
    protein = center_protein(sm.read(protein_path), membrane.box, midplane_of(membrane))
    residue = membrane.residue_index
    lipid_height = float(np.median(
        [np.ptp(membrane.coord[residue == r][:, 2]) for r in np.unique(residue)[:50]]
    ))

    by_contact, n_contact = carve(membrane, protein, cutoff=cutoff)
    x0, y0, x1, y1 = bounding_rectangle(protein, 0.5 * membrane.box[2], lipid_height)
    coord = membrane.coord
    inside = ((coord[:, 0] > x0) & (coord[:, 0] < x1)
              & (coord[:, 1] > y0) & (coord[:, 1] < y1))
    by_rectangle = membrane[~np.isin(residue, np.unique(residue[inside]))]
    by_rectangle.box = membrane.box.copy()

    # The area the protein really denies to the lipids, measured on a 1 A grid
    # through the bilayer, against the area each rule clears.
    mid = 0.5 * membrane.box[2]
    atoms = protein.coord[protein.heavy]
    slab = atoms[np.abs(atoms[:, 2] - mid) < lipid_height / 2]
    axis = np.arange(0.5, membrane.box[0], 1.0)
    grid = np.stack(np.meshgrid(axis, axis, indexing="ij"), axis=-1).reshape(-1, 2)
    footprint = float((cKDTree(slab[:, :2]).query(grid)[0] < cutoff).sum())
    area = 2.0 * membrane.box[0] * membrane.box[1] / membrane.n_residues
    n_rectangle = membrane.n_residues - by_rectangle.n_residues

    print(f"// per leaflet the protein denies {footprint:.0f} A^2; the contact rule "
          f"clears {n_contact / 2 * area:.0f} A^2, the rectangle "
          f"{n_rectangle / 2 * area:.0f} A^2 ({n_contact} and {n_rectangle} lipids "
          f"over both leaflets)")
    print(f"// closest lipid heavy atom to the protein: contact "
          f"{closest_approach(by_contact, protein):.2f} A, rectangle "
          f"{closest_approach(by_rectangle, protein):.2f} A")

    low = np.array([0.5 * (x0 + x1) - window / 2, 0.5 * (y0 + y1) - window / 2])

    def cropped(points):
        shifted = points - low
        keep = np.all((shifted > 0) & (shifted < window), axis=1)
        return shifted[keep]

    heads = membrane[membrane.name == "P"]
    midplane = float(heads.coord[:, 2].mean())
    drawn = {name: cropped(heads_of_upper_leaflet(m, midplane))
             for name, m in (("rect", by_rectangle), ("contact", by_contact))}
    whole = cropped(heads_of_upper_leaflet(membrane, midplane))
    print(f"// the window holds {len(whole)} head groups of the upper leaflet before the "
          f"protein goes in; panel (a) draws {len(drawn['rect'])} of them and panel (b) "
          f"{len(drawn['contact'])}")

    print(f"#let window = {window:.1f}")
    print(f"#let bbox = ({x0 - low[0]:.1f}, {y0 - low[1]:.1f}, "
          f"{x1 - low[0]:.1f}, {y1 - low[1]:.1f})")
    # The protein's cross section, thinned to a 1.4 A grid so the dots merge.
    print(block("protein", cropped(np.unique(np.round(slab[:, :2] / 1.4), axis=0) * 1.4), per=8))
    print(block("kept-rect", drawn["rect"]))
    print(block("kept-contact", drawn["contact"]))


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

    hole(relaxed)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
