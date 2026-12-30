"""Patches and arguments that break the assumptions the builder is written on.

Three assumptions run through the placement code: that the patch is a bilayer,
that its lipids have phosphorus marking the leaflets, and that the protein is
smaller than the membrane it is going into. Each of them is true of every
membrane anyone would want to build and none of them is checked by the file
format, so each gets a test that says what happens when it is not.
"""

import numpy as np
import pytest

from membranebuilder.assemble import (
    build_parts,
    carve,
    center_protein,
    midplane_of,
    phosphate_planes,
    tile,
    tiles_for_size,
)
from membranebuilder.structure import Structure, read_pdb, write_pdb


def _slab(z_values, *, element="P", box=(60.0, 60.0, 80.0), per_plane=36):
    """A grid of atoms at each height in `z_values`, as a stand-in for leaflets."""
    xs, ys = np.meshgrid(np.linspace(5.0, 55.0, 6), np.linspace(5.0, 55.0, 6))
    xy = np.stack([xs.ravel(), ys.ravel()], axis=1)[:per_plane]
    coord = np.concatenate([np.column_stack([xy, np.full(len(xy), z)]) for z in z_values])
    n = len(coord)
    return Structure(
        coord=coord,
        name=np.asarray(["P"] * n, dtype=object),
        resname=np.asarray(["LIP"] * n, dtype=object),
        chain=np.asarray(["A"] * n, dtype=object),
        resid=np.arange(1, n + 1, dtype=np.int64),
        icode=np.asarray([""] * n, dtype=object),
        element=np.asarray([element] * n, dtype=object),
        record=np.asarray(["ATOM"] * n, dtype=object),
        box=np.asarray(box, dtype=float),
    )


# -- the patch ---------------------------------------------------------------


def test_the_planes_of_a_real_patch_are_the_head_groups(small_patch):
    patch, _ = small_patch
    lower, upper = phosphate_planes(patch)
    assert 25.0 < upper - lower < 60.0, "the planes are not a bilayer apart"
    assert midplane_of(patch) == pytest.approx(0.5 * (lower + upper))


def test_a_patch_with_no_phosphorus_falls_back_to_its_outside(small_patch):
    """Cholesterol and ceramide have none, so a patch of either has no planes.

    The fallback puts them at the outermost heavy atoms, which is the whole
    bilayer rather than the head groups. The midplane, which is what the
    protein is placed against, is still the middle of the bilayer, so a build
    is still in the right place; what changes is that every protein atom
    counts as being between the planes.
    """
    patch, _ = small_patch
    carbon = Structure(**{**patch.__dict__, "element": np.asarray(["C"] * len(patch), dtype=object)})
    lower, upper = phosphate_planes(carbon)
    heavy_z = carbon.coord[carbon.heavy][:, 2]
    assert (lower, upper) == (pytest.approx(heavy_z.min()), pytest.approx(heavy_z.max()))
    assert midplane_of(carbon) == pytest.approx(0.5 * (heavy_z.min() + heavy_z.max()), abs=2.0)


def test_a_monolayer_puts_its_two_planes_on_top_of_each_other():
    """One leaflet is not a bilayer, and the midplane lands in the leaflet.

    A build from such a patch is a protein lying against a monolayer, which is
    what the user asked for; nothing here should pretend it is a bilayer.
    """
    one = _slab([30.0])
    lower, upper = phosphate_planes(one)
    assert upper - lower < 1.0
    assert midplane_of(one) == pytest.approx(30.0, abs=0.5)


def test_leaflets_of_unequal_size_still_give_the_plane_between_them():
    """An asymmetric patch has more lipids in one leaflet than the other."""
    thin = _slab([-18.0], per_plane=9)
    thick = _slab([18.0], per_plane=36)
    both = Structure(
        coord=np.concatenate([thin.coord, thick.coord]),
        name=np.concatenate([thin.name, thick.name]),
        resname=np.concatenate([thin.resname, thick.resname]),
        chain=np.concatenate([thin.chain, thick.chain]),
        resid=np.arange(1, len(thin) + len(thick) + 1, dtype=np.int64),
        icode=np.concatenate([thin.icode, thick.icode]),
        element=np.concatenate([thin.element, thick.element]),
        record=np.concatenate([thin.record, thick.record]),
        box=thin.box.copy(),
    )
    assert midplane_of(both) == pytest.approx(0.0, abs=0.5), "the planes were weighted by count"


def test_a_patch_that_is_not_square_tiles_to_the_right_shape(small_patch):
    """Nothing requires the patch to be square, and a count per axis is wrong
    the moment it is not."""
    patch, _ = small_patch
    wide = patch.with_box(np.array([2.0 * patch.box[0], patch.box[1], patch.box[2]]))
    nx, ny = tiles_for_size(wide, 300.0, 300.0)
    assert nx * wide.box[0] >= 300.0 and ny * wide.box[1] >= 300.0
    assert nx < ny, "the long axis needed as many copies as the short one"
    built = tile(wide, nx, ny)
    assert built.box[:2] == pytest.approx([nx * wide.box[0], ny * wide.box[1]])


# -- the arguments -----------------------------------------------------------


