// What it costs to build a bilayer, and what is wrong with it afterwards.
//
// Build:  typst compile scaling.typ scaling.svg
//         typst compile scaling.typ scaling.pdf
//
// Every number drawn is in the data block below, measured on this project's
// own hardware, an AMD EPYC 7763 node, on pure POPC bilayers of the footprint
// given. Build time is wall clock for the program to write a structure.
// Contacts are pairs of heavy atoms belonging to two different lipids closer
// than 2 A, counted with molecules identified by contiguous runs of the
// residue field, because PDB residue numbers wrap at 9999 and a lipid in the
// Lipid21 convention is three bonded residues.

#set page(width: auto, height: auto, margin: 6pt, fill: white)
#set text(font: ("Helvetica Neue", "Helvetica", "Arial"), size: 8.5pt)

#let ink = rgb("#1f2933")
#let accent = rgb("#b3472f")
#let slate = rgb("#5f7080")
#let mid = rgb("#8a99a8")

// ---------------------------------------------------------------- the data --
// build time, seconds, against footprint in angstroms
#let times = (
  ("MembraneBuilder", ink,    ((150, 2.8), (200, 3.7), (300, 5.2), (400, 9.1))),
  ("grid program",    mid,    ((150, 13.5), (200, 20.7), (300, 41.5), (400, 69.2))),
  ("PACKMOL-Memgen",  accent, ((100, 601.0), (150, 1270.0), (200, 2128.0),
                               (300, 5002.0), (400, 9395.0))),
)
// PACKMOL-Memgen's complete route, pack then parametrize then minimize
#let memgen-full = (100, 963.0)
// our patch equilibration: 25 ns of a 180-lipid patch on one L40S, plus the
// build-up to it, about two GPU-hours, paid once per composition
#let patch-cost = 7200.0

// pairs of heavy atoms of different lipids closer than 2 A
#let clashes = (
  ("PACKMOL",         slate,  ((100, 476), (200, 1871), (400, 17625))),
  ("PACKMOL-Memgen",  accent, ((100, 253), (200, 1341), (400, 7305))),
  ("grid program",    mid,    ((100, 176), (200, 664),  (400, 2856))),
)

// ------------------------------------------------------------------ layout --
#let w = 150pt
#let h = 112pt
#let xlo = 88.0
#let xhi = 460.0
#let xticks = (100, 200, 400)
#let px(a) = (calc.log(a) - calc.log(xlo)) / (calc.log(xhi) - calc.log(xlo)) * w
#let at(x, y, body) = place(dx: x, dy: y, body)
#let centered(width, body) = box(width: width, align(center, body))

#let panel(ylo, yhi, yticks, series, draw-extra) = {
  let py(v) = h - (calc.log(v) - calc.log(ylo)) / (calc.log(yhi) - calc.log(ylo)) * h
  box(width: w, height: h, {
    at(0pt, 0pt, rect(width: w, height: h, stroke: 0.6pt + ink))
    for t in xticks { at(px(t), h, line(length: 3.5pt, angle: 90deg, stroke: 0.6pt + ink)) }
    for t in yticks { at(-3.5pt, py(t), line(length: 3.5pt, stroke: 0.6pt + ink)) }
    draw-extra(py)
    for s in series {
      let col = s.at(1)
      let pts = s.at(2)
      for k in range(pts.len() - 1) {
        let a = pts.at(k)
        let b = pts.at(k + 1)
        at(px(a.at(0)), py(a.at(1)), line(
          end: (px(b.at(0)) - px(a.at(0)), py(b.at(1)) - py(a.at(1))),
          stroke: (paint: col, thickness: 1.1pt)))
      }
      for p in pts {
        at(px(p.at(0)) - 2.4pt, py(p.at(1)) - 2.4pt,
           circle(radius: 2.4pt, fill: col, stroke: 0.8pt + white))
      }
    }
  })
}

#let ylab(ylo, yhi, yticks, fmt) = {
  let py(v) = h - (calc.log(v) - calc.log(ylo)) / (calc.log(yhi) - calc.log(ylo)) * h
  box(width: 24pt, height: h, {
    for t in yticks { at(0pt, py(t) - 4.5pt, box(width: 22pt, align(right, text(size: 7pt)[#fmt(t)]))) }
  })
}

#let ytitle(s) = box(width: 12pt, height: h, align(center + horizon,
  rotate(-90deg, reflow: false, box(width: h, align(center, text(size: 7.5pt)[#s])))))

#let xaxis = box(width: w, {
  for t in xticks { at(px(t) - 12pt, 2pt, centered(24pt, text(size: 7pt)[#t])) }
  v(13pt)
  centered(w, text(size: 7.5pt)[footprint, Å])
})

// ------------------------------------------------------------- panel a, time
#let a-lo = 1.5
#let a-hi = 30000.0
#let a-ticks = (10, 100, 1000, 10000)
#let a-extra(py) = {
  at(0pt, py(patch-cost), line(length: w, stroke: (paint: ink, thickness: 0.8pt, dash: "dashed")))
  at(2pt, py(patch-cost) - 10pt, box(width: w - 4pt,
     text(size: 6.5pt, fill: ink)[our patch, once per composition]))
  at(px(memgen-full.at(0)) - 2.6pt, py(memgen-full.at(1)) - 2.6pt,
     circle(radius: 2.6pt, fill: white, stroke: 1.1pt + accent))
  at(px(memgen-full.at(0)) + 2pt, py(memgen-full.at(1)) - 21pt,
     box(width: 72pt, text(size: 6.5pt, fill: accent)[pack, parametrize, minimize]))
}

// ------------------------------------------------------- panel b, clashes
#let b-lo = 38.0
#let b-hi = 30000.0
#let b-ticks = (100, 1000, 10000)
#let b-extra(py) = {
  at(0pt, py(62.0), line(length: w, stroke: (paint: ink, thickness: 1.1pt)))
  at(2pt, py(62.0) - 10pt, text(size: 6.5pt, fill: ink)[MembraneBuilder: none, at any size])
}

#let legend(series) = box(width: w + 90pt, {
  v(2pt)
  for s in series {
    box(baseline: -1.5pt, rect(width: 9pt, height: 1.6pt, fill: s.at(1), stroke: none))
    box(width: 3pt)
    text(size: 7pt)[#s.at(0)]
    box(width: 10pt)
  }
})

#grid(
  columns: (auto, auto),
  column-gutter: 16pt,
  row-gutter: 2pt,
  text(weight: "bold", size: 9.5pt)[a], text(weight: "bold", size: 9.5pt)[b],
  grid(columns: (12pt, 24pt, auto), column-gutter: 3pt, row-gutter: 1pt,
       align: (center + horizon, right, left),
       ytitle[build time, s], ylab(a-lo, a-hi, a-ticks, t => t),
       panel(a-lo, a-hi, a-ticks, times, a-extra),
       [], [], xaxis),
  grid(columns: (12pt, 24pt, auto), column-gutter: 3pt, row-gutter: 1pt,
       align: (center + horizon, right, left),
       ytitle[pairs closer than 2 Å], ylab(b-lo, b-hi, b-ticks, t => t),
       panel(b-lo, b-hi, b-ticks, clashes, b-extra),
       [], [], xaxis),
  legend(times), legend(clashes),
)
