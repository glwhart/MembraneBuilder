"""Files that are valid PDB and that a reader going by columns gets wrong.

A build that crashes is a build the user fixes.  The one to be afraid of is a
build that finishes, writes a structure, and is wrong, because nothing
downstream will say so: GROMACS will minimize whatever it is given.  The cases
here all have that shape.  Their frequencies are from a sweep of 1,000
structures drawn at random from the OPM database, and they are not rare:
163 of the 1,000 carry alternate locations and three are ensembles.
"""

import gzip

import numpy as np
import pytest

from membranebuilder.structure import read, read_gro, read_pdb, write_gro, write_pdb


def _atom(serial, name, resname, chain, resseq, xyz, *, altloc=" ", icode=" ", element=None):
    element = (element or name.strip()[0]).rjust(2)
    x, y, z = xyz
    return (
        f"ATOM  {serial:5d} {name:<4s}{altloc}{resname:>3s} {chain}{resseq:4d}{icode}   "
        f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00          {element}\n"
    )


def test_an_atom_modeled_twice_is_read_once(tmp_path):
    """Alternate locations, in 163 of 1,000 structures from the OPM database.

    Where a side chain was modeled in two positions the file carries both, one
    marked A and one marked B, and they sit about a bond length apart.  Reading
    both gives a protein with two copies of part of itself, and the carve then
    cuts the membrane around atoms that are not there.
    """
    path = tmp_path / "altloc.pdb"
    path.write_text(
        _atom(1, "N", "SER", "A", 1, (0.0, 0.0, 0.0))
        + _atom(2, "CA", "SER", "A", 1, (1.5, 0.0, 0.0))
        + _atom(3, "CB", "SER", "A", 1, (2.0, 1.4, 0.0), altloc="A")
        + _atom(4, "CB", "SER", "A", 1, (2.0, -1.4, 0.0), altloc="B")
        + _atom(5, "OG", "SER", "A", 1, (3.3, 1.6, 0.0), altloc="A")
        + _atom(6, "OG", "SER", "A", 1, (3.3, -1.6, 0.0), altloc="B")
    )
    s = read_pdb(path)
    assert len(s) == 4, "both alternate locations were kept"
    assert list(s.name) == ["N", "CA", "CB", "OG"]
    assert s.coord[2][1] == pytest.approx(1.4), "the second letter won, not the first"
    assert s.n_residues == 1


def test_alternate_locations_do_not_merge_two_residues(tmp_path):
    """The same atom name in the next residue is a different atom."""
    path = tmp_path / "two.pdb"
    path.write_text(
        _atom(1, "CB", "SER", "A", 1, (0.0, 0.0, 0.0), altloc="A")
        + _atom(2, "CB", "SER", "A", 1, (0.5, 0.0, 0.0), altloc="B")
        + _atom(3, "CB", "SER", "A", 2, (4.0, 0.0, 0.0), altloc="A")
        + _atom(4, "CB", "SER", "B", 1, (8.0, 0.0, 0.0), altloc="A")
    )
    s = read_pdb(path)
    assert len(s) == 3
    assert s.n_residues == 3


def test_only_the_first_model_of_an_ensemble_is_read(tmp_path):
    """Three of 1,000 OPM entries are ensembles, one of them of 32 models.

    Every model holds the whole structure, so reading them all gives 32
    superimposed copies.  Nothing downstream can tell them apart from a real
    assembly.
    """
    one = _atom(1, "N", "ALA", "A", 1, (0.0, 0.0, 0.0)) + _atom(2, "CA", "ALA", "A", 1, (1.5, 0.0, 0.0))
    text = "".join(f"MODEL     {k:4d}\n{one}ENDMDL\n" for k in range(1, 21))
    path = tmp_path / "nmr.pdb"
    path.write_text(text)
    s = read_pdb(path)
    assert len(s) == 2, "every model was read, not just the first"


def test_a_single_model_wrapped_in_model_records_is_read(tmp_path):
    """A crystal structure may carry MODEL 1 and ENDMDL around its one model."""
    path = tmp_path / "one.pdb"
    path.write_text(
        "MODEL        1\n"
        + _atom(1, "N", "ALA", "A", 1, (0.0, 0.0, 0.0))
        + _atom(2, "CA", "ALA", "A", 1, (1.5, 0.0, 0.0))
        + "ENDMDL\nEND\n"
    )
    assert len(read_pdb(path)) == 2


def test_a_cell_that_is_not_a_box_leaves_the_box_unset(tmp_path):
    """244 of the 1,000 OPM entries have a cell that is not rectangular.

    Taking a, b and c and dropping the angles turns a hexagonal cell into a
    rectangle of the wrong shape, and tiling it would leave a gap or an
    overlap along one edge.  Leaving the box unset stops the build instead.
    """
    body = _atom(1, "N", "ALA", "A", 1, (0.0, 0.0, 0.0))
    rect = tmp_path / "rect.pdb"
    rect.write_text("CRYST1   50.000   60.000   70.000  90.00  90.00  90.00 P 1\n" + body)
    assert read_pdb(rect).box == pytest.approx([50.0, 60.0, 70.0])

    hexa = tmp_path / "hex.pdb"
    hexa.write_text("CRYST1   50.000   50.000   70.000  90.00  90.00 120.00 P 1\n" + body)
    assert read_pdb(hexa).box is None


