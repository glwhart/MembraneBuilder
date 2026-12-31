"""The handoff to GROMACS for the finished system.

What is checked here is the one thing that cannot be checked by looking: that
the molecule list and the coordinate file describe the same molecules in the
same order.  grompp pairs them by position alone, so a disagreement is not an
error anyone sees, it is a membrane made of the wrong lipids.
"""

from pathlib import Path

import numpy as np
import pytest

from membranebuilder import assemble, structure as sm
from membranebuilder.topology import molecule_runs, read_molecule_list, total_residues


@pytest.fixture
def two_species(popc, popc_path):
    from membranebuilder import build_patch, load_lipid

    second = load_lipid(popc_path, name="POPE")
    return build_patch(
        [popc, second], [1.0, 1.0], box_x=45.0, box_y=45.0, area_per_lipid=90.0, seed=2
    )


def test_the_molecule_list_counts_the_residues_that_are_there(two_species):
    """Every residue of the membrane is in the list exactly once."""
    patch, _ = two_species
    _, membrane, _, report = assemble.build_parts(patch, size_x=95.0, size_y=95.0)
    runs = molecule_runs(membrane)
    assert total_residues(runs) == membrane.n_residues == report.n_lipids


def test_carving_splits_a_run_rather_than_losing_count(two_species, kcsa_path):
    """A hole in the middle of a species block breaks it into two runs.

    This is why the list is read off the structure rather than written as one
    block per species per copy: removing lipids for the protein leaves blocks
    that no longer match the patch's own.
    """
    patch, _ = two_species
    _, membrane, _, report = assemble.build_parts(
        patch, size_x=95.0, size_y=95.0, protein_path=str(kcsa_path)
    )
    runs = molecule_runs(membrane)
    assert report.n_lipids_removed > 0
    assert total_residues(runs) == membrane.n_residues

    # An uncarved tiling would repeat the patch's own counts, copy after copy.
    # The hole takes lipids out of the middle of those blocks, so at least one
    # run is shorter, and a list written as one block per species per copy would
    # be describing a membrane that is not the one in the file.
    patch_counts = {name: count for name, count in molecule_runs(patch)}
    assert any(count != patch_counts[name] for name, count in runs)


def test_the_patch_s_water_does_not_come_along(popc, popc_path, tmp_path):
    """Tiling a relaxed patch leaves its water behind unless asked otherwise."""
    from membranebuilder import build_patch

    patch, _ = build_patch([popc], [1.0], box_x=45.0, box_y=45.0, area_per_lipid=90.0, seed=3)
    water = sm.Structure(
        coord=np.array([[1.0, 1.0, 1.0], [1.2, 1.0, 1.0], [0.8, 1.0, 1.0]]),
        name=np.array(["OW", "HW1", "HW2"], dtype=object),
        resname=np.array(["SOL"] * 3, dtype=object),
        chain=np.array(["W"] * 3, dtype=object),
        resid=np.array([9999, 9999, 9999]),
        icode=np.array([" "] * 3, dtype=object),
        element=np.array(["O", "H", "H"], dtype=object),
        record=np.array(["ATOM"] * 3, dtype=object),
    )
    wet = sm.concatenate([patch, water], box=patch.box)

    _, dry_membrane, _, _ = assemble.build_parts(wet, size_x=45.0, size_y=45.0)
    assert "SOL" not in set(dry_membrane.resname)

    _, wet_membrane, _, _ = assemble.build_parts(wet, size_x=45.0, size_y=45.0, keep_solvent=True)
    assert "SOL" in set(wet_membrane.resname)


def test_prepare_production_writes_a_directory_that_agrees_with_itself(
    two_species, kcsa_path, tmp_path
):
    """The files written describe one system, not two that nearly match."""
    from membranebuilder import production

    patch, _ = two_species
    protein, membrane, _, _ = assemble.build_parts(
        patch, size_x=95.0, size_y=95.0, protein_path=str(kcsa_path)
    )

    relaxation = tmp_path / "relax"
    relaxation.mkdir()
    for name in ("POPC", "POPE"):
        (relaxation / f"{name}.itp").write_text(f"[ moleculetype ]\n{name}  3\n")

    out = production.prepare_production(
        tmp_path / "run", membrane, protein, relaxation=relaxation
    )

    for wanted in ("membrane.gro", "membrane_molecules.txt", "run.sh",
                   "write_system_top.py", "minimize.mdp", "nvt.mdp", "npt.mdp",
                   "protein.pdb", "lipids/POPC.itp", "lipids/POPE.itp"):
        assert (out / wanted).exists(), wanted

    written = sm.read(out / "membrane.gro")
    runs = read_molecule_list(out / "membrane_molecules.txt")
    assert total_residues(runs) == written.n_residues
    assert runs == molecule_runs(written)

    # The protein is restrained while the membrane packs around it, and let go
    # only for the last run.
    assert "-DPOSRES" in (out / "nvt.mdp").read_text()
    assert "-DPOSRES" not in (out / "npt.mdp").read_text()


