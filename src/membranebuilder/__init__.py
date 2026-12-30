"""membranebuilder: build a large membrane from one relaxed patch.

The method has three steps.

1. Place a few hundred lipids in a small periodic patch, with more room than a
   membrane has, so that nothing starts on top of anything else.
2. Let that patch go under lateral pressure in a short GROMACS run.  It finds
   its own area per lipid, thickness and tail order.
3. Copy the relaxed patch as many times as the system needs, and cut a hole in
   it for the protein on the protein's atoms.

Steps 1 and 3 are this package.  Step 2 is a GROMACS run whose inputs this
package writes; it costs hours once per lipid composition, and every membrane
built from that patch inherits the result.
"""

from .analyze import MembraneReport, describe, handedness
from .compress import shrink, stages
from .assemble import (SystemReport, build_system, carve, midplane_of, phosphate_planes,
                       tile, tiles_for_size)
from .lipid import LipidTemplate, load_lipid
from .patch import PatchReport, build_patch, min_heavy_distance
from .relax import prepare_relaxation
from .structure import (Structure, concatenate, make_whole, read, read_gro, read_pdb, write,
                        write_gro, write_pdb)

__all__ = [
    "LipidTemplate",
    "MembraneReport",
    "PatchReport",
    "Structure",
    "SystemReport",
    "build_patch",
    "build_system",
    "carve",
    "concatenate",
    "describe",
    "handedness",
    "load_lipid",
    "midplane_of",
    "make_whole",
    "min_heavy_distance",
    "phosphate_planes",
    "prepare_relaxation",
    "read",
    "read_gro",
    "read_pdb",
    "shrink",
    "stages",
    "tile",
    "tiles_for_size",
    "write",
    "write_gro",
    "write_pdb",
]

__version__ = "0.1.0"
