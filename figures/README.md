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

**compare.typ** — where three builders leave a membrane. Each program was
asked for the same 400 Å footprint and given the same POPC template. The
horizontal axis is the area per lipid, computed identically for all three as
twice the requested footprint, for the two leaflets, divided by the lipids the
program placed, so no estimate enters it; the shaded band is what experiment
gives POPC at 303 K, 64.3 ± 1.3 Å². The vertical axis is the shortest
distance between heavy atoms of two different lipids, on a logarithmic scale,
with a dashed line at the length of a carbon–carbon bond. The grid program is
too dense and already below that line. PACKMOL reaches the right density and
leaves atoms 0.13 Å apart. Only one point is in both the band and above the
line.

**t4ss.png** — the machine the builder was written for, the _Legionella
pneumophila_ Dot/Icm type IV secretion system spanning both bacterial
membranes. It is the right half of `figures/memb_system_new.png` in the Dot/Icm
manuscript (`T4SS/icmx-paper`), cropped to its content and reduced to 1100 px
wide. The letter B stamped on that half was painted out; nothing else in it was
altered. There is no scale bar, because the camera of the rendering was not
recorded with it and the pixel-to-nanometre scale cannot be recovered. The size
is given in the caption instead. The machine is about 40 nm from side to side.

**main.typ** — the paper's one figure, which is layout only: it places
t4ss.png, steps.svg, tiling.svg and compare.svg as panels a, b, c and d. Every
number in it lives in those three sources, so a number is changed in one place.
The four panel widths at the top of the file set how much of the 470 pt the
figure is wide each panel gets, and the page it goes on sets that 470 pt to the
full width of two columns, so making a panel wider makes the whole figure, and
the space it takes in the note, taller.

A panel width here is a scale factor, not a size: typst scales the whole SVG,
lettering included.  tiling.svg placed at 285 pt when it was drawn 419 pt wide
printed its 8.5 pt labels at 5.8 pt.  So the width to change for legibility is
the one inside the panel's own source, `ang` in tiling.typ and `w` and `h` in
compare.typ, which shrink the drawing and leave the type alone.  Both were set
on 29 December so that each panel is placed at close to the size it is drawn:
tiling.svg is 293 pt and goes in at 292, compare.svg is 170 pt and goes in at
160.

**hole.typ** — how the hole for a protein is decided. Both panels hold the same
membrane, a 2×2 tiling of the relaxed patch, and the same protein, KcsA, drawn
as the cross section of its heavy atoms through the bilayer. The dots are the
head groups of one leaflet, and the window held 191 of them before the protein
went in. In (a) a lipid is removed if any of its atoms falls inside the rectangle
spanning the protein's extreme x and y, which is the rule the published program
used, and which leaves the 119 drawn there; the dashed line is that rectangle.
In (b) a lipid is removed if one of its heavy atoms comes within 2.4 Å of the
protein, which leaves 159. The 40 dots that are in (b) and not in (a) are lipids
the rectangle takes out and the protein is not in the way of, and they leave
2,500 Å² of bare membrane that has to close during the equilibration of the
finished system. The closest lipid heavy atom to the protein is 2.4 Å in (b)
and 3.2 Å in (a), so the space the rectangle clears is not clearance.
