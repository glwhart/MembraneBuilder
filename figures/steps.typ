// The three steps: place a sparse patch, relax it, tile the relaxed one.
//
// Build:  typst compile steps.typ steps.svg
//         typst compile steps.typ steps.pdf
//
// Both panels of data are head-group positions in angstroms, one leaflet of the
// same 180-lipid POPC patch: as it is placed, and as it comes back from the
// equilibration run. The lipids are the same molecules in both; what changes is
// the box. All three panels are drawn at one scale, so the shrink is the
// picture, not a caption.

#set page(width: auto, height: auto, margin: 6pt, fill: white)
#set text(font: ("Helvetica Neue", "Helvetica", "Arial"), size: 8.5pt)

#let ang = 0.86pt          // one angstrom on the page
#let built-edge = 90.0
#let relaxed-edge = 75.33
#let copies = 3
#let r-lipid = 1.8pt

#let pale = rgb("#7b8795")
#let ink = rgb("#1f2933")
#let accent = rgb("#b3472f")

#let dot(p, fill: pale, r: r-lipid, at: (0.0, 0.0)) = place(
  dx: (p.at(0) + at.at(0)) * ang - r,
  dy: (p.at(1) + at.at(1)) * ang - r,
  circle(radius: r, fill: fill, stroke: none),
)

// ---------------------------------------------------------------- the data --

// As placed: every site filled, nothing overlapping, at 90.0 A^2 per lipid.
#let placed = (
  (2.93, 1.99), (7.7, 10.32), (0.92, 14.62), (5.3, 23.88), (2.88, 36.77), (4.5, 46.4), (0.87, 55.57),
  (1.46, 63.46), (0.92, 73.36), (6.97, 81.51), (8.95, 88.27), (12.29, 9.82), (9.9, 16.2), (14.75, 24.35),
  (11.0, 32.48), (18.6, 45.47), (10.16, 55.61), (12.49, 64.64), (11.47, 71.9), (14.97, 79.12), (21.09, 86.32),
  (22.31, 9.67), (19.12, 18.62), (26.84, 29.5), (18.84, 34.72), (23.9, 45.77), (23.37, 55.5), (23.58, 65.19),
  (20.96, 70.97), (26.46, 78.15), (32.37, 89.65), (32.68, 9.78), (28.46, 19.71), (38.53, 26.21), (32.08, 38.57),
  (34.06, 44.58), (30.01, 54.81), (32.43, 60.8), (31.18, 72.26), (35.36, 77.32), (39.94, 86.73), (41.21, 7.27),
  (40.38, 20.24), (45.88, 27.66), (38.85, 34.63), (43.43, 45.23), (40.44, 55.86), (44.75, 64.29), (38.14, 71.91),
  (47.22, 79.22), (52.0, 0.51), (58.28, 10.02), (51.78, 19.94), (56.07, 27.79), (48.57, 38.42), (56.38, 43.9),
  (51.21, 51.98), (54.17, 65.55), (48.12, 74.58), (56.93, 80.32), (61.23, 0.86), (63.59, 10.79), (59.55, 21.39),
  (65.55, 23.41), (57.61, 36.43), (61.7, 42.5), (58.19, 53.52), (66.55, 64.9), (60.25, 74.83), (61.63, 81.04),
  (69.14, 1.41), (72.58, 8.56), (69.75, 19.66), (72.62, 26.5), (72.24, 34.87), (76.34, 45.76), (67.44, 55.24),
  (73.86, 63.69), (72.15, 71.17), (72.26, 81.06), (79.57, 87.7), (81.67, 7.94), (82.84, 20.83), (83.54, 27.98),
  (82.17, 34.76), (86.49, 46.74), (79.52, 55.93), (83.5, 64.14), (78.03, 69.85), (88.72, 81.79),
)

