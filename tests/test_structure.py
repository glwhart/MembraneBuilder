"""Fixed-column files that stay readable at the sizes this package is for."""

import numpy as np

from membranebuilder.structure import Structure, read_pdb, write_gro, write_pdb


def _many_residues(n_residues: int, atoms_per_residue: int = 3) -> Structure:
    n = n_residues * atoms_per_residue
    rng = np.random.default_rng(0)
    coord = rng.uniform(-400.0, 400.0, size=(n, 3))
    resid = np.repeat(np.arange(1, n_residues + 1), atoms_per_residue)
    return Structure(
        coord=coord,
        name=np.asarray(["C1", "C2", "C3"] * n_residues, dtype=object),
        resname=np.asarray(["POPC"] * n, dtype=object),
        chain=np.asarray(["U"] * n, dtype=object),
        resid=resid.astype(np.int64),
        icode=np.asarray([""] * n, dtype=object),
        element=np.asarray(["C"] * n, dtype=object),
        record=np.asarray(["ATOM"] * n, dtype=object),
        box=np.array([900.0, 900.0, 200.0]),
    )


def test_columns_hold_past_ten_thousand_residues(tmp_path):
    """The defect that put 66% of a large membrane's atoms in the wrong place.

    A residue number of five digits does not fit the four columns the format
    gives it, and anything written after it moves right.  Here the file is read
    back strictly by column, which is how GROMACS reads it.
    """
    built = _many_residues(40_000)
    path = tmp_path / "big.pdb"
    write_pdb(path, built)

    with open(path) as handle:
        lines = [line for line in handle if line.startswith("ATOM")]
    assert len(lines) == len(built)
    for line in lines:
        assert len(line.rstrip("\n")) >= 78, "a record is too short, so a field has moved"

    back = read_pdb(path)
    assert np.allclose(back.coord, built.coord, atol=5e-4)
    assert back.n_residues == built.n_residues


def test_residue_numbers_wrap_but_residues_stay_separate(tmp_path):
    built = _many_residues(25_000)
    path = tmp_path / "wrap.pdb"
    write_pdb(path, built)
    back = read_pdb(path)
    # Numbers wrap at 10000, so they repeat; the residues must not merge.
    assert back.n_residues == 25_000
    assert back.resid.max() <= 9999


def test_four_letter_residue_name_survives_a_round_trip(tmp_path, popc_path):
    original = read_pdb(popc_path)
    assert set(original.resname) == {"POPC"}
    path = tmp_path / "popc.pdb"
    write_pdb(path, original)
    back = read_pdb(path)
    assert set(back.resname) == {"POPC"}
    assert np.allclose(back.coord, original.coord, atol=5e-4)
    assert list(back.name) == list(original.name)
    assert list(back.element) == list(original.element)


def test_protein_keeps_its_residues_and_gets_distinct_serials(tmp_path, kcsa_path):
    """Every atom of a protein used to be written with the same two numbers."""
    protein = read_pdb(kcsa_path)
    path = tmp_path / "kcsa.pdb"
    write_pdb(path, protein)

    with open(path) as handle:
        serials = [line[6:11] for line in handle if line.startswith("ATOM")]
    assert len(set(serials)) == len(serials), "atom serials repeat"

    back = read_pdb(path)
    assert back.n_residues == protein.n_residues
    assert len(back) == len(protein)


def test_gro_round_trip_is_in_nanometers(tmp_path):
    built = _many_residues(10)
    built.coord[:] = np.arange(90).reshape(30, 3)
    path = tmp_path / "x.gro"
    write_gro(path, built)
    lines = path.read_text().splitlines()
    assert int(lines[1]) == len(built)
    assert abs(float(lines[2][20:28]) - 0.0) < 1e-6
    assert abs(float(lines[2][28:36]) - 0.1) < 1e-6