def test_a_missing_lipid_topology_is_refused_rather_than_guessed(two_species, tmp_path):
    from membranebuilder import production

    patch, _ = two_species
    _, membrane, _, _ = assemble.build_parts(patch, size_x=45.0, size_y=45.0)
    empty = tmp_path / "nothing"
    empty.mkdir()
    with pytest.raises(ValueError, match="no topology for"):
        production.prepare_production(tmp_path / "run", membrane, None, relaxation=empty)


def test_merge_keeps_the_order_and_takes_the_box_from_the_membrane(
    two_species, kcsa_path, tmp_path
):
    from membranebuilder.cli import main

    patch, _ = two_species
    protein, membrane, box, _ = assemble.build_parts(
        patch, size_x=95.0, size_y=95.0, protein_path=str(kcsa_path)
    )
    sm.write(tmp_path / "protein.pdb", protein)
    sm.write(tmp_path / "membrane.gro", membrane)
    out = tmp_path / "system.gro"
    assert main(["merge", str(tmp_path / "protein.pdb"), str(tmp_path / "membrane.gro"),
                 "-o", str(out)]) == 0

    joined = sm.read(out)
    assert len(joined) == len(protein) + len(membrane)
    assert joined.resname[0] == protein.resname[0]
    assert joined.resname[-1] == membrane.resname[-1]
    assert np.allclose(joined.box, box, atol=0.02)


def test_a_membrane_with_no_protein_gets_a_script_that_can_run(two_species, tmp_path):
    """build without --protein used to write a run.sh that gave pdb2gmx a file
    that was never written, so it stopped at its first line."""
    from membranebuilder import production

    patch, _ = two_species
    _, membrane, _, _ = assemble.build_parts(patch, size_x=45.0, size_y=45.0)

    relaxation = tmp_path / "relax"
    relaxation.mkdir()
    for name in ("POPC", "POPE"):
        (relaxation / f"{name}.itp").write_text(f"[ moleculetype ]\n{name}  3\n")

    out = production.prepare_production(
        tmp_path / "run", membrane, None, relaxation=relaxation
    )

    script = (out / "run.sh").read_text()
    assert not (out / "protein.pdb").exists()
    assert "$GMX pdb2gmx" not in script
    assert "protein.pdb" not in script
    assert "protein_h.gro" not in script

    # The topology the protein would have brought is written instead, with the
    # [ system ] section write_system_top.py looks for and an empty molecule
    # list for it to append to.
    assert "[ system ]" in script and "[ molecules ]" in script
    assert "forcefield.itp" in script and "ions.itp" in script

    # Nothing to hold still, so no restrained stages and no restrained mdp.
    assert not (out / "npt_posres.mdp").exists()
    assert "-DPOSRES" not in (out / "nvt.mdp").read_text()
    assert "npt_posres" not in script


def test_restrained_pressure_coupling_scales_its_reference_coordinates(
    two_species, kcsa_path, tmp_path
):
    """Absolute position restraints under a barostat collapse the box unless the
    reference coordinates scale with it.  We watched that happen on a 5.3 M-atom
    system: grompp warns, and -maxwarn swallows the warning."""
    from membranebuilder import production

    patch, _ = two_species
    protein, membrane, _, _ = assemble.build_parts(
        patch, size_x=95.0, size_y=95.0, protein_path=str(kcsa_path)
    )
    relaxation = tmp_path / "relax"
    relaxation.mkdir()
    for name in ("POPC", "POPE"):
        (relaxation / f"{name}.itp").write_text(f"[ moleculetype ]\n{name}  3\n")

    out = production.prepare_production(
        tmp_path / "run", membrane, protein, relaxation=relaxation
    )

    posres = (out / "npt_posres.mdp").read_text()
    assert "-DPOSRES" in posres
    assert "refcoord-scaling" in posres

    # The free run has nothing restrained, so the setting would mean nothing.
    assert "refcoord-scaling" not in (out / "npt.mdp").read_text()
