"""The command line, which is the only part of the program most users touch.

Every other test file calls the library directly.  These go through
``main(argv)`` instead, because an argument that is parsed into the wrong
keyword, or an error that escapes as a traceback rather than a message, is
invisible to the library tests and is the first thing a new user meets.
"""

import re

import numpy as np
import pytest

from membranebuilder import read, write
from membranebuilder.cli import main


def _patch_file(small_patch, path):
    """Write the patch out and give back its path, as a string for argv.

    The fixture hands back the structure and the report it was built with.
    """
    structure, _ = small_patch
    write(path, structure)
    return str(path)


def _atom_lines(path):
    with open(path) as handle:
        return [line for line in handle
                if line.startswith("ATOM") or line.startswith("HETATM")]


# -- the argument parser itself -------------------------------------------------


def test_no_command_is_refused():
    """Running the program with no subcommand stops rather than doing nothing."""
    with pytest.raises(SystemExit):
        main([])


def test_an_unknown_command_is_refused():
    with pytest.raises(SystemExit):
        main(["tile-everything"])


def test_patch_wants_one_ratio_for_each_lipid(popc_path):
    """Two lipids and one ratio is the easiest mixture mistake to make."""
    with pytest.raises(SystemExit) as stopped:
        main(["patch", "--lipid", str(popc_path), "--lipid", str(popc_path),
              "--ratio", "1.0", "-o", "unused.pdb"])
    assert "one --ratio for each --lipid" in str(stopped.value)


# -- build ----------------------------------------------------------------------


def test_build_refuses_a_patch_with_no_box(tmp_path, small_patch):
    """A PDB with no CRYST1 record cannot be tiled, and the message says so."""
    stripped = tmp_path / "nobox.pdb"
    write(stripped, small_patch[0])
    text = "".join(line for line in open(stripped) if not line.startswith("CRYST1"))
    stripped.write_text(text)

    with pytest.raises(SystemExit) as stopped:
        main(["build", str(stripped), "--size", "120", "-o", str(tmp_path / "out.pdb")])
    assert "periodic box" in str(stopped.value)


def test_build_refuses_a_size_of_zero(tmp_path, small_patch):
    patch = _patch_file(small_patch, tmp_path / "patch.pdb")
    with pytest.raises(ValueError, match="positive"):
        main(["build", patch, "--size", "0", "-o", str(tmp_path / "out.pdb")])


def test_build_writes_as_many_atoms_as_it_reports(tmp_path, small_patch, capsys):
    """The count in the report and the count in the file have to agree.

    This is the check the thousand-structure sweep makes on every build.  It
    belongs in the suite as well, because a mismatch means the report is
    describing a structure that was not written.
    """
    patch = _patch_file(small_patch, tmp_path / "patch.pdb")
    out = tmp_path / "system.pdb"
    assert main(["build", patch, "--size", "150", "-o", str(out)]) == 0

    reported = re.search(r"(\d+) atoms", capsys.readouterr().out)
    assert reported, "the build printed no atom count"
    assert int(reported.group(1)) == len(_atom_lines(out))


def test_build_gives_the_membrane_a_box_at_least_the_size_asked_for(tmp_path, small_patch):
    """A membrane is a whole number of patches, so it rounds up and never down."""
    patch = _patch_file(small_patch, tmp_path / "patch.pdb")
    out = tmp_path / "system.pdb"
    main(["build", patch, "--size", "150", "-o", str(out)])

    built = read(out)
    assert built.box is not None
    assert built.box[0] >= 150.0 and built.box[1] >= 150.0


def test_build_refuses_a_membrane_height_the_protein_does_not_reach(
        tmp_path, small_patch, kcsa_path):
    """Putting the midplane 500 A from the protein has to stop the build.

    This is the guard the neighbor search used to defeat.  While the search
    wrapped in z, a protein this far away came back around and looked as
    though it were sitting on the membrane, so lipids were carved for a
    protein that is not there.  Reaching the guard through the command line
    is what a user asking for the wrong height would do.
    """
    patch = _patch_file(small_patch, tmp_path / "patch.pdb")
    with pytest.raises(ValueError, match="not in it and not on it"):
        main(["build", patch, "--size", "150", "--protein", str(kcsa_path),
              "--membrane-at", "500", "-o", str(tmp_path / "out.pdb")])


def test_build_puts_the_protein_in_the_file(tmp_path, small_patch, kcsa_path):
    """With a protein, the system holds the protein's atoms as well as the lipids."""
    patch = _patch_file(small_patch, tmp_path / "patch.pdb")
    out = tmp_path / "system.pdb"
    main(["build", patch, "--size", "150", "--protein", str(kcsa_path), "-o", str(out)])

    built = read(out)
    assert "KCSA" not in set(built.resname)  # the protein keeps its own residue names
    assert (built.resname == "POPC").sum() > 0
    assert len(built) > len(read(kcsa_path))


# -- merge ----------------------------------------------------------------------


def test_merge_keeps_the_order_it_was_given(tmp_path, small_patch, kcsa_path):
    """grompp pairs coordinates with the topology by position, so order is the point."""
    patch = _patch_file(small_patch, tmp_path / "patch.pdb")
    out = tmp_path / "joined.pdb"
    assert main(["merge", str(kcsa_path), patch, "-o", str(out)]) == 0

    joined = read(out)
    protein = read(kcsa_path)
    assert len(joined) == len(protein) + len(small_patch[0])
    assert np.allclose(joined.coord[:len(protein)], protein.coord)


def test_merge_refuses_when_nothing_has_a_box(tmp_path, kcsa_path):
    """The box comes from one of the inputs; with none there is no system."""
    with pytest.raises(SystemExit) as stopped:
        main(["merge", str(kcsa_path), "-o", str(tmp_path / "joined.pdb")])
    assert "periodic box" in str(stopped.value)


# -- the smaller commands -------------------------------------------------------


def test_shrink_reduces_the_area(tmp_path, small_patch, capsys):
    patch = _patch_file(small_patch, tmp_path / "patch.pdb")
    out = tmp_path / "small.pdb"
    assert main(["shrink", patch, "--factor", "0.9", "-o", str(out)]) == 0

    before, after = read(patch), read(out)
    assert after.box[0] < before.box[0]
    assert len(after) == len(before)


def test_stages_prints_factors_between_two_areas(capsys):
    assert main(["stages", "--from", "80", "--to", "66"]) == 0
    printed = capsys.readouterr().out
    assert printed.strip(), "stages printed nothing"
    factors = [float(v) for v in re.findall(r"0\.\d+", printed)]
    assert factors and all(0.0 < f < 1.0 for f in factors)
