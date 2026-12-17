"""Building the small bilayer patch that everything else is made from.

The patch is the only place where lipids are positioned one at a time, and it
is small: a few hundred lipids, a few tens of thousands of atoms.  It is built
with more room than a real membrane has, so that no two atoms start on top of
each other, and the lateral pressure of a short equilibration run then pulls it
in to its own area per lipid.  A finished membrane of any size is made by
copying the relaxed patch, which is why the cost of getting the patch right is
paid once rather than once per system.

Two things here fix defects of the published builder.  Lipids keep the geometry
of their template, so no bond starts compressed.  The two leaflets sit on
lattices offset by half a step, so the tip of a tail does not sit directly
above the tip of the tail facing it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.spatial import cKDTree

from . import lipid as lipid_module
from .lipid import LipidTemplate
from .structure import Structure

# Heavy atoms closer than this (angstroms) count as overlapping.
DEFAULT_CLASH = 2.0
# And no two atoms at all, hydrogens included, may come this close.  A pair at
# a few tenths of an angstrom carries a Lennard-Jones energy that minimization
# cannot always walk back from.
DEFAULT_CLASH_HYDROGEN = 1.5


@dataclass
class PatchReport:
    """What the builder did, for the log and for the paper's methods section."""

    box: np.ndarray
    counts: dict[str, int]
    n_lipids: int
    area_per_lipid: float
    min_heavy_distance: float
    min_atom_distance: float
    sites_left_empty: int
    passes_used: int
    extra: dict = field(default_factory=dict)

    def __str__(self) -> str:
        composition = ", ".join(f"{k} {v}" for k, v in sorted(self.counts.items()))
        return (
            f"patch {self.box[0]:.1f} x {self.box[1]:.1f} x {self.box[2]:.1f} A, "
            f"{self.n_lipids} lipids ({composition}), "
            f"{self.area_per_lipid:.1f} A^2 per lipid before relaxation, "
            f"closest heavy-atom pair {self.min_heavy_distance:.2f} A, "
            f"closest pair of any atoms {self.min_atom_distance:.2f} A, "
            f"{self.sites_left_empty} sites left empty, {self.passes_used} passes"
        )


def _lattice(box_x: float, box_y: float, area_per_lipid: float) -> tuple[np.ndarray, int, int]:
    """Sites for one leaflet, on a lattice that repeats with the box.

    Rows are offset by half a step, which packs disks better than a square
    lattice and spreads the first neighbors evenly.  The number of rows is kept
    even so that the offset is consistent across the periodic boundary.
    """
    step_x = np.sqrt(2.0 * area_per_lipid / np.sqrt(3.0))
    step_y = step_x * np.sqrt(3.0) / 2.0

    # The number of rows has to be even for the half-step offset to repeat with
    # the box, and both counts are whole numbers, so the area a site actually
    # gets is not the area asked for.  Search the nearby counts and take the
    # pair whose area is closest to the request, never below it: a site with
    # less area than asked for is where placement starts to fail.
    best = None
    for nx in {max(1, int(np.floor(box_x / step_x))), max(1, int(np.ceil(box_x / step_x)))}:
        for ny in {
            max(2, 2 * int(np.floor(box_y / step_y / 2))),
            max(2, 2 * int(np.ceil(box_y / step_y / 2))),
        }:
            area = box_x * box_y / (nx * ny)
            penalty = (area_per_lipid - area) * (3.0 if area < area_per_lipid else 1.0)
            score = abs(penalty)
            if best is None or score < best[0]:
                best = (score, nx, ny)
    _, nx, ny = best

    ax, ay = box_x / nx, box_y / ny
    i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    x = (i + 0.5 * (j % 2)) * ax
    y = j * ay
    return np.stack([x.ravel(), y.ravel()], axis=1), nx, ny


def _composition(templates: list[LipidTemplate], ratios: list[float], n_sites: int,
                 rng: np.random.Generator) -> np.ndarray:
    """Which template goes on each site, in the requested proportions.

    The counts are rounded so that they add up to the number of sites exactly,
    rather than drawn at random, so a 7:3 mixture really is 7:3 and not 7:3 on
    average.
    """
    weights = np.asarray(ratios, dtype=float)
    if np.any(weights < 0) or weights.sum() <= 0:
        raise ValueError("lipid ratios must be non-negative and not all zero")
    weights = weights / weights.sum()
    exact = weights * n_sites
    counts = np.floor(exact).astype(int)
    short = n_sites - counts.sum()
    if short:
        order = np.argsort(-(exact - counts))
        counts[order[:short]] += 1
    choice = np.repeat(np.arange(len(templates)), counts)
    rng.shuffle(choice)
    return choice


