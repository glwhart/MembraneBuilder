"""What the run directory has to contain before it is worth a cluster queue."""

import re

import numpy as np
import pytest

from membranebuilder import relax
from membranebuilder.lipid import load_lipid
from membranebuilder.patch import build_patch

POPC = "tests/data/POPC.pdb"


def _patch(tmp_path, templates, ratios):
    loaded = [load_lipid(p) for p in templates]
    built, report = build_patch(
        loaded, ratios, box_x=40.0, box_y=40.0, area_per_lipid=95.0, seed=3
    )
    return built, report


def test_run_script_has_no_unfilled_placeholders(tmp_path):
    built, report = _patch(tmp_path, [POPC], [1.0])
    directory = relax.prepare_relaxation(
        tmp_path / "run", built, report.counts,
        area_now=report.area_per_lipid, templates={"POPC": POPC},
    )
    script = (directory / "run.sh").read_text()
    # A placeholder that survived formatting would reach the shell as a literal
    # brace and the stage would fail hours into the job.
    leftovers = re.findall(r"(?<![$\w]){[a-z_]+}", script)
    assert leftovers == [], leftovers


def test_every_species_gets_a_template_and_a_topology(tmp_path):
    """A mixture must not quietly build the topology of only its first lipid."""
    built, report = _patch(tmp_path, [POPC], [1.0])
    # Rename half the lipids so the patch has two species, which is what a
    # bacterial inner membrane needs, without a second template file in tests.
    resnames = built.resname.copy()
    residues = np.unique(built.residue_index)
    for r in residues[::2]:
        resnames[built.residue_index == r] = "POPE"
    built = built.__class__(**{**built.__dict__, "resname": resnames})
    counts = {"POPC": int(len(residues) - len(residues[::2])), "POPE": int(len(residues[::2]))}

    directory = relax.prepare_relaxation(
        tmp_path / "mix", built, counts,
        area_now=report.area_per_lipid,
        templates={"POPC": POPC, "POPE": POPC},
    )
    assert (directory / "POPC_template.pdb").exists()
    assert (directory / "POPE_template.pdb").exists()
    script = (directory / "run.sh").read_text()
    assert "for lip in POPC POPE" in script
    # strip-core-water has to know about both, or it would treat one as solvent.
    assert "--lipids POPC POPE" in script


def test_a_missing_template_is_refused(tmp_path):
    built, report = _patch(tmp_path, [POPC], [1.0])
    with pytest.raises(ValueError, match="POPE"):
        relax.prepare_relaxation(
            tmp_path / "bad", built, {"POPC": 10, "POPE": 10},
            area_now=report.area_per_lipid, templates={"POPC": POPC},
        )


def test_thermostat_groups_cover_ions(tmp_path):
    """Naming the lipid instead would leave counterions in no group at all."""
    built, report = _patch(tmp_path, [POPC], [1.0])
    directory = relax.prepare_relaxation(
        tmp_path / "ions", built, report.counts,
        area_now=report.area_per_lipid, templates={"POPC": POPC},
    )
    npt = (directory / "npt.mdp").read_text()
    assert "MEMB SOLV" in npt
    script = (directory / "run.sh").read_text()
    assert "genion" in script
    assert '"SOLV" resname SOL POT CLA SOD' in script


def test_patch_command_writes_a_relaxation_directory_that_can_run(popc_path, tmp_path):
    """`patch --prepare-relaxation` has to leave behind everything run.sh reads.

    The run script builds the topology by handing pdb2gmx one copy of each
    species, so a directory without those templates stops at the first step.
    """
    from membranebuilder.cli import main

    directory = tmp_path / "relaxation"
    assert main([
        "patch", "--lipid", str(popc_path), "--ratio", "1",
        "--box", "45", "--area", "80",
        "--prepare-relaxation", str(directory),
        "-o", str(tmp_path / "made" / "patch.pdb"),
    ]) == 0

    for name in ("run.sh", "patch.gro", "POPC_template.pdb", "stages.txt", "npt.mdp"):
        assert (directory / name).is_file(), f"{name} is missing from the run directory"
    assert (tmp_path / "made" / "patch.pdb").is_file()

    run = (directory / "run.sh").read_text()
    for name in sorted(p.name for p in directory.glob("*_template.pdb")):
        species = name.removesuffix("_template.pdb")
        assert species in run
