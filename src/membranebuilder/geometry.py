"""Rigid motions and the handedness test.

Every operation this package applies to a molecule is a proper rotation or a
translation.  A reflection, which is what the published MembraneBuilder used to
turn a lipid over for the lower leaflet, has determinant -1 and so exchanges
the two mirror images of every stereocenter: glycerol C2 in a phospholipid, all
eight centers of cholesterol, the alpha carbon of every amino acid.  The force
field does not put them back.  `assert_proper` is called wherever a matrix
reaches a molecule, so the mistake cannot be made again without a test failing.
"""

from __future__ import annotations

import numpy as np

TOL = 1e-9


def assert_proper(matrix: np.ndarray) -> np.ndarray:
    """Raise unless the matrix is a rotation: orthogonal with determinant +1."""
    matrix = np.asarray(matrix, dtype=float)
    if matrix.shape != (3, 3):
        raise ValueError(f"expected a 3x3 matrix, got {matrix.shape}")
    if not np.allclose(matrix @ matrix.T, np.eye(3), atol=1e-8):
        raise ValueError("matrix is not orthogonal, so it is not a rigid motion")
    det = float(np.linalg.det(matrix))
    if abs(det - 1.0) > 1e-8:
        raise ValueError(
            f"matrix has determinant {det:+.6f}; a determinant of -1 is a reflection, "
            "which turns every molecule into its mirror image"
        )
    return matrix


def rotation_about_z(angle: float) -> np.ndarray:
    c, s = np.cos(angle), np.sin(angle)
    return assert_proper(np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]))


def rotation_about_x(angle: float) -> np.ndarray:
    c, s = np.cos(angle), np.sin(angle)
    return assert_proper(np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]]))


def upside_down() -> np.ndarray:
    """Turn a molecule over: a 180 degree rotation about x, (x, y, z) -> (x, -y, -z).

    This is the operation that makes the lower leaflet from the upper one.  It
    points the tail the other way and keeps the handedness of every center.
    """
    return assert_proper(np.diag([1.0, -1.0, -1.0]))


def rotation_from_vectors(source: np.ndarray, target: np.ndarray) -> np.ndarray:
    """The shortest rotation carrying `source` onto `target`.

    Both are normalized first.  Antiparallel vectors get a 180 degree rotation
    about any perpendicular axis, which is still a rotation.
    """
    a = np.asarray(source, dtype=float)
    b = np.asarray(target, dtype=float)
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    if np.linalg.norm(v) < TOL:
        if c > 0:
            return np.eye(3)
        # Antiparallel: rotate by pi about any axis perpendicular to a.
        axis = np.array([1.0, 0.0, 0.0])
        if abs(a[0]) > 0.9:
            axis = np.array([0.0, 1.0, 0.0])
        axis = np.cross(a, axis)
        axis /= np.linalg.norm(axis)
        outer = np.outer(axis, axis)
        return assert_proper(2.0 * outer - np.eye(3))
    kmat = np.array([[0.0, -v[2], v[1]], [v[2], 0.0, -v[0]], [-v[1], v[0], 0.0]])
    matrix = np.eye(3) + kmat + kmat @ kmat * (1.0 / (1.0 + c))
    # Re-orthogonalize to kill round-off before the check.
    u, _, vt = np.linalg.svd(matrix)
    matrix = u @ vt
    if np.linalg.det(matrix) < 0:
        u[:, -1] *= -1.0
        matrix = u @ vt
    return assert_proper(matrix)


def apply(matrix: np.ndarray, coord: np.ndarray) -> np.ndarray:
    """Rotate coordinates about the origin."""
    return np.asarray(coord, dtype=float) @ assert_proper(matrix).T


def principal_axis(coord: np.ndarray) -> np.ndarray:
    """The direction of largest spread, as a unit vector.

    For a lipid this is the head-to-tail direction.  The sign is arbitrary and
    is fixed elsewhere by where the headgroup sits.
    """
    coord = np.asarray(coord, dtype=float)
    centered = coord - coord.mean(axis=0)
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    axis = vt[0]
    return axis / np.linalg.norm(axis)


def signed_volume(a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray) -> np.ndarray:
    """The signed volume of the tetrahedron (a, b, c, d), per row.

    Its sign is the handedness of the center at `a` with substituents b, c, d.
    A rotation leaves the sign alone; a reflection flips it.  This is the test
    used to check that a leaflet is made of real lipids and not their mirror
    images.
    """
    a, b, c, d = (np.atleast_2d(np.asarray(x, dtype=float)) for x in (a, b, c, d))
    return np.einsum("ij,ij->i", np.cross(b - a, c - a), d - a)
