"""Making a finished system: tile the patch, cut a hole for the protein, add it.

Tiling is what makes this fast.  The patch is periodic, so copies of it laid
side by side meet across their shared face exactly as the patch meets its own
image, and no seam appears.  The cost of a large membrane is then the cost of
copying coordinates, not of placing lipids, and the lipids in it are the
relaxed ones from the equilibration run rather than freshly stacked templates.

The hole for a protein is cut on the atoms of the protein, not on a rectangle
around it.  A rectangle leaves a fifth of its area empty for a protein with a
round cross section, and more for a complex that is not convex; that empty
space has to close during equilibration, and for a large complex it may not
close at all.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

from .structure import Structure, concatenate, make_whole, read


@dataclass
class SystemReport:
    box: np.ndarray
    tiles: tuple[int, int]
    n_lipids_before: int
    n_lipids_removed: int
    n_lipids: int
    n_atoms: int
    closest_lipid_to_protein: float
    min_lipid_distance: float
    n_protein_in_bilayer: int = -1

    def __str__(self) -> str:
        line = (
            f"system {self.box[0]:.1f} x {self.box[1]:.1f} x {self.box[2]:.1f} A from "
            f"{self.tiles[0]} x {self.tiles[1]} copies of the patch, "
            f"{self.n_lipids} lipids ({self.n_lipids_removed} removed for the protein), "
            f"{self.n_atoms} atoms, closest lipid atom to the protein "
            f"{self.closest_lipid_to_protein:.2f} A, closest pair of lipid heavy atoms "
            f"{self.min_lipid_distance:.2f} A"
        )
        if self.n_protein_in_bilayer == 0:
            line += ("\n  the protein has no atoms between the phosphate planes, so it "
                     "rests against the bilayer rather than crossing it")
        return line


def tile(patch: Structure, nx: int, ny: int) -> Structure:
    """Lay `nx` by `ny` copies of a periodic patch side by side.

    Residue numbering is rebuilt from scratch, so each copy of a lipid is its
    own residue.  The atoms of one copy stay together and in their original
    order, which is what a GROMACS topology of `n` identical molecules needs.
    """
    if patch.box is None:
        raise ValueError("the patch has no box, so it cannot be tiled")
    if nx < 1 or ny < 1:
        raise ValueError("the number of copies must be at least one")
    # A patch that came back from a simulation has molecules cut by the box.
    # Copying it in that state would scatter half-lipids through the membrane.
    patch = make_whole(patch)
    if nx == 1 and ny == 1:
        return patch

    box = patch.box
    n_res_patch = patch.n_residues
    parts = []
    copy = 0
    for i in range(nx):
        for j in range(ny):
            shift = np.array([i * box[0], j * box[1], 0.0])
            parts.append(
                Structure(
                    coord=patch.coord + shift,
                    name=patch.name,
                    resname=patch.resname,
                    chain=patch.chain,
                    resid=patch.residue_index + 1 + copy * n_res_patch,
                    icode=patch.icode,
                    element=patch.element,
                    record=patch.record,
                )
            )
            copy += 1
    return concatenate(parts, box=np.array([box[0] * nx, box[1] * ny, box[2]]))


def tiles_for_size(patch: Structure, target_x: float, target_y: float) -> tuple[int, int]:
    """How many copies cover a requested size, rounding up.

    A membrane is always a whole number of patches, so the box it ends up with
    is reported rather than silently trimmed; cutting a patch would break the
    periodicity that makes the seams disappear.
    """
    if patch.box is None:
        raise ValueError("the patch has no box")
    if not (target_x > 0.0 and target_y > 0.0):
        raise ValueError(
            f"the requested membrane is {target_x:g} by {target_y:g} A. "
            "Both have to be positive."
        )
    return (
        max(1, int(np.ceil(target_x / patch.box[0] - 1e-9))),
        max(1, int(np.ceil(target_y / patch.box[1] - 1e-9))),
    )


def phosphate_planes(membrane: Structure) -> tuple[float, float]:
    """The z of the two phosphate planes, lower first.

    The phosphorus atoms mark the leaflets.  A patch built from lipids that
    have none falls back to the heavy atoms, which puts the planes at the
    outside of the bilayer rather than at its headgroups.
    """
    z = membrane.coord[membrane.element == "P"][:, 2]
    if len(z) < 2:
        z = membrane.coord[membrane.heavy][:, 2]
        return float(z.min()), float(z.max())
    middle = z.mean()
    lower, upper = z[z < middle], z[z >= middle]
    if len(lower) == 0 or len(upper) == 0:
        return float(middle), float(middle)
    return float(lower.mean()), float(upper.mean())


def midplane_of(membrane: Structure) -> float:
    """The z halfway between the two phosphate planes."""
    lower, upper = phosphate_planes(membrane)
    return 0.5 * (lower + upper)


def center_protein(
    protein: Structure,
    box: np.ndarray,
    midplane: float,
    *,
    z_shift: float = 0.0,
    membrane_at: float | None = None,
) -> Structure:
    """Put the protein in the middle of the box in x and y, and on the bilayer.

    In z, `membrane_at` names the height in the protein's own file that belongs
    at the midplane of the bilayer, which is what a structure from the OPM
    database gives as zero.  Without it the protein's heavy-atom center goes to
    the midplane and `z_shift` moves it from there.  The midplane is measured
    from the lipids, not taken to be the middle of the box: the box is made
    taller to hold the protein, and that would move the target away from the
    membrane.  No rotation is applied: a membrane protein comes from a
    structure that is already oriented along the membrane normal, and guessing
    a new orientation here would be worse than letting the user give one.
    """
    heavy = protein.heavy
    center = protein.coord[heavy].mean(axis=0)
    here = center[2] if membrane_at is None else membrane_at
    target = np.array([0.5 * box[0], 0.5 * box[1], midplane + z_shift])
    return protein.translated(target - np.array([center[0], center[1], here]))


def inside_bilayer(membrane: Structure, protein: Structure) -> int:
    """How many of the protein's heavy atoms lie between the phosphate planes."""
    lower, upper = phosphate_planes(membrane)
    z = protein.coord[protein.heavy][:, 2]
    return int(((z > lower) & (z < upper)).sum())


