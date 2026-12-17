"""Tiling, carving and the finished system."""

import numpy as np

from membranebuilder import build_system, min_heavy_distance, read_pdb, tile, tiles_for_size
from membranebuilder.assemble import carve, center_protein, closest_approach
from membranebuilder.patch import DEFAULT_CLASH


def test_tiling_leaves_no_seam(small_patch):
    """Copies of a periodic patch meet as the patch meets its own image.

    If there were a seam, the closest pair of atoms in the tiled membrane would
    be closer than the closest pair in the patch.
    """
    patch, _ = small_patch
    membrane = tile(patch, 3, 2)
    assert len(membrane) == 6 * len(patch)
    assert membrane.n_residues == 6 * patch.n_residues
    assert np.allclose(membrane.box[:2], patch.box[:2] * np.array([3, 2]))
    assert min_heavy_distance(membrane, clash_ceiling=4.0) >= min_heavy_distance(
        patch, clash_ceiling=4.0
    ) - 1e-6


def test_tiles_round_up_and_the_size_is_reported(small_patch):
    patch, _ = small_patch
    nx, ny = tiles_for_size(patch, 200.0, 100.0)
    assert nx * patch.box[0] >= 200.0
    assert ny * patch.box[1] >= 100.0
    assert (nx - 1) * patch.box[0] < 200.0


def test_carving_removes_whole_lipids_and_clears_the_protein(small_patch, kcsa_path):
    patch, _ = small_patch
    membrane = tile(patch, 3, 3)
    protein = center_protein(read_pdb(kcsa_path), membrane.box)
    carved, removed = carve(membrane, protein, cutoff=2.4)

    assert removed > 0
    atoms_per_lipid = len(patch) // patch.n_residues
    assert (len(membrane) - len(carved)) % atoms_per_lipid == 0, "part of a lipid was removed"
    assert carved.n_residues == membrane.n_residues - removed
    assert closest_approach(carved, protein) >= 2.4


def test_a_full_system_builds_and_holds_together(small_patch, kcsa_path, tmp_path):
    patch, _ = small_patch
    system, report = build_system(
        patch, size_x=150.0, size_y=150.0, protein_path=kcsa_path, water_thickness=20.0
    )
    assert report.n_lipids > 100
    assert report.n_lipids_removed > 0
    assert report.closest_lipid_to_protein >= 2.4
    assert report.min_lipid_distance >= DEFAULT_CLASH - 1e-6
    assert len(system) == report.n_atoms

    from membranebuilder import write_pdb

    path = tmp_path / "system.pdb"
    write_pdb(path, system)
    back = read_pdb(path)
    assert len(back) == len(system)
    assert np.allclose(back.box, system.box, atol=1e-3)


def test_membrane_only_builds(small_patch):
    """A call with no protein used to stop with UnboundLocalError."""
    patch, _ = small_patch
    system, report = build_system(patch, size_x=120.0, size_y=120.0)
    assert report.n_lipids_removed == 0
    assert len(system) > len(patch)


def test_the_protein_is_centered_in_the_plane(small_patch, kcsa_path):
    patch, _ = small_patch
    membrane = tile(patch, 3, 3)
    protein = center_protein(read_pdb(kcsa_path), membrane.box, z_shift=5.0)
    heavy = protein.coord[protein.heavy]
    assert np.allclose(heavy[:, :2].mean(axis=0), membrane.box[:2] / 2.0, atol=1e-6)
    assert np.isclose(heavy[:, 2].mean(), membrane.box[2] / 2.0 + 5.0, atol=1e-6)


def test_tiling_reproduces_every_contact_exactly(small_patch):
    """The sharp form of the no-seam claim.

    A periodic patch meets its copy across their shared face exactly as it
    meets its own periodic image, so the tiled membrane's set of interatomic
    distances is the patch's set repeated once per copy.  Checked bin by bin on
    the pair-distance histogram out to 6 A, which includes every contact that
    matters: if the edges did not match, bins at short distance would gain or
    lose pairs.
    """
    from scipy.spatial import cKDTree

    def histogram(s, rmax=6.0, nbins=60):
        heavy = s.heavy
        coord = s.coord[heavy].copy()
        box = s.box.copy()
        coord[:, :2] = np.mod(coord[:, :2], box[:2])
        coord[:, 2] = np.mod(coord[:, 2], box[2])
        pairs = cKDTree(coord, boxsize=box).query_pairs(rmax, output_type="ndarray")
        delta = coord[pairs[:, 0]] - coord[pairs[:, 1]]
        delta -= box * np.round(delta / box)
        return np.histogram(np.sqrt((delta ** 2).sum(axis=1)), bins=nbins, range=(0.0, rmax))[0]

    patch, _ = small_patch
    reference = histogram(patch)
    assert reference.sum() > 1000
    for nx, ny in ((2, 2), (3, 2)):
        assert np.array_equal(histogram(tile(patch, nx, ny)), nx * ny * reference)