def test_a_triclinic_gro_box_is_refused(tmp_path):
    """A .gro box line carries nine numbers when the box is not rectangular.

    The first three are the diagonal.  Reading only those turns the patch into
    a rectangle it was not relaxed in, and the area per lipid the relaxation
    found is lost.
    """
    path = tmp_path / "tric.gro"
    path.write_text(
        "patch\n    1\n"
        "    1POPC    N    1   0.000   0.000   0.000\n"
        "   5.00000   5.00000   7.00000   0.00000   0.00000   1.20000   0.00000   0.00000   0.00000\n"
    )
    with pytest.raises(ValueError, match="triclinic"):
        read_gro(path)


def test_insertion_codes_keep_two_residues_apart(tmp_path):
    """Seven of the 1,000 have them, one with eight codes in a row.

    An antibody numbering scheme puts 100, 100A, 100B in one chain.  Residue
    boundaries come from a change in the number, so without the code three
    residues read as one and the carve would take all three out together.
    """
    path = tmp_path / "icode.pdb"
    path.write_text(
        _atom(1, "CA", "GLY", "A", 100, (0.0, 0.0, 0.0))
        + _atom(2, "CA", "GLY", "A", 100, (3.8, 0.0, 0.0), icode="A")
        + _atom(3, "CA", "GLY", "A", 100, (7.6, 0.0, 0.0), icode="B")
    )
    s = read_pdb(path)
    assert s.n_residues == 3
    assert list(s.icode) == ["", "A", "B"]


def test_a_residue_number_that_is_not_a_number_is_rebuilt(tmp_path):
    """Hybrid-36 and **** both put non-digits in the residue column.

    Past 9,999 residues the four columns overflow.  Depositors write ****, and
    some writers switch to hybrid-36 (A000 for 10,000).  Either way the number
    is unusable, so residues are counted off by the atom names repeating.
    """
    lines = []
    for k, tag in enumerate(("A000", "A001", "****")):
        for name in ("N", "CA", "C"):
            lines.append(
                f"ATOM  {k:5d} {name:<4s} ALA A{tag}    "
                f"{k * 4.0:8.3f}{0.0:8.3f}{0.0:8.3f}  1.00  0.00           {name[0]}\n"
            )
    path = tmp_path / "hy36.pdb"
    path.write_text("".join(lines))
    s = read_pdb(path)
    assert len(s) == 9
    assert s.n_residues == 3
    assert list(s.resid) == [1, 1, 1, 2, 2, 2, 3, 3, 3]


def test_a_file_with_no_element_columns_is_read(tmp_path):
    """46 of the 1,000 leave columns 77 and 78 blank.

    Hydrogens are found from the element, and everything that measures a
    distance works on the heavy atoms, so getting this wrong changes every
    clearance the build reports.
    """
    path = tmp_path / "noel.pdb"
    path.write_text(
        "ATOM      1  N   ALA A   1       0.000   0.000   0.000  1.00  0.00\n"
        "ATOM      2  CA  ALA A   1       1.500   0.000   0.000  1.00  0.00\n"
        "ATOM      3  HA  ALA A   1       1.900   0.900   0.000  1.00  0.00\n"
        "ATOM      4 CL    CL A   2       6.000   0.000   0.000  1.00  0.00\n"
    )
    s = read_pdb(path)
    assert list(s.element) == ["N", "C", "H", "CL"]
    assert list(s.heavy) == [True, True, False, True]


def test_carriage_returns_do_not_shift_the_columns(tmp_path):
    """A file written on Windows ends every line with \\r\\n."""
    body = _atom(1, "N", "ALA", "A", 1, (1.0, 2.0, 3.0)) + _atom(2, "CA", "ALA", "A", 1, (4.0, 5.0, 6.0))
    path = tmp_path / "crlf.pdb"
    path.write_bytes(body.replace("\n", "\r\n").encode())
    s = read_pdb(path)
    assert len(s) == 2
    assert s.coord[1] == pytest.approx([4.0, 5.0, 6.0])
    assert list(s.element) == ["N", "C"]


def test_a_gzipped_structure_reads_the_same_as_a_plain_one(tmp_path, kcsa_path):
    """The PDB and the OPM database both serve structures compressed."""
    plain = read(kcsa_path)
    packed = tmp_path / "1bl8.pdb.gz"
    with open(kcsa_path, "rb") as src, gzip.open(packed, "wb") as out:
        out.write(src.read())
    same = read(packed)
    assert len(same) == len(plain)
    assert same.coord == pytest.approx(plain.coord)
    assert list(same.element) == list(plain.element)


def test_a_gzipped_gro_reads_the_same_as_a_plain_one(tmp_path, small_patch):
    patch, _ = small_patch
    plain_path = tmp_path / "patch.gro"
    write_gro(plain_path, patch)
    packed = tmp_path / "patch.gro.gz"
    with open(plain_path, "rb") as src, gzip.open(packed, "wb") as out:
        out.write(src.read())
    same = read(packed)
    assert len(same) == len(patch)
    assert same.box == pytest.approx(patch.box)


def test_a_structure_survives_a_round_trip_through_both_formats(tmp_path, kcsa_path):
    """Reading what we write has to give back what we read."""
    first = read_pdb(kcsa_path)
    first.box = np.array([80.0, 80.0, 90.0])
    out = tmp_path / "again.pdb"
    write_pdb(out, first)
    second = read_pdb(out)
    assert len(second) == len(first)
    assert second.coord == pytest.approx(first.coord, abs=1e-3)
    assert second.n_residues == first.n_residues
    assert list(second.element) == list(first.element)
