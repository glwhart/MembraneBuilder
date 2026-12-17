"""Lipid templates: one molecule, oriented so it can be stacked into a leaflet.

A template is read once, turned upright by a proper rotation, and centered in
the plane.  After that the builder only translates it, spins it about z, and
turns it over, so a lipid in the finished membrane is always a rigid copy of
the molecule in the file.  Nothing is scaled: the published builder shrank each
lipid to 70% of its width to make more of them fit, which shortens every bond
with an in-plane component and makes the start of the simulation an energy the
minimizer has to pay off.  Here the lipids keep their geometry and the box is
given the area they need; the lateral pressure of the equilibration run is what
compresses the patch to its real area per lipid.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import geometry
from .structure import Structure, read_pdb

# Atoms that mark the polar end of a lipid.
_POLAR = {"N", "P", "O"}


@dataclass
class LipidTemplate:
    """One lipid, upright, centered in x and y.

    Attributes
    ----------
    name : the residue name used in the output, e.g. "POPC".
    atoms : the Structure, with the long axis along +z and the headgroup at
        positive z.
    radius : the largest in-plane distance of a heavy atom from the z axis.
    head_z, tail_z : the highest and lowest z of a heavy atom.
    """

    name: str
    atoms: Structure
    radius: float
    head_z: float
    tail_z: float

    @property
    def height(self) -> float:
        return self.head_z - self.tail_z

    @property
    def n_atoms(self) -> int:
        return len(self.atoms)


def _head_direction(atoms: Structure) -> np.ndarray:
    """A vector pointing from the tail of the lipid towards its headgroup.

    The phosphorus of a phospholipid settles it on its own.  Without one (a
    sterol, a ceramide) the polar atoms as a group stand in for the head.
    """
    heavy = atoms.heavy
    coord = atoms.coord[heavy]
    element = atoms.element[heavy]
    center = coord.mean(axis=0)

    phosphorus = coord[element == "P"]
    if len(phosphorus):
        reference = phosphorus.mean(axis=0)
    else:
        polar = coord[np.isin(element, list(_POLAR))]
        if not len(polar):
            raise ValueError("lipid has no polar atom, so its headgroup cannot be found")
        reference = polar.mean(axis=0)
    direction = reference - center
    if np.linalg.norm(direction) < 1e-6:
        raise ValueError("headgroup and center coincide, so the lipid cannot be oriented")
    return direction


def load_lipid(path, name: str | None = None) -> LipidTemplate:
    """Read a lipid from a PDB file and stand it up along +z.

    The long axis is found as the direction of largest spread and rotated onto
    z by the shortest rotation, then the molecule is turned over if its
    headgroup ended up pointing down.  Both steps are proper rotations, so the
    handedness of the file is kept.
    """
    atoms = read_pdb(path)
    heavy = atoms.heavy
    if not heavy.any():
        raise ValueError(f"{path} has no heavy atoms")

    axis = geometry.principal_axis(atoms.coord[heavy])
    rot = geometry.rotation_from_vectors(axis, np.array([0.0, 0.0, 1.0]))
    coord = geometry.apply(rot, atoms.coord - atoms.coord[heavy].mean(axis=0))
    upright = Structure(
        coord=coord,
        name=atoms.name,
        resname=atoms.resname,
        chain=atoms.chain,
        resid=atoms.resid,
        icode=atoms.icode,
        element=atoms.element,
        record=atoms.record,
    )

    if _head_direction(upright)[2] < 0.0:
        upright = Structure(
            coord=geometry.apply(geometry.upside_down(), upright.coord),
            name=upright.name,
            resname=upright.resname,
            chain=upright.chain,
            resid=upright.resid,
            icode=upright.icode,
            element=upright.element,
            record=upright.record,
        )

    # Center in the plane on the heavy atoms; leave z as it is, the builder sets it.
    coord = upright.coord.copy()
    coord[:, :2] -= coord[heavy][:, :2].mean(axis=0)

    resname = name or str(atoms.resname[0])
    template = Structure(
        coord=coord,
        name=upright.name,
        resname=np.asarray([resname] * len(upright), dtype=object),
        chain=np.asarray(["L"] * len(upright), dtype=object),
        resid=np.ones(len(upright), dtype=np.int64),
        icode=np.asarray([""] * len(upright), dtype=object),
        element=upright.element,
        record=np.asarray(["ATOM"] * len(upright), dtype=object),
    )

    heavy_coord = template.coord[heavy]
    radius = float(np.sqrt((heavy_coord[:, :2] ** 2).sum(axis=1)).max())
    return LipidTemplate(
        name=resname,
        atoms=template,
        radius=radius,
        head_z=float(heavy_coord[:, 2].max()),
        tail_z=float(heavy_coord[:, 2].min()),
    )


def place(
    template: LipidTemplate,
    *,
    x: float,
    y: float,
    azimuth: float,
    leaflet: str,
    midplane_gap: float,
) -> np.ndarray:
    """Coordinates of one copy of the lipid, placed in a leaflet.

    The lipid is spun about its own axis by `azimuth`, turned over if it
    belongs to the lower leaflet, and moved so that the tip of its tail sits
    `midplane_gap / 2` from the midplane at z = 0.  Lining the leaflets up at
    their tails, rather than at the centers of the molecules, is what lets
    lipids of different lengths share a membrane: a short lipid and a long one
    then meet their partners in the other leaflet the same way, and the surface
    of the bilayer, not its middle, is where the length difference shows.
    """
    if leaflet not in ("upper", "lower"):
        raise ValueError(f"leaflet must be 'upper' or 'lower', not {leaflet!r}")

    coord = geometry.apply(geometry.rotation_about_z(azimuth), template.atoms.coord)
    half = 0.5 * midplane_gap
    if leaflet == "upper":
        coord = coord + np.array([x, y, half - template.tail_z])
    else:
        coord = geometry.apply(geometry.upside_down(), coord)
        # Turning the lipid over sends its tail tip to z = -tail_z.
        coord = coord + np.array([x, y, -half + template.tail_z])
    return coord