#: Beyond this, in angstroms, a protein is not touching the membrane at all.
TOUCHING = 10.0


def check_placement(removed: int, approach: float, inside: int) -> None:
    """Stop a build whose protein and membrane are not where they should be.

    Three cases, and only one of them is allowed through.  A protein with
    atoms between the phosphate planes that displaced no lipid means the carve
    did not run, which is a fault here rather than in what the user asked for.
    A protein that touches nothing has been put somewhere else entirely, and
    the system would be a bilayer and a protein floating apart in the same
    box.  A protein that reaches the headgroups without crossing them is a
    peripheral or monotopic protein, which is a real thing to build, so that
    one goes through and the report says what it is.
    """
    if inside > 0 and removed == 0:
        raise ValueError(
            f"{inside} protein atoms are between the phosphate planes but no lipid "
            "was removed for them. The membrane and the protein overlap."
        )
    if inside == 0 and approach > TOUCHING:
        raise ValueError(
            f"the protein comes no closer to the membrane than {approach:.1f} A, so it "
            "is not in it and not on it. Give --membrane-at the height in the protein's "
            "own file that belongs at the bilayer midplane, which is 0 for a structure "
            "from the OPM database, or move it with --protein-z."
        )


def carve(membrane: Structure, protein: Structure, *, cutoff: float = 2.4) -> tuple[Structure, int]:
    """Remove every lipid with a heavy atom within `cutoff` of the protein.

    Whole lipids go, never part of one.  The search is periodic in x and y, so
    a lipid that reaches the protein across the boundary is removed too, and
    free in z, where the membrane and the protein are being placed and nothing
    is meant to meet across the boundary yet.
    """
    if membrane.box is None:
        raise ValueError("the membrane has no box")
    box = membrane.box
    lip_heavy = membrane.heavy
    prot_heavy = protein.heavy

    wrapped_membrane = membrane.coord[lip_heavy].copy()
    wrapped_membrane[:, :2] = np.mod(wrapped_membrane[:, :2], box[:2])
    wrapped_protein = protein.coord[prot_heavy].copy()
    wrapped_protein[:, :2] = np.mod(wrapped_protein[:, :2], box[:2])

    tree = cKDTree(wrapped_protein, boxsize=_PERIODIC_IN_PLANE(box))
    hits = tree.query_ball_point(wrapped_membrane, cutoff)
    touching = np.array([len(h) > 0 for h in hits])

    residue = membrane.residue_index
    bad_residues = np.unique(residue[lip_heavy][touching])
    keep = ~np.isin(residue, bad_residues)
    carved = membrane[keep]
    carved.box = box.copy()
    return carved, len(bad_residues)


