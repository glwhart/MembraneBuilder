// Where three builders leave a membrane: at the right density, and clash-free.
//
// Build:  typst compile compare.typ compare.svg
//         typst compile compare.typ compare.pdf
//
// Everything drawn is in the data block below. Each number was measured on a
// membrane of the same requested footprint, 400 A, built by each program from
// the same POPC template. The area per lipid is twice the footprint it was
// asked to fill, for the two leaflets, divided by the lipids it placed, so no
// estimate enters it. The contact is the shortest distance between heavy atoms
// of two different lipids, periodic images included.

#set page(width: auto, height: auto, margin: 6pt, fill: white)
#set text(font: ("Helvetica Neue", "Helvetica", "Arial"), size: 8.5pt)

#let ink = rgb("#1f2933")
#let accent = rgb("#b3472f")
#let slate = rgb("#5f7080")
#let band = rgb("#e3e9ee")

// ---------------------------------------------------------------- the data --
// name, area per lipid (A^2), closest heavy-atom pair (A), where the label goes
#let builders = (
  ("MembraneBuilder", 63.1, 2.68, "left"),
  ("grid",            56.0, 1.48, "below"),
  ("PACKMOL",         64.0, 0.13, "above"),
)
#let experiment = (63.0, 65.6)   // POPC at 303 K, 64.3 +/- 1.3 A^2 (Kucerka 2011)
#let bond = 1.54                 // a carbon-carbon bond, angstroms

// ------------------------------------------------------------------ layout --
#let w = 150pt
#let h = 112pt
#let xmin = 52.5
#let xmax = 68.5
#let ylo = 0.08
#let yhi = 5.0
#let xticks = (55, 60, 65)
#let yticks = (0.1, 0.3, 1.0, 3.0)

#let px(a) = (a - xmin) / (xmax - xmin) * w
#let py(d) = h - (calc.log(d) - calc.log(ylo)) / (calc.log(yhi) - calc.log(ylo)) * h
#let at(x, y, body) = place(dx: x, dy: y, body)
#let centered(width, body) = box(width: width, align(center, body))

#let plot = box(width: w, height: h, {
  at(px(experiment.at(0)), 0pt, rect(
    width: px(experiment.at(1)) - px(experiment.at(0)), height: h,
    fill: band, stroke: none,
  ))
  at(px(experiment.at(0)), 3pt,
     centered(px(experiment.at(1)) - px(experiment.at(0)), text(size: 6.5pt, fill: slate)[experiment]))

  at(0pt, py(bond), line(length: w, stroke: (paint: accent, thickness: 0.8pt, dash: "dashed")))
  at(w - 84pt, py(bond) - 10pt, box(width: 80pt, align(right,
     text(size: 6.5pt, fill: accent)[a carbon–carbon bond])))

  at(0pt, 0pt, rect(width: w, height: h, stroke: 0.6pt + ink))

  for t in xticks { at(px(t), h, line(length: 3.5pt, angle: 90deg, stroke: 0.6pt + ink)) }
  for t in yticks { at(-3.5pt, py(t), line(length: 3.5pt, stroke: 0.6pt + ink)) }

  for b in builders {
    let x = px(b.at(1))
    let y = py(b.at(2))
    at(x - 3.2pt, y - 3.2pt, circle(radius: 3.2pt, fill: ink, stroke: 0.9pt + white))
    if b.at(3) == "above" {
      at(x - 35pt, y - 16pt, centered(70pt, text(size: 7.5pt)[#b.at(0)]))
    } else if b.at(3) == "below" {
      at(x - 35pt, y + 6pt, centered(70pt, text(size: 7.5pt)[#b.at(0)]))
    } else {
      at(x - 82pt, y - 5pt, box(width: 76pt, align(right, text(size: 7.5pt)[#b.at(0)])))
    }
  }
})

#let yaxis = box(width: 20pt, height: h, {
  for t in yticks { at(0pt, py(t) - 4.5pt, box(width: 18pt, align(right, text(size: 7pt)[#t]))) }
})
#let ytitle = box(width: 12pt, height: h, align(center + horizon,
  rotate(-90deg, reflow: false, box(width: h, align(center, text(size: 7.5pt)[closest heavy-atom pair, Å])))))

#grid(
  columns: (12pt, 20pt, auto), rows: (auto, auto),
  column-gutter: 3pt, row-gutter: 1pt,
  align: (center + horizon, right, left),
  ytitle,
  yaxis,
  plot,
  [], [],
  box(width: w, {
    for t in xticks { at(px(t) - 10pt, 2pt, centered(20pt, text(size: 7pt)[#t])) }
    v(13pt)
    centered(w, text(size: 7.5pt)[area per lipid, Å²])
  }),
)
