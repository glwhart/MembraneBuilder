from pathlib import Path

import pytest

DATA = Path(__file__).parent / "data"


@pytest.fixture(scope="session")
def popc_path():
    return DATA / "POPC.pdb"


@pytest.fixture(scope="session")
def kcsa_path():
    return DATA / "1bl8.pdb"


@pytest.fixture(scope="session")
def popc(popc_path):
    from membranebuilder import load_lipid

    return load_lipid(popc_path)


@pytest.fixture(scope="session")
def small_patch(popc):
    """One patch, built once and shared: building it is the slow step."""
    from membranebuilder import build_patch

    return build_patch([popc], [1.0], box_x=55.0, box_y=55.0, area_per_lipid=80.0, seed=3)