def _wrap(coord: np.ndarray, box: np.ndarray) -> np.ndarray:
    """Put coordinates in [0, box) so a periodic tree can be built on them."""
    wrapped = coord.copy()
    wrapped[:, :2] = np.mod(wrapped[:, :2], box[:2])
    wrapped[:, 2] = np.mod(wrapped[:, 2], box[2])
    return wrapped


def _build_once(
    templates: list[LipidTemplate],
    ratios: list[float],
    *,
    box_x: float = 70.0,
    box_y: float = 70.0,
    area_per_lipid: float = 80.0,
    midplane_gap: float = 2.0,
    water_thickness: float = 20.0,
    clash: float = DEFAULT_CLASH,
    clash_hydrogen: float = DEFAULT_CLASH_HYDROGEN,
    lower_ratios: list[float] | None = None,
    jitter: float = 0.15,
    max_passes: int = 40,
    tries_per_lipid: int = 25,
    seed: int = 0,
) -> tuple[Structure, PatchReport]:
    """One attempt at a patch, at exactly the area per lipid asked for.

    Parameters
    ----------
    area_per_lipid : the area each lipid is given at the start, in square
        angstroms.  It is deliberately larger than the equilibrium value (about
        64 for fluid POPC), because a membrane built at its final density from
        single-conformer templates cannot avoid overlaps.  The equilibration
        run brings it down.
    midplane_gap : the distance left between the tail tips of the two leaflets.
    water_thickness : how much empty z to leave on each side of the bilayer for
        water, which is added later by `gmx solvate`.
    clash : heavy-atom distance below which two lipids count as overlapping.
    clash_hydrogen : the same for all atoms, hydrogens included.  Two hydrogens
        can pass within a fraction of an angstrom while every heavy atom stays
        clear, and that pair is enough to stop an energy minimization.
    lower_ratios : the composition of the lower leaflet, if it differs from the
        upper one.  A plasma membrane and a bacterial inner membrane are both
        asymmetric, so the two leaflets are allowed to differ; leaving this out
        gives both leaflets the same composition.
    jitter : random in-plane displacement from the lattice site, as a fraction
        of the lattice step.  It stops the finished patch from looking like a
        crystal.

    Returns
    -------
    The patch, with its box set, and a report of what was built.
    """
    if len(templates) != len(ratios):
        raise ValueError("each lipid template needs a ratio")
    if not templates:
        raise ValueError("no lipid templates given")
    if lower_ratios is None:
        lower_ratios = list(ratios)
    elif len(lower_ratios) != len(templates):
        raise ValueError("lower_ratios must give one number per lipid template")

    rng = np.random.default_rng(seed)
    sites, nx, ny = _lattice(box_x, box_y, area_per_lipid)
    step_x, step_y = box_x / nx, box_y / ny
    n_sites = len(sites)

    thickness = max(t.height for t in templates) * 2.0 + midplane_gap
    box_z = thickness + 2.0 * water_thickness
    box = np.array([box_x, box_y, box_z])

    # Offset the lower leaflet by half a step so that tail tips do not meet
    # head on across the midplane.
    plan = []
    for leaflet, offset, mix in (
        ("upper", np.zeros(2), ratios),
        ("lower", np.array([0.5 * step_x, 0.5 * step_y]), lower_ratios),
    ):
        choice = _composition(templates, mix, n_sites, rng)
        for site, which in zip(sites, choice):
            plan.append((leaflet, templates[which], site + offset))

    # Place every lipid once, then mend the overlaps.
    coords = [None] * len(plan)
    for index, (leaflet, template, site) in enumerate(plan):
        coords[index] = _draw(template, site, leaflet, midplane_gap, step_x, step_y, jitter, rng)

    atom_lipid = np.concatenate(
        [np.full(len(plan[i][1].atoms), i) for i in range(len(plan))]
    )
    heavy_flag = np.concatenate([plan[i][1].atoms.heavy for i in range(len(plan))])
    alive = np.ones(len(plan), dtype=bool)

    # Two distances, not one.  Heavy atoms have to keep `clash` apart, which is
    # the usual criterion for a built membrane.  But a hydrogen sticking out of
    # one lipid can pass within a fraction of an angstrom of another while
    # every heavy atom stays clear, and the Lennard-Jones energy of a pair that
    # close is enormous: minimization may fail outright, and grompp will warn.
    # So every atom, hydrogen included, also has to keep `clash_hydrogen`.
    def offenders(positions, alive_now):
        """Pairs of lipids that are too close, by either rule."""
        found = []
        for mask_flag, cutoff in ((heavy_flag, clash), (None, clash_hydrogen)):
            keep = alive_now[atom_lipid] if mask_flag is None else alive_now[atom_lipid] & mask_flag
            tree_here = cKDTree(_wrap(positions[keep], box), boxsize=box)
            pairs_here = tree_here.query_pairs(cutoff, output_type="ndarray")
            owner_here = atom_lipid[keep]
            if len(pairs_here):
                bad = owner_here[pairs_here]
                found.append(bad[bad[:, 0] != bad[:, 1]])
        return (np.concatenate(found) if found else np.zeros((0, 2), dtype=int))

    passes = 0
    for passes in range(1, max_passes + 1):
        stacked = np.concatenate([coords[i] for i in range(len(plan))])
        bad_pairs = offenders(stacked, alive)
        if len(bad_pairs) == 0:
            break

        keep_all = alive[atom_lipid]
        tree = cKDTree(_wrap(stacked[keep_all], box), boxsize=box)
        owner = atom_lipid[keep_all]
        is_heavy = heavy_flag[keep_all]

        # Move the lipid with the larger index of each clashing pair; the other
        # one stays, so a chain of clashes unwinds instead of circling.
        movers = np.unique(bad_pairs.max(axis=1))
        for index in movers:
            leaflet, template, site = plan[index]
            mask = template.atoms.heavy
            best = None
            for _ in range(tries_per_lipid):
                trial = _draw(template, site, leaflet, midplane_gap, step_x, step_y, jitter, rng)
                if _touches(trial, mask, tree, owner, is_heavy, index, box, clash, clash_hydrogen):
                    continue
                best = trial
                break
            if best is None:
                alive[index] = False
            else:
                coords[index] = best

    # Assemble what survived, with the species gathered rather than interleaved.
    #
    # A GROMACS topology is a list of molecule names and counts, so grompp reads
    # the structure straight through: the first N residues are the first species,
    # the M after them the second, and so on.  Sites are filled in a scrambled
    # order, so a mixture comes out interleaved, and grompp then gives a POPE
    # molecule the parameters of a POPC.  It does notice, but it reports every
    # mismatched atom under one warning that -maxwarn swallows, so the run goes
    # ahead and produces a membrane made of the wrong molecules.  Sorting by
    # species here is what keeps the structure and the topology saying the same
    # thing.  The sort is stable, so within a species the placement order stands,
    # and the order is alphabetical to match the topology writer.
    survivors = [
        (plan[index][1].name, plan[index][0], plan[index][1].atoms, coords[index])
        for index in range(len(plan))
        if alive[index]
    ]
    if not survivors:
        raise RuntimeError("every lipid was removed; try a larger area per lipid")
    survivors.sort(key=lambda item: item[0])

    parts = []
    counts: dict[str, int] = {}
    for resid, (name, leaflet, atoms, coord) in enumerate(survivors, start=1):
        counts[name] = counts.get(name, 0) + 1
        parts.append(
            Structure(
                coord=coord,
                name=atoms.name,
                resname=atoms.resname,
                chain=np.asarray(["U" if leaflet == "upper" else "D"] * len(atoms), dtype=object),
                resid=np.full(len(atoms), resid, dtype=np.int64),
                icode=atoms.icode,
                element=atoms.element,
                record=atoms.record,
            )
        )

    from .structure import concatenate

    patch = concatenate(parts, box=box)
    # Bring each lipid into the box by its own center, never atom by atom.
    # Wrapping atoms would cut molecules in half at the boundary, and a copy of
    # a cut patch meets its neighbor as two halves of different residues rather
    # than as one lipid.  A lipid whose center is inside the box may stick out
    # of it, which is what a periodic system looks like.
    coord = patch.coord.copy()
    residue = patch.residue_index
    starts = patch.residue_start
    ends = np.append(starts[1:], len(patch))
    for begin, end in zip(starts, ends):
        center = coord[begin:end, :2].mean(axis=0)
        coord[begin:end, :2] -= np.floor(center / box[:2]) * box[:2]
    coord[:, 2] += 0.5 * box_z
    patch = Structure(
        coord=coord,
        name=patch.name,
        resname=patch.resname,
        chain=patch.chain,
        resid=patch.resid,
        icode=patch.icode,
        element=patch.element,
        record=patch.record,
        box=box,
    )

    report = PatchReport(
        box=box,
        counts=counts,
        n_lipids=int(alive.sum()),
        area_per_lipid=2.0 * box_x * box_y / max(1, int(alive.sum())),
        min_heavy_distance=min_heavy_distance(patch, clash_ceiling=clash),
        min_atom_distance=min_heavy_distance(patch, clash_ceiling=clash_hydrogen, heavy_only=False),
        sites_left_empty=int((~alive).sum()),
        passes_used=passes,
        extra={"lattice": (nx, ny), "step": (step_x, step_y), "midplane_gap": midplane_gap},
    )
    return patch, report


