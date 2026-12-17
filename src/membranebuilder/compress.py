"""Bringing a sparse patch down to the density of a real membrane.

A lipid template is one rigid conformer, so a patch built from templates with
no overlapping atoms starts at about 90 to 100 square angstroms per lipid,
where a fluid POPC membrane sits near 64.  The gap has to be closed before the
patch is a membrane, and how it is closed matters.

Solvating the sparse patch and letting the barostat pull it in does not work:
at 95 square angstroms the bilayer has gaps a water molecule fits through, and
water that reaches the hydrophobic core takes a very long time to leave.
Running the dry patch under a barostat does not work either, because a bilayer
with vacuum above it feels the surface tension of that vacuum and collapses
past the density it should have.

What does work is to close the gap in stages, with the area under our control
the whole way.  Each stage moves whole lipids closer together, as rigid bodies,
and then lets a short run with the real force field relax them at the new area.
The lipids tilt and their tails interdigitate, which is how a real membrane
reaches its density, and nothing is ever stretched or squashed.  Only when the
patch is near the density of a membrane is it solvated, and only then does the
barostat get to set the final area.
"""

from __future__ import annotations

import numpy as np

from .structure import Structure, make_whole


def shrink(structure: Structure, factor: float) -> Structure:
    """Move every molecule's center closer in the plane by `factor`.

    The molecules themselves are untouched: each is translated, never scaled,
    so no bond length or angle changes.  The box shrinks with the centers, so
    the structure stays periodic.
    """
    if not 0.0 < factor <= 1.0:
        raise ValueError("the factor must be between 0 and 1")
    if structure.box is None:
        raise ValueError("the structure has no box")

    structure = make_whole(structure)
    coord = structure.coord.copy()
    starts = structure.residue_start
    ends = np.append(starts[1:], len(structure))
    for begin, end in zip(starts, ends):
        center = coord[begin:end, :2].mean(axis=0)
        coord[begin:end, :2] += center * (factor - 1.0)

    box = structure.box.copy()
    box[:2] *= factor
    return Structure(
        coord=coord,
        name=structure.name,
        resname=structure.resname,
        chain=structure.chain,
        resid=structure.resid,
        icode=structure.icode,
        element=structure.element,
        record=structure.record,
        box=box,
    )


def stages(area_now: float, area_target: float, step: float = 0.05) -> list[float]:
    """The sequence of shrink factors from one area per lipid to another.

    Each stage takes at most `step` off the area, so the lipids are never asked
    to absorb more than a few percent before they are allowed to relax.
    """
    if area_target >= area_now:
        return []
    factors = []
    area = area_now
    while area > area_target * (1.0 + 1e-9):
        ratio = max(area_target / area, 1.0 - step)
        factors.append(float(np.sqrt(ratio)))
        area *= ratio
    return factors


def strip_core_water(
    structure: Structure,
    lipid_resnames,
    *,
    margin: float = 4.0,
    water_resnames=("SOL", "HOH", "TIP3", "WAT"),
) -> tuple[Structure, int]:
    """Remove water molecules that ended up inside the bilayer.

    `gmx solvate` places water wherever there is room, and a bilayer that has
    just been compressed still has gaps a water fits through.  Water in the
    hydrophobic core leaves on a timescale far longer than any equilibration
    run, so it is taken out before the run rather than waited for.

    The core is the slab between the two phosphate planes, drawn in by `margin`
    on each side so that water properly in the headgroup region is kept.  Whole
    molecules go, never single atoms.
    """
    structure = make_whole(structure)
    lipid_resnames = set(lipid_resnames)
    water_resnames = set(water_resnames)

    phosphorus = (structure.element == "P") & np.isin(structure.resname, list(lipid_resnames))
    if phosphorus.sum() < 2:
        raise ValueError("cannot find the bilayer: the lipids have no phosphorus")
    z = structure.coord[phosphorus][:, 2]
    middle = z.mean()
    lower = z[z < middle].mean() + margin
    upper = z[z >= middle].mean() - margin
    if lower >= upper:
        raise ValueError("the margin is wider than the bilayer core")

    is_water = np.isin(structure.resname, list(water_resnames))
    residue = structure.residue_index
    oxygen = is_water & (structure.element == "O")
    inside = oxygen & (structure.coord[:, 2] > lower) & (structure.coord[:, 2] < upper)
    doomed = np.unique(residue[inside])
    keep = ~np.isin(residue, doomed)

    stripped = structure[keep]
    stripped.box = None if structure.box is None else structure.box.copy()
    return stripped, len(doomed)
