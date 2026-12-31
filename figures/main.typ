// The paper's one figure: the machine the method is for, what the method is,
// why the joins are sound, and where it leaves a membrane compared with the
// two programs it replaces.
//
// Build:  typst compile main.typ main.svg
//         typst compile main.typ main.pdf
//
// This file is layout only. Every number drawn lives in the three sources it
// places, steps.typ, tiling.typ and compare.typ, so a number is changed in one
// place and all of this follows. Panel a is a rendering, not a plot: the right
// half of figures/memb_system_new.png in the Dot/Icm manuscript, cropped to
// its content and reduced to 1100 px. The letter B stamped on that half was
// painted out; nothing else in it was altered. The camera of that rendering is
// not recorded, so there is no pixel-to-nanometre scale to draw a bar from and
// the size is left to the caption.

#set page(width: 470pt, height: auto, margin: 5pt, fill: white)
#set text(font: ("Helvetica Neue", "Helvetica", "Arial"), size: 9pt)

#let label(it) = text(weight: "bold", size: 9.5pt)[#it]

#let t4ss-w = 180pt
#let steps-w = 282pt
#let tiling-w = 292pt
#let compare-w = 160pt

#grid(
  columns: (t4ss-w, steps-w),
  column-gutter: 8pt,
  row-gutter: 4pt,
  label[a], label[b],
  image("t4ss.png", width: t4ss-w),
  align(horizon, image("steps.svg", width: steps-w)),
)

#v(6pt)

#grid(
  columns: (tiling-w, compare-w),
  column-gutter: 8pt,
  row-gutter: 4pt,
  label[c], label[d],
  align(horizon, image("tiling.svg", width: tiling-w)),
  align(horizon, image("compare.svg", width: compare-w)),
)