def test_a_membrane_smaller_than_one_patch_gives_one_patch(small_patch):
    """Cutting a patch would break the periodicity the method rests on, so the
    membrane is rounded up and the box it ends up with is reported."""
    patch, _ = small_patch
    assert tiles_for_size(patch, 1.0, 1.0) == (1, 1)
    assert tiles_for_size(patch, patch.box[0] + 0.1, patch.box[1]) == (2, 1)


@pytest.mark.parametrize("size", [0.0, -50.0])
def test_a_size_that_is_not_positive_is_refused(small_patch, size):
    patch, _ = small_patch
    with pytest.raises(ValueError, match="positive"):
        tiles_for_size(patch, size, 100.0)


def test_a_protein_wider_than_the_membrane_is_refused(small_patch, kcsa_path, tmp_path):
    """The carve is periodic, so such a protein cuts a second hole on the far
    side and overlaps its own image once the run starts."""
    patch, _ = small_patch
    protein = read_pdb(kcsa_path)
    span = np.ptp(protein.coord[protein.heavy], axis=0)
    stretched = protein.translated(np.zeros(3))
    stretched.coord = protein.coord * np.array([4.0, 4.0, 1.0])
    path = tmp_path / "wide.pdb"
    write_pdb(path, stretched)
    with pytest.raises(ValueError, match="periodic image"):
        build_parts(patch, size_x=1.2 * span[0], size_y=1.2 * span[1], protein_path=path)


def test_a_protein_that_fits_is_not_refused(small_patch, kcsa_path):
    patch, _ = small_patch
    _, membrane, _, report = build_parts(
        patch, size_x=200.0, size_y=200.0, protein_path=kcsa_path, membrane_at=0.0
    )
    assert report.n_lipids_removed > 0
    assert report.closest_lipid_to_protein >= 2.4 - 1e-6


def test_a_membrane_at_outside_the_protein_is_refused(small_patch, kcsa_path):
    """The number names a height in the protein's own file, so one that is not
    in the protein leaves it hundreds of angstroms from the bilayer.

    This passed while the neighbor search wrapped in z as well as in x and y.
    The protein was 500 A below the membrane and the wrap brought it back
    around to within a few angstroms of the top leaflet, so the carve cut a
    hole for it, the reported clearance was the fake distance, and the guard
    saw a protein on the membrane.
    """
    patch, _ = small_patch
    with pytest.raises(ValueError, match="not in it and not on it"):
        build_parts(patch, size_x=200.0, size_y=200.0, protein_path=kcsa_path, membrane_at=500.0)


def test_the_carve_removes_whole_lipids_and_never_part_of_one(small_patch, kcsa_path):
    """Half a lipid has no topology, so the run would not start."""
    patch, _ = small_patch
    membrane = tile(patch, 4, 4)
    protein = center_protein(read_pdb(kcsa_path), membrane.box, midplane_of(membrane))
    sizes_before = np.bincount(membrane.residue_index)
    carved, removed = carve(membrane, protein, cutoff=2.4)
    assert removed > 0
    sizes_after = np.bincount(carved.residue_index)
    assert len(sizes_after) == len(sizes_before) - removed
    assert sizes_after.sum() == len(carved)
    assert set(sizes_after.tolist()) <= set(sizes_before.tolist())


# -- a patch too narrow for its own lipids -----------------------------------


def _chain(xs, box):
    """One molecule whose atoms sit at the given x, in a box of the given width."""
    n = len(xs)
    return Structure(
        coord=np.column_stack([np.asarray(xs, dtype=float), np.zeros(n), np.zeros(n)]),
        name=np.asarray([f"C{k}" for k in range(n)], dtype=object),
        resname=np.asarray(["LIP"] * n, dtype=object),
        chain=np.asarray(["A"] * n, dtype=object),
        resid=np.ones(n, dtype=np.int64),
        icode=np.asarray([""] * n, dtype=object),
        element=np.asarray(["C"] * n, dtype=object),
        record=np.asarray(["ATOM"] * n, dtype=object),
        box=np.array([box, box, 100.0]),
    )


def test_a_molecule_the_box_cut_is_put_back_together():
    """The case make_whole is for: a lipid in two pieces at opposite edges."""
    from membranebuilder.structure import make_whole

    whole = make_whole(_chain([19.0, 0.0, 1.0], 20.0))
    assert np.ptp(whole.coord[:, 0]) == pytest.approx(2.0)


def test_a_molecule_longer_than_half_the_box_is_refused():
    """The 32-lipid POPC patch, and why tiling it gave a 1.51 Å contact.

    Each atom goes to the nearest periodic image of the molecule's first atom,
    which tells the two sides of a cut apart only while the molecule is
    shorter than half the box.  A 32-lipid POPC patch is 32.8 Å square and a
    POPC molecule reaches up to 28.6 Å, so 18 of its 32 lipids come back
    together wrongly and the tiled membrane has a 1.51 Å contact where the
    patch itself reports 2.68.  Nothing downstream can see that the atoms are
    on the wrong side; the minimization just fails.
    """
    from membranebuilder.structure import make_whole

    with pytest.raises(ValueError, match="half the"):
        make_whole(_chain([0.0, 8.0, 16.0], 20.0))


def test_a_patch_wide_enough_for_its_lipids_passes_through(small_patch):
    from membranebuilder.structure import make_whole

    patch, _ = small_patch
    whole = make_whole(patch)
    assert len(whole) == len(patch)
    assert whole.box == pytest.approx(patch.box)