def _touches(trial, heavy_mask, tree, owner, is_heavy, index, box, clash, clash_hydrogen) -> bool:
    """Would this placement break either distance rule against what is there?"""
    for positions, is_heavy_trial, cutoff in (
        (trial[heavy_mask], True, clash),
        (trial, False, clash_hydrogen),
    ):
        for hit in tree.query_ball_point(_wrap(positions, box), cutoff):
            if not hit:
                continue
            hit = np.asarray(hit, dtype=int)
            other = hit[owner[hit] != index]
            if len(other) == 0:
                continue
            if is_heavy_trial:
                # Heavy against heavy only; the all-atom pass covers the rest.
                if np.any(is_heavy[other]):
                    return True
            else:
                return True
    return False


def _draw(template: LipidTemplate, site: np.ndarray, leaflet: str, midplane_gap: float,
          step_x: float, step_y: float, jitter: float, rng: np.random.Generator) -> np.ndarray:
    """One random placement of a lipid at a site."""
    dx, dy = rng.uniform(-jitter, jitter, size=2) * np.array([step_x, step_y])
    return lipid_module.place(
        template,
        x=float(site[0] + dx),
        y=float(site[1] + dy),
        azimuth=float(rng.uniform(0.0, 2.0 * np.pi)),
        leaflet=leaflet,
        midplane_gap=midplane_gap,
    )