def _PERIODIC_IN_PLANE(box: np.ndarray) -> np.ndarray:
    """Box for a neighbor search that wraps in x and y and not in z.

    A zero entry tells cKDTree that the dimension is not periodic.  Giving it
    the box height instead would be wrong while a system is being built: the
    protein is put at a height the user names, and one named outside the
    protein leaves it hundreds of angstroms from the bilayer, where a search
    that wraps in z reports it as touching and carves a hole for it.
    """
    return np.array([box[0], box[1], 0.0])


def closest_approach(membrane: Structure, protein: Structure) -> float:
    """The closest heavy-atom distance between the membrane and the protein."""
    if len(membrane) == 0:
        return float("inf")
    box = membrane.box
    a = membrane.coord[membrane.heavy].copy()
    b = protein.coord[protein.heavy].copy()
    if box is None:
        tree = cKDTree(b)
        return float(tree.query(a)[0].min())
    a[:, :2] = np.mod(a[:, :2], box[:2])
    b[:, :2] = np.mod(b[:, :2], box[:2])
    tree = cKDTree(b, boxsize=_PERIODIC_IN_PLANE(box))
    return float(tree.query(a)[0].min())


SOLVENT = ("SOL", "HOH", "TIP3", "WAT", "POT", "CLA", "SOD", "NA", "CL", "K", "MG", "CAL")


def drop_solvent(patch: Structure, names=SOLVENT) -> Structure:
    """Leave only the lipids, so the tiled membrane can carry a topology.

    The relaxed patch comes back from GROMACS with its water and counterions in
    it.  Tiling those too would put a block of water between every pair of lipid
    blocks in the molecule list, and the box grows taller for the protein
    anyway, so the water would have to be topped up.  Taking it out here leaves
    one run of each species, which is a topology anyone can read, and `gmx
    solvate` puts the water back in one step.  What the equilibration bought is
    the lipids, and they are what is kept.
    """
    keep = ~np.isin(patch.resname, list(names))
    out = patch[keep]
    out.box = None if patch.box is None else patch.box.copy()
    return out


