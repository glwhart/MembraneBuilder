"""What the patch has to be: real lipids, undistorted, with nothing on top of anything."""

import numpy as np

from membranebuilder import analyze, geometry, min_heavy_distance
from membranebuilder.patch import DEFAULT_CLASH


def test_both_leaflets_have_the_same_handedness(small_patch):
    """The defect that made every lipid of one leaflet a mirror image.

    POPC's glycerol center is C2, with O21, C1 and C3 around it.  Every lipid
    in a real membrane has the same sign, whichever leaflet it is in.
    """
    patch, _ = small_patch
    signs = analyze.handedness(patch, "POPC", "C2", ("O21", "C1", "C3"))
    assert len(signs) > 50
    assert len(np.unique(signs)) == 1, "the two leaflets have opposite handedness"


def test_lipids_are_rigid_copies_of_the_template(small_patch, popc):
    """No lipid is scaled: every internal distance is the template's.

    The published builder shrank each lipid to 70% of its width to fit more in,
    which shortens every bond with an in-plane component.
    """
    patch, _ = small_patch
    template = popc.atoms.coord
    reference = np.linalg.norm(template[:, None, :] - template[None, :, :], axis=-1)

    residue = patch.residue_index
    for r in np.unique(residue)[:: max(1, patch.n_residues // 12)]:
        coord = patch.coord[residue == r]
        assert len(coord) == len(template)
        distances = np.linalg.norm(coord[:, None, :] - coord[None, :, :], axis=-1)
        assert np.allclose(distances, reference, atol=1e-4)


def test_no_overlapping_heavy_atoms_anywhere(small_patch):
    """Including across the periodic boundary and between the leaflets."""
    patch, report = small_patch
    assert report.sites_left_empty <= 2, report
    assert min_heavy_distance(patch, clash_ceiling=4.0) >= DEFAULT_CLASH


def test_the_two_leaflets_point_the_right_ways(small_patch):
    patch, _ = small_patch
    upper, lower = analyze.leaflet_of_each_lipid(patch, {"POPC"})
    assert abs(len(upper) - len(lower)) <= 2
    phosphorus = patch.element == "P"
    residue = patch.residue_index
    z = patch.coord[phosphorus][:, 2]
    in_upper = np.isin(residue[phosphorus], upper)
    assert z[in_upper].mean() > z[~in_upper].mean()


def test_the_report_gives_an_area_per_lipid(small_patch):
    patch, report = small_patch
    measured = analyze.describe(patch, ["POPC"])
    assert 60.0 < measured.area_per_lipid < 110.0
    assert abs(measured.area_per_lipid - report.area_per_lipid) < 2.0
    assert measured.phosphate_separation is not None
    assert 25.0 < measured.phosphate_separation < 60.0


def test_a_mixture_gets_the_ratio_asked_for(popc, popc_path):
    """Counts are rounded to the requested ratio, not drawn at random."""
    from membranebuilder import build_patch, load_lipid

    second = load_lipid(popc_path, name="POPE")
    patch, report = build_patch(
        [popc, second], [7.0, 3.0], box_x=45.0, box_y=45.0, area_per_lipid=85.0, seed=5
    )
    total = report.counts.get("POPC", 0) + report.counts.get("POPE", 0)
    assert total == report.n_lipids
    fraction = report.counts.get("POPE", 0) / total
    assert abs(fraction - 0.3) < 0.05


def test_every_placement_was_a_rotation(popc):
    """A lipid in the patch can be carried onto the template by a rotation.

    This is the strong form of the handedness test: not only does the sign of
    one center survive, the whole molecule is congruent to the template with a
    determinant of +1.
    """
    from membranebuilder import build_patch

    patch, _ = build_patch([popc], [1.0], box_x=40.0, box_y=40.0, area_per_lipid=85.0, seed=7)
    template = popc.atoms.coord - popc.atoms.coord.mean(axis=0)
    residue = patch.residue_index
    for r in np.unique(residue)[:6]:
        coord = patch.coord[residue == r]
        coord = coord - coord.mean(axis=0)
        # Kabsch, without the usual sign correction, so a reflection would show.
        u, _, vt = np.linalg.svd(template.T @ coord)
        matrix = (u @ vt).T
        assert np.linalg.det(matrix) > 0.99, "the lipid is a mirror image of the template"
        assert np.allclose(template @ matrix.T, coord, atol=1e-3)


def test_the_leaflets_can_differ(popc, popc_path):
    """Real plasma and bacterial inner membranes are asymmetric."""
    from membranebuilder import analyze, build_patch, load_lipid

    other = load_lipid(popc_path, name="POPE")
    patch, report = build_patch(
        [popc, other], [1.0, 0.0], lower_ratios=[0.0, 1.0],
        box_x=45.0, box_y=45.0, area_per_lipid=85.0, seed=11,
    )
    upper, lower = analyze.leaflet_of_each_lipid(patch, {"POPC", "POPE"})
    residue = patch.residue_index
    names_upper = {patch.resname[residue == r][0] for r in upper}
    names_lower = {patch.resname[residue == r][0] for r in lower}
    assert names_upper == {"POPC"}
    assert names_lower == {"POPE"}
    assert report.counts == {"POPC": len(upper), "POPE": len(lower)}


def test_a_molecule_cut_by_the_box_is_put_back_before_it_is_moved(small_patch):
    """The failure that stopped the first cluster run.

    GROMACS writes coordinates wrapped atom by atom, so a lipid on a boundary
    comes back in two pieces.  Its center then lands in the middle of the box,
    and compressing by that center drives it into whatever is really there.
    """
    from membranebuilder import make_whole, shrink

    patch, _ = small_patch
    box = patch.box

    # Wrap atom by atom, the way GROMACS does.
    coord = patch.coord.copy()
    coord[:, :2] = np.mod(coord[:, :2], box[:2])
    wrapped = type(patch)(
        coord=coord, name=patch.name, resname=patch.resname, chain=patch.chain,
        resid=patch.resid, icode=patch.icode, element=patch.element,
        record=patch.record, box=box.copy(),
    )
    starts = wrapped.residue_start
    ends = np.append(starts[1:], len(wrapped))
    spans = np.array([np.ptp(wrapped.coord[b:e, :2], axis=0).max() for b, e in zip(starts, ends)])
    assert (spans > 0.4 * box[0]).any(), "the test did not manage to cut any molecule"

    whole = make_whole(wrapped)
    starts = whole.residue_start
    ends = np.append(starts[1:], len(whole))
    spans = np.array([np.ptp(whole.coord[b:e, :2], axis=0).max() for b, e in zip(starts, ends)])
    assert spans.max() < 0.4 * box[0], "a molecule is still in pieces"

    # And shrinking the cut structure must give the same answer as shrinking
    # the whole one, which is what make_whole inside shrink buys.
    from membranebuilder.patch import min_heavy_distance

    assert min_heavy_distance(shrink(wrapped, 0.97), clash_ceiling=4.0) > 1.0


def test_a_mixture_comes_out_grouped_by_species(popc, popc_path):
    """Every molecule of one species together, in the order the topology uses.

    A GROMACS topology names molecules and counts, so grompp reads the
    coordinates straight through and takes the first N residues to be the first
    species.  If the patch interleaves them, every lipid after the first
    mismatch is simulated with another species' parameters.  grompp sees it but
    folds every mismatched atom into one warning that -maxwarn hides, so the
    check has to be here.
    """
    from membranebuilder import build_patch, load_lipid
    from membranebuilder.assemble import tile

    second = load_lipid(popc_path, name="POPE")
    third = load_lipid(popc_path, name="POPG")
    patch, report = build_patch(
        [popc, second, third], [3.0, 5.0, 2.0],
        box_x=50.0, box_y=50.0, area_per_lipid=90.0, seed=1,
    )

    def blocks(structure):
        out = []
        for name in structure.resname[structure.residue_start]:
            if not out or out[-1][0] != name:
                out.append([name, 1])
            else:
                out[-1][1] += 1
        return out

    assert blocks(patch) == [[name, report.counts[name]] for name in sorted(report.counts)]

    # Tiling repeats that order once per copy, which is what the topology of a
    # tiled system has to say: the species block, repeated, not one long run.
    copies = blocks(tile(patch, 2, 2))
    assert len(copies) == 4 * len(report.counts)
    assert copies[:3] == copies[3:6] == copies[6:9] == copies[9:]
