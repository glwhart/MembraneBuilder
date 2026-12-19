// The paper's one figure: what the method is, why the joins are sound, and
// where it leaves a membrane compared with the two programs it replaces.
//
// Build:  typst compile main.typ main.svg
//         typst compile main.typ main.pdf
//
// This file is layout only. Every number drawn lives in the three sources it
// places, steps.typ, tiling.typ and compare.typ, so a number is changed in one
// place and all of this follows.

#set page(width: 470pt, height: auto, margin: 5pt, fill: white)
#set text(font: ("Helvetica Neue", "Helvetica", "Arial"), size: 9pt)

#let label(it) = text(weight: "bold", size: 9.5pt)[#it]

#let steps-w = 272pt
#let compare-w = 178pt
#let tiling-w = 360pt

#grid(
  columns: (steps-w, compare-w),
  column-gutter: 8pt,
  row-gutter: 4pt,
  label[a], label[c],
  image("steps.svg", width: steps-w),
  align(horizon, image("compare.svg", width: compare-w)),
)

#v(6pt)
#label[b]
#v(2pt)
#image("tiling.svg", width: tiling-w)
