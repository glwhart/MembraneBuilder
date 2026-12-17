// How tiling works: a relaxed patch meets its copy as it met its own image.
//
// Build:  typst compile tiling.typ tiling.svg
//         typst compile tiling.typ tiling.pdf
//
// Everything drawn comes from the data at the bottom of this file: the head
// group positions, in angstroms, of one leaflet of a 180-lipid POPC patch after
// equilibration at 63.1 A^2 per lipid. To change the picture, change those
// numbers, or the sizes and colors just below, and recompile.

#set page(width: auto, height: auto, margin: 10pt, fill: white)
#set text(font: ("Helvetica Neue", "Helvetica", "Arial"), size: 8.5pt)

#let ang = 1.5pt          // one angstrom on the page
#let edge = 75.33          // the patch, angstroms
#let r-lipid = 2.9pt
#let r-mark = 3.8pt

#let pale = rgb("#aab4c0")
#let ink = rgb("#1f2933")
#let accent = rgb("#b3472f")
#let soft = rgb("#e0a898")

#let dot(p, fill: pale, r: r-lipid, stroke: none, at: (0.0, 0.0)) = place(
  dx: (p.at(0) + at.at(0)) * ang - r,
  dy: (p.at(1) + at.at(1)) * ang - r,
  circle(radius: r, fill: fill, stroke: stroke),
)

#let ring(p, at: (0.0, 0.0)) = dot(p, fill: white, stroke: 0.9pt + accent, at: at)

// ---------------------------------------------------------------- the data --

// One leaflet of the relaxed patch: 90 head groups, angstroms.
#let upper = (
  (72.2, 74.76), (69.13, 14.69), (65.52, 26.55), (72.36, 23.35), (51.96, 31.25), (59.78, 31.23),
  (30.06, 49.64), (62.96, 60.5), (52.99, 49.72), (63.27, 67.62), (55.87, 71.48), (73.65, 12.16),
  (72.89, 35.17), (72.52, 55.7), (57.53, 42.67), (65.19, 35.54), (57.86, 35.77), (52.67, 40.46),
  (70.2, 66.9), (3.22, 72.13), (65.99, 73.22), (2.64, 4.62), (72.38, 30.18), (1.11, 41.4),
  (69.78, 50.81), (20.88, 42.3), (12.75, 64.6), (69.09, 60.0), (18.0, 74.41), (12.05, 0.45),
  (15.2, 12.23), (4.68, 16.11), (5.44, 22.17), (5.67, 28.11), (4.71, 64.34), (10.99, 47.86),
  (16.24, 42.68), (8.45, 53.91), (6.3, 10.9), (9.85, 5.83), (21.02, 7.34), (28.93, 7.92),
  (14.93, 17.73), (22.72, 20.75), (0.86, 49.9), (9.87, 36.51), (16.81, 50.05), (8.49, 59.45),
  (21.58, 65.26), (30.54, 61.48), (30.0, 69.31), (41.21, 5.26), (23.66, 0.14), (28.99, 19.33),
  (16.2, 26.83), (23.4, 35.48), (15.04, 34.24), (16.64, 57.79), (25.83, 57.32), (35.3, 70.8),
  (41.88, 71.66), (30.34, 2.85), (33.81, 10.97), (34.52, 19.98), (31.5, 25.4), (36.28, 38.09),
  (23.08, 51.37), (28.77, 38.88), (37.98, 60.4), (46.48, 57.44), (47.38, 0.9), (55.28, 10.68),
  (45.37, 12.92), (52.03, 16.97), (42.25, 21.45), (39.87, 30.62), (24.71, 29.45), (34.92, 46.19),
  (54.74, 57.05), (57.28, 1.49), (46.93, 6.45), (59.97, 5.47), (60.59, 14.47), (57.76, 24.99),
  (41.0, 15.77), (45.4, 27.1), (39.19, 51.81), (45.56, 45.41), (52.82, 65.55), (58.83, 65.28),
)

// The lipid marked in both panels, near the patch's right-hand edge.
#let marked = (72.52, 55.7)

// Its neighbors within 13 A that lie inside the patch:
#let inside = (
  (62.96, 60.5), (70.2, 66.9), (69.78, 50.81), (69.09, 60.0),
)

// and the ones it reaches over the right-hand boundary. These are molecules at
// the patch's own left edge (source), and periodicity puts them one box width
// to the right of it (image).
#let source = (
  (4.71, 64.34), (8.45, 53.91), (0.86, 49.9), (8.49, 59.45),
)
#let image = (
  (80.04, 64.34), (83.78, 53.91), (76.19, 49.9), (83.82, 59.45),
)

// ------------------------------------------------------------- the picture --

#let panel-a = box(width: (edge + 24.0) * ang, height: edge * ang, {
  place(dx: 0pt, dy: 0pt, rect(width: edge * ang, height: edge * ang,
    stroke: (left: (paint: accent, thickness: 1pt, dash: "dashed"),
             top: 0.8pt + ink, bottom: 0.8pt + ink,
             right: (paint: accent, thickness: 1pt, dash: "dashed"))))
  for p in upper { dot(p) }
  for p in inside { dot(p, fill: soft) }
  for p in source { ring(p) }
  for p in image { ring(p) }
  dot(marked, fill: accent, r: r-mark)
})

#let panel-b = box(width: 2.0 * edge * ang, height: edge * ang, {
  for i in (0, 1) {
    place(dx: i * edge * ang, dy: 0pt,
      rect(width: edge * ang, height: edge * ang, stroke: 0.5pt + pale))
    for p in upper { dot(p, at: (i * edge, 0.0)) }
  }
  place(dx: edge * ang, dy: 0pt, line(length: edge * ang, angle: 90deg,
    stroke: (paint: accent, thickness: 1pt, dash: "dashed")))
  for p in inside { dot(p, fill: soft) }
  // The same four molecules, no longer images but the copy's own lipids.
  for p in image { dot(p, fill: soft); ring(p) }
  dot(marked, fill: accent, r: r-mark)
})

#grid(columns: 2, column-gutter: 24pt, row-gutter: 7pt,
  [*a*#h(4pt)one relaxed patch], [*b*#h(4pt)the patch, and one copy of it],
  panel-a, panel-b,
)
