"""Measurements on a built or equilibrated membrane.

A membrane builder that reports nothing leaves the user to find out from the
simulation whether the start was any good.  These are the numbers worth
knowing before the production run: how much area each lipid has, how thick the
bilayer is, how close the closest pair of atoms is, and whether the lipids are
the real ones or their mirror images.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import geometry
from .patch import min_heavy_distance
from .structure import Structure


@dataclass
class MembraneReport:
    n_lipids: int
    n_upper: int
    n_lower: int
    area_per_lipid: float
    phosphate_separation: float | None
    min_heavy_distance: float

    def __str__(self) -> str:
        thickness = (
            "not measured (no phosphorus)"
            if self.phosphate_separation is None
            else f"{self.phosphate_separation:.1f} A between the phosphate planes"
        )
        return (
            f"{self.n_lipids} lipids ({self.n_upper} upper, {self.n_lower} lower), "
            f"{self.area_per_lipid:.1f} A^2 per lipid, {thickness}, "
            f"closest heavy-atom pair {self.min_heavy_distance:.2f} A"
        )


def leaflet_of_each_lipid(structure: Structure, lipid_resnames: set[str]) -> tuple[np.ndarray, np.ndarray]:
    """Split the lipids into leaflets by which side of the midplane they sit on.

    The midplane is taken as the mean z of the lipid heavy atoms, and a lipid
    belongs to the leaflet its headgroup points into.  The headgroup is the
    phosphorus where there is one and the most polar atom otherwise, which is
    the same rule the template loader uses.
    """
    is_lipid = np.isin(structure.resname, list(lipid_resnames))
    if not is_lipid.any():
        raise ValueError("no lipid residues found")
    residue = structure.residue_index
    heavy = structure.heavy & is_lipid
    midplane = structure.coord[heavy][:, 2].mean()

    lipids = np.unique(residue[is_lipid])
    upper, lower = [], []
    for r in lipids:
        mask = (residue == r) & structure.heavy
        coord = structure.coord[mask]
        element = structure.element[mask]
        polar = coord[np.isin(element, ["P", "N", "O"])]
        reference = polar if len(polar) else coord
        (upper if reference[:, 2].mean() >= midplane else lower).append(r)
    return np.asarray(upper), np.asarray(lower)


def describe(structure: Structure, lipid_resnames) -> MembraneReport:
    """Measure a membrane."""
    lipid_resnames = set(lipid_resnames)
    upper, lower = leaflet_of_each_lipid(structure, lipid_resnames)
    if structure.box is None:
        extent = structure.coord.max(axis=0) - structure.coord.min(axis=0)
        area = float(extent[0] * extent[1])
    else:
        area = float(structure.box[0] * structure.box[1])

    # The area per lipid is the box area divided by the lipids in one leaflet.
    # When the leaflets hold different numbers, as an asymmetric membrane does,
    # the mean of the two is reported, which is what the box actually gives.
    per_leaflet = max(1.0, 0.5 * (len(upper) + len(lower)))
    phosphorus = (structure.element == "P") & np.isin(structure.resname, list(lipid_resnames))
    separation = None
    if phosphorus.sum() >= 2:
        z = structure.coord[phosphorus][:, 2]
        middle = z.mean()
        top, bottom = z[z >= middle], z[z < middle]
        if len(top) and len(bottom):
            separation = float(top.mean() - bottom.mean())

    return MembraneReport(
        n_lipids=len(upper) + len(lower),
        n_upper=len(upper),
        n_lower=len(lower),
        area_per_lipid=area / per_leaflet,
        phosphate_separation=separation,
        min_heavy_distance=min_heavy_distance(structure, clash_ceiling=4.0),
    )


def handedness(structure: Structure, resname: str, center: str, substituents: tuple[str, str, str]) -> np.ndarray:
    """The sign of the chiral center of every copy of one lipid type.

    For a phospholipid in the CHARMM naming scheme the glycerol center is C2
    with O21, C1 and C3 around it.  Every lipid in a real membrane has the same
    sign; two signs mean one leaflet was made by reflecting the other, which is
    the defect this package was written to avoid.
    """
    wanted = structure.resname == resname
    if not wanted.any():
        raise ValueError(f"no residues named {resname}")
    residue = structure.residue_index
    names = structure.name

    signs = []
    for r in np.unique(residue[wanted]):
        mask = residue == r
        coord = structure.coord[mask]
        name = names[mask]
        try:
            a = coord[np.flatnonzero(name == center)[0]]
            b, c, d = (coord[np.flatnonzero(name == s)[0]] for s in substituents)
        except IndexError:
            continue
        signs.append(np.sign(geometry.signed_volume(a, b, c, d)[0]))
    return np.asarray(signs)
