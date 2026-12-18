# Figures

Typst sources, each with the numbers it draws written into it, so a figure can be
changed by editing an obvious file rather than re-running a plotting script.
Build either one with

```
typst compile tiling.typ tiling.svg
typst compile tiling.typ tiling.pdf
```

The data is real output, not a sketch: one leaflet of a 180-lipid POPC patch
equilibrated at 63.1 Å² per lipid, and the same patch as it was first placed at
90 Å². `make_data.py` regenerates those numbers from a patch's `npt.gro`.

**tiling.typ** — why no seam appears. In (a) one relaxed patch, with a lipid near
the right edge marked. The four open circles inside the left edge are the
molecules it interacts with during equilibration, reached across the periodic
boundary; the open circles beyond the right edge are where periodicity puts
them. In (b) a copy of the patch is laid alongside, and those same four
molecules are now really there, at the same distances. The seam is not a place
where anything has to relax, because the patch was equilibrated with that
environment already in place.

**steps.typ** — the three steps, all at one scale. The patch is placed sparse
enough that no two atoms overlap, equilibrated until it finds its own area per
lipid, and copied. The lipids in panels 1 and 2 are the same 180 molecules; what
changes is the box. The grey lines in panel 3 show where copies meet.

**hole.typ** — how the hole for a protein is decided. Both panels hold the same
membrane, a 2×2 tiling of the relaxed patch, and the same protein, KcsA, drawn
as the cross section of its heavy atoms through the bilayer. The dots are the
head groups of one leaflet, and the window held 191 of them before the protein
went in. In (a) a lipid goes if any of its atoms falls inside the rectangle
spanning the protein's extreme x and y, which is the rule the published program
used, and which leaves the 119 drawn there; the dashed line is that rectangle.
In (b) a lipid goes if one of its heavy atoms comes within 2.4 Å of the
protein, which leaves 159. The 40 dots that are in (b) and not in (a) are lipids
the rectangle takes out and the protein is not in the way of, and they leave
2,500 Å² of bare membrane that has to close during the equilibration of the
finished system. The closest lipid heavy atom to the protein is 2.4 Å in (b)
and 3.2 Å in (a), so the space the rectangle clears is not clearance.