def build_parts(
    patch: Structure,
    *,
    size_x: float,
    size_y: float,
    protein_path=None,
    protein_z_shift: float = 0.0,
    protein_cutoff: float = 2.4,
    water_thickness: float | None = None,
    membrane_at: float | None = None,
    keep_solvent: bool = False,
) -> tuple[Structure | None, Structure, np.ndarray, SystemReport]:
    """Tile and carve, keeping the protein and the membrane apart.

    The two are returned separately because they reach GROMACS by different
    routes: the protein through pdb2gmx, which gives it hydrogens and a
    topology, and the membrane through the lipid topologies the patch was
    relaxed with.  Only after pdb2gmx has run do they become one file.
    """
    if not keep_solvent:
        patch = drop_solvent(patch)
    nx, ny = tiles_for_size(patch, size_x, size_y)
    membrane = tile(patch, nx, ny)
    box = membrane.box.copy()

    protein = None
    if protein_path is not None:
        # By extension, not read_pdb: a protein big enough to need a membrane
        # this large is often too big for a PDB file, whose atom serial stops
        # at 99,999 and residue number at 9,999.  The OMC of the Legionella
        # T4SS is 424,975 atoms.
        protein = read(str(protein_path))
        protein = Structure(
            coord=protein.coord,
            name=protein.name,
            resname=protein.resname,
            chain=protein.chain,
            resid=protein.resid,
            icode=protein.icode,
            element=protein.element,
            record=protein.record,
        )
        protein = center_protein(
            protein,
            box,
            midplane_of(membrane),
            z_shift=protein_z_shift,
            membrane_at=membrane_at,
        )
        # The box has to be tall enough to hold the protein with water above
        # and below it.  The protein sits on the bilayer, not in the middle of
        # the box, so growing the box is not enough on its own: both are moved
        # together until the lower of them clears the bottom by the same water
        # thickness that is left at the top.
        if water_thickness is not None:
            low = min(protein.coord[protein.heavy][:, 2].min(),
                      membrane.coord[membrane.heavy][:, 2].min())
            high = max(protein.coord[protein.heavy][:, 2].max(),
                       membrane.coord[membrane.heavy][:, 2].max())
            box[2] = max(box[2], (high - low) + 2.0 * water_thickness)
            lift = water_thickness - low
            protein = protein.translated(np.array([0.0, 0.0, lift]))
            membrane = membrane.translated(np.array([0.0, 0.0, lift]))
        membrane = membrane.with_box(box)
        # The carve is periodic in x and y, so a protein wider than the box
        # reaches around and cuts a second hole on the far side, and the
        # protein overlaps its own image in the run that follows.  There is no
        # membrane left to speak of either way.
        span = np.ptp(protein.coord[protein.heavy], axis=0)[:2]
        if span[0] > box[0] or span[1] > box[1]:
            raise ValueError(
                f"the protein spans {span[0]:.0f} by {span[1]:.0f} A and the membrane is "
                f"{box[0]:.0f} by {box[1]:.0f} A, so the protein would touch its own "
                "periodic image. Ask for a larger --size."
            )
        membrane, removed = carve(membrane, protein, cutoff=protein_cutoff)
        approach = closest_approach(membrane, protein)
        inside = inside_bilayer(membrane, protein)
        check_placement(removed, approach, inside)
    else:
        inside = -1
        removed = 0
        approach = float("inf")
        membrane = membrane.with_box(box)

    # The closest-contact number is measured among the lipids. The protein's
    # own geometry comes from its file and is not touched, and its bonded atoms
    # in neighboring residues are 1.3 A apart by nature, so including it would
    # report a bond as a clash.
    from .patch import min_heavy_distance

    n_atoms = len(membrane) + (0 if protein is None else len(protein))
    report = SystemReport(
        box=box,
        tiles=(nx, ny),
        n_lipids_before=patch.n_residues * nx * ny,
        n_lipids_removed=removed,
        n_lipids=patch.n_residues * nx * ny - removed,
        n_atoms=n_atoms,
        closest_lipid_to_protein=approach,
        min_lipid_distance=min_heavy_distance(membrane, clash_ceiling=4.0),
        n_protein_in_bilayer=inside,
    )
    return protein, membrane, box, report


def build_system(patch: Structure, **kwargs) -> tuple[Structure, SystemReport]:
    """Tile the patch to the requested size and put the protein in it."""
    protein, membrane, box, report = build_parts(patch, **kwargs)
    parts = [membrane] if protein is None else [protein, membrane]
    return concatenate(parts, box=box), report