// As it came back from the equilibration run, at 63.1 A^2 per lipid.
#let relaxed = (
  (72.2, 74.76), (69.13, 14.69), (65.52, 26.55), (72.36, 23.35), (51.96, 31.25), (59.78, 31.23), (30.06, 49.64),
  (62.96, 60.5), (52.99, 49.72), (63.27, 67.62), (55.87, 71.48), (73.65, 12.16), (72.89, 35.17), (72.52, 55.7),
  (57.53, 42.67), (65.19, 35.54), (57.86, 35.77), (52.67, 40.46), (70.2, 66.9), (3.22, 72.13), (65.99, 73.22),
  (2.64, 4.62), (72.38, 30.18), (1.11, 41.4), (69.78, 50.81), (20.88, 42.3), (12.75, 64.6), (69.09, 60.0),
  (18.0, 74.41), (12.05, 0.45), (15.2, 12.23), (4.68, 16.11), (5.44, 22.17), (5.67, 28.11), (4.71, 64.34),
  (10.99, 47.86), (16.24, 42.68), (8.45, 53.91), (6.3, 10.9), (9.85, 5.83), (21.02, 7.34), (28.93, 7.92),
  (14.93, 17.73), (22.72, 20.75), (0.86, 49.9), (9.87, 36.51), (16.81, 50.05), (8.49, 59.45), (21.58, 65.26),
  (30.54, 61.48), (30.0, 69.31), (41.21, 5.26), (23.66, 0.14), (28.99, 19.33), (16.2, 26.83), (23.4, 35.48),
  (15.04, 34.24), (16.64, 57.79), (25.83, 57.32), (35.3, 70.8), (41.88, 71.66), (30.34, 2.85), (33.81, 10.97),
  (34.52, 19.98), (31.5, 25.4), (36.28, 38.09), (23.08, 51.37), (28.77, 38.88), (37.98, 60.4), (46.48, 57.44),
  (47.38, 0.9), (55.28, 10.68), (45.37, 12.92), (52.03, 16.97), (42.25, 21.45), (39.87, 30.62), (24.71, 29.45),
  (34.92, 46.19), (54.74, 57.05), (57.28, 1.49), (46.93, 6.45), (59.97, 5.47), (60.59, 14.47), (57.76, 24.99),
  (41.0, 15.77), (45.4, 27.1), (39.19, 51.81), (45.56, 45.41), (52.82, 65.55), (58.83, 65.28),
)

// ------------------------------------------------------------- the picture --

#let square(e, pts, stroke: 0.7pt + ink) = box(width: e * ang, height: e * ang, {
  place(dx: 0pt, dy: 0pt, rect(width: e * ang, height: e * ang, stroke: stroke))
  for p in pts { dot(p) }
})

#let tiled = box(width: copies * relaxed-edge * ang, height: copies * relaxed-edge * ang, {
  for i in range(copies) {
    for j in range(copies) {
      place(dx: i * relaxed-edge * ang, dy: j * relaxed-edge * ang,
        rect(width: relaxed-edge * ang, height: relaxed-edge * ang, stroke: 0.4pt + pale))
      for p in relaxed { dot(p, at: (i * relaxed-edge, j * relaxed-edge)) }
    }
  }
  place(dx: 0pt, dy: 0pt, rect(width: copies * relaxed-edge * ang,
    height: copies * relaxed-edge * ang, stroke: 0.7pt + ink))
})

#let cap(n, title, note) = [*#n*#h(4pt)#title \ #text(fill: ink.lighten(35%), note)]

#let step(n, title, note, picture) = block(breakable: false, {
  cap(n, title, note)
  v(4pt)
  picture
})

#grid(columns: 2, column-gutter: 20pt, align: (left + top, left + top),
  stack(spacing: 10pt,
    step(1, [place], [180 lipids, 90 Å² each \ one leaflet shown], square(built-edge, placed)),
    step(2, [relax], [the same 180, now 63.1 Å²], square(relaxed-edge, relaxed)),
  ),
  step(3, [tile], [9 copies, 1620 lipids], tiled),
)
