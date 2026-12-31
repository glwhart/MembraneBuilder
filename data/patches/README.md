# Relaxed patches

Each file is one equilibrated bilayer patch, lipids only, with the box it reached written in
its `CRYST1` line. Tile one into a membrane of any size with

    membranebuilder build popc_180.pdb --size 400 -o membrane.pdb

The equilibration is the only expensive part of building a membrane this way, and it depends
on the composition and not on how large the membrane will be. These are the patches the
numbers in the paper came from, so a user who wants one of these compositions does not have to
run it again.

| file | lipids | box | area per lipid | closest heavy-atom pair |
|---|---|---|---|---|
| `popc_128.pdb` | 128 POPC | 64.68 Å | 65.4 Å² | 2.81 Å |
| `popc_180.pdb` | 180 POPC | 75.99 Å | 64.2 Å² | 2.60 Å |
| `popc_264.pdb` | 264 POPC | 93.00 Å | 65.5 Å² | 2.69 Å |
| `pope_popg_3to1_180.pdb` | 136 POPE, 44 POPG | 72.72 Å | 58.8 Å² | 2.53 Å |
| `popc_chol_7to3_214.pdb` | 151 POPC, 63 cholesterol | 73.50 Å | 50.5 Å² | 2.62 Å |

All five are CHARMM36 (the July 2022 port), equilibrated at 303.15 K with semiisotropic
pressure coupling, the run that sets the area per lipid. Scattering puts POPC at
64.3 ± 1.3 Å² at that temperature, which all three POPC patches reproduce. The POPE:POPG area
in the table is the last frame; the time average over the run is 56.2 ± 1.2 Å², against a
published CHARMM36 value of 57.1 ± 0.6 Å².

The area in the cholesterol row is the box area divided by half the molecules, counting
cholesterol as a molecule, which is the convention a mixed bilayer is usually quoted in. At
29 mol% cholesterol it comes out at 50.5 Å², well below the 64 Å² of POPC alone, which is the
condensing effect cholesterol is known for. That patch is the one to use for a eukaryotic
plasma membrane, and it is also the one that shows the method does not assume a single lipid:
cholesterol has no phosphorus and sits lower in the leaflet than a phospholipid head group,
and it is tiled and carved like anything else. It ran 60 ns, longer than the others, because
cholesterol orders the tails and the area keeps falling for the first 20 ns.

Water and ions are not in these files. The run the builder writes solvates the assembled
membrane itself, so shipping the patch's water would only make the download larger.

**Tiling does not create contacts, at these sizes.** Tiled to 300 Å, each of the five gives a
membrane whose closest heavy-atom pair is the patch's own, to the last digit: 2.81, 2.60 and
2.69 Å for the POPC patches, 2.53 Å for POPE:POPG and 2.62 Å for POPC:cholesterol.

**Which size to use.** Any of these three POPC patches. The area per lipid stops depending on
the patch at about a hundred lipids, and the equilibrations cost between twenty minutes and
two hours, so there is nothing to gain by going smaller. A 32-lipid patch is small enough to
get the area wrong, 67.3 Å², outside the measured band, and it is not shipped here.

There is a second reason not to go that small, and it sets the same floor. A patch that
small is 32.8 Å square, and a POPC molecule reaches up to 28.6 Å across. Reassembling a
molecule that the box cut in two works by moving each atom to the nearest image of the
molecule's first atom, which only tells the two sides apart while the molecule is shorter
than half the box. Here 18 of the 32 lipids are longer than that, so some of them come back
together wrongly, and tiling the result gives a 1.51 Å contact where the patch itself reports
2.68. The builder now stops on such a patch and says so. At 128 lipids the box is 64.7 Å, no
molecule reaches half of it, and nothing is moved at all.

**Choosing a patch width.** The copies are identical when the large system starts, so the
configuration carries an artificial periodicity at the patch's own width. It decays only as
fast as lipids diffuse: measured over 100 ns, a 6.4 nm tiling decays with a time constant of
about 90 ns and a 9.2 nm tiling about 160 ns, and neither is gone by the end of that run. If
what you are measuring is read off lipid positions, discard that stretch, and pick a patch
wider than the feature you care about. See `RESULTS.md`, 29 December 2026.
