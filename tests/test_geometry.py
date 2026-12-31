"""The guard against reflections, which is the defect this package exists to avoid."""

import numpy as np
import pytest

from membranebuilder import geometry


def test_reflection_is_refused():
    reflection = np.diag([1.0, 1.0, -1.0])
    with pytest.raises(ValueError, match="determinant"):
        geometry.assert_proper(reflection)


def test_upside_down_is_a_rotation():
    matrix = geometry.upside_down()
    assert np.isclose(np.linalg.det(matrix), 1.0)
    # It really does turn a molecule over.
    assert np.allclose(matrix @ np.array([0.0, 0.0, 1.0]), [0.0, 0.0, -1.0])


def test_upside_down_keeps_handedness():
    rng = np.random.default_rng(0)
    quad = rng.normal(size=(4, 3))
    before = geometry.signed_volume(*quad)[0]
    after = geometry.signed_volume(*(quad @ geometry.upside_down().T))[0]
    assert np.sign(before) == np.sign(after)
    assert np.isclose(before, after)


def test_reflection_would_have_flipped_handedness():
    """The old operation, z -> -z, for comparison: the sign changes."""
    rng = np.random.default_rng(1)
    quad = rng.normal(size=(4, 3))
    mirrored = quad * np.array([1.0, 1.0, -1.0])
    assert np.sign(geometry.signed_volume(*quad)[0]) != np.sign(geometry.signed_volume(*mirrored)[0])


@pytest.mark.parametrize("seed", range(5))
def test_rotation_from_vectors_is_proper_and_lands_on_target(seed):
    rng = np.random.default_rng(seed)
    a, b = rng.normal(size=3), rng.normal(size=3)
    matrix = geometry.rotation_from_vectors(a, b)
    geometry.assert_proper(matrix)
    landed = matrix @ (a / np.linalg.norm(a))
    assert np.allclose(landed, b / np.linalg.norm(b), atol=1e-8)


def test_rotation_from_antiparallel_vectors():
    matrix = geometry.rotation_from_vectors([0, 0, 1], [0, 0, -1])
    geometry.assert_proper(matrix)
    assert np.allclose(matrix @ np.array([0.0, 0.0, 1.0]), [0.0, 0.0, -1.0])