def min_heavy_distance(structure: Structure, *, clash_ceiling: float = 6.0,
                       heavy_only: bool = True) -> float:
    """The closest pair on different residues, honoring the box.

    Hydrogens are left out unless `heavy_only` is False.  Returns
    `clash_ceiling` when no pair is closer than that, so the search stays cheap
    for a large system.
    """
    heavy = structure.heavy if heavy_only else np.ones(len(structure), dtype=bool)
    coord = structure.coord[heavy]
    residue = structure.residue_index[heavy]
    if structure.box is None:
        tree = cKDTree(coord)
    else:
        tree = cKDTree(_wrap(coord, structure.box), boxsize=structure.box)
    pairs = tree.query_pairs(clash_ceiling, output_type="ndarray")
    if len(pairs) == 0:
        return float(clash_ceiling)
    pairs = pairs[residue[pairs[:, 0]] != residue[pairs[:, 1]]]
    if len(pairs) == 0:
        return float(clash_ceiling)
    delta = coord[pairs[:, 0]] - coord[pairs[:, 1]]
    if structure.box is not None:
        delta -= structure.box * np.round(delta / structure.box)
    return float(np.sqrt((delta ** 2).sum(axis=1)).min())


def build_patch(
    templates: list[LipidTemplate],
    ratios: list[float],
    *,
    area_per_lipid: float = 80.0,
    fill_every_site: bool = True,
    max_attempts: int = 8,
    **kwargs,
) -> tuple[Structure, PatchReport]:
    """Build a patch in which every site is filled and nothing overlaps.

    A lipid template is one rigid conformer, so below some area per lipid a
    fraction of the sites cannot be filled without an overlap, however many
    orientations are tried.  Rather than leave vacancies, or silently accept
    atoms on top of each other, the builder backs off: it tries the area asked
    for, and if any site is left empty it opens the lattice by five percent and
    tries again, until the patch is full.  The area it settled on is in the
    report.

    Starting sparser costs nothing in the end, because the equilibration run
    compresses the patch to its own area per lipid regardless of where it
    started.  What a vacancy would cost is a hole in the bilayer that has to
    close before the membrane means anything.

    Pass `fill_every_site=False` to take the first attempt whatever it gives.
    """
    attempt_area = float(area_per_lipid)
    last = None
    for attempt in range(max_attempts):
        patch, report = _build_once(templates, ratios, area_per_lipid=attempt_area, **kwargs)
        last = (patch, report)
        if not fill_every_site or report.sites_left_empty == 0:
            report.extra["area_requested"] = area_per_lipid
            report.extra["attempts"] = attempt + 1
            return patch, report
        attempt_area *= 1.05
    patch, report = last
    report.extra["area_requested"] = area_per_lipid
    report.extra["attempts"] = max_attempts
    return patch, report
