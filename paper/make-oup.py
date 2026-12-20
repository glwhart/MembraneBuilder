#!/usr/bin/env python3
"""Set the note in Oxford's authoring template, to check it fits four pages.

paper/paper.typ stays the source. This converts it with pandoc, puts the pieces
into oup-authoring-template, and compiles. The template ships with TeX Live, so
nothing has to be downloaded.

    python3 paper/make-oup.py [--size large|medium|small]

Bioinformatics prints two columns on a full-size page, so `large` is the one to
believe. At `small`, a book-sized trim the journal does not use, the references
spill onto a fifth page.
"""
import argparse, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "oup"

ABSTRACT = r"""\textbf{Summary:} Cryo-electron tomography now resolves machines that span both membranes of a Gram-negative cell, and simulating one calls for a bilayer of tens of thousands of lipids. Established builders either refuse a system that size or reach it at a density that was typed in rather than measured. MembraneBuilder equilibrates one small periodic patch and lays copies of it side by side. Because the patch was simulated against its own periodic images, the copies meet exactly as the patch met those images, so no join has to relax and the density is the force field's. A membrane of 13.9 million atoms is assembled in under two seconds, its closest pair of lipid heavy atoms is the patch's own 2.68 \AA, and minimizing it takes eight steps. The equilibration is paid once per lipid composition.\\
\textbf{Availability and implementation:} Source, tests and documentation at \href{https://github.com/glwhart/MembraneBuilder}{github.com/glwhart/MembraneBuilder}, under the MIT license. Written in Python with NumPy and SciPy. The equilibration and production runs it writes are GROMACS inputs.\\
\textbf{Contact:} \href{mailto:glh43@byu.edu}{glh43@byu.edu}\\
\textbf{Supplementary information:} Supplementary data are available at \textit{Bioinformatics} online."""

PREAMBLE = r"""\documentclass[unnumsec,webpdf,contemporary,%s,namedate]{oup-authoring-template}
\usepackage{graphicx}
\begin{document}
\journaltitle{Bioinformatics}
\DOI{DOI added during production}
\copyrightyear{2026}
\pubyear{2026}
\vol{00}
\issue{0}
\access{Advance Access Publication Date: Day Month Year}
\appnotes{Applications Note}
\firstpage{1}
\subtitle{Structural Bioinformatics}
\title[MembraneBuilder]{MembraneBuilder: large lipid bilayers built by tiling one equilibrated patch}
\author[1]{Cayson J. Hamilton}
\author[1,$\ast$]{Gus L. W. Hart}
\address[1]{\orgdiv{Department of Physics and Astronomy}, \orgname{Brigham Young University}, \orgaddress{\state{Provo, UT 84602}, \country{United States}}}
\corresp[$\ast$]{Corresponding author. \href{mailto:glh43@byu.edu}{glh43@byu.edu}}
\abstract{%s}
\maketitle
"""

# Characters Typst sets directly and pdflatex has no glyph for.
GLYPHS = {"\u223c": r"\ensuremath{\sim}", "\u00d7": r"\ensuremath{\times}",
          "\u2248": r"\ensuremath{\approx}", "\u2212": "-", "\u03bc": r"\ensuremath{\mu}",
          "\u00c5": r"\AA{}", "\u00b2": r"\ensuremath{^2}", "\u00b3": r"\ensuremath{^3}",
          "\u00b0": r"\ensuremath{^\circ}", "\u00b1": r"\ensuremath{\pm}"}

CITE = r'\{\[\}([A-Za-z0-9\\_]+)\{\]\}(?::([A-Za-z0-9\\_]+))?'


def rejoin_citations(m):
    """Pandoc does not read Typst's "@Key:2008", leaving "{[}Key{]}:2008"."""
    keys = []
    for key, year in re.findall(CITE, m.group(0)):
        key = key.replace("\\_", "_")
        year = (year or "").replace("\\_", "_")
        keys.append(f"{key}:{year}" if year else key)
    return r"\citep{" + ",".join(keys) + "}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="large", choices=["large", "medium", "mediumone", "small"])
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)

    raw = subprocess.run(["pandoc", str(HERE / "paper.typ"), "-f", "typst", "-t", "latex"],
                         capture_output=True, text=True, check=True).stdout

    body = re.sub("(?:" + CITE + ")+", rejoin_citations, raw)
    body = body.replace(r"\citep{fig:main}", r"Fig.~\ref{fig:main}")
    for head in ("Introduction", "Implementation", "Results", "Conclusion"):
        body = body.replace("\\textbf{%s}\n" % head, "\\section{%s}\n" % head)

    body = body.split(r"\textbf{Supplementary information:}")[1].split("online.", 1)[1]
    body, back = body.split(r"\textbf{Acknowledgements.}")
    back = r"\textbf{Acknowledgements.}" + back.split(r"\section{References}")[0]

    # The same artwork as a vector PDF, spanning both columns.
    body = body.replace(r"\begin{figure}", r"\begin{figure*}[t]").replace(r"\end{figure}", r"\end{figure*}")
    body = re.sub(r"\\includesvg\[[^]]*\]\{/figures/main\.svg\}",
                  r"\\includegraphics[width=\\linewidth]{main.pdf}", body)

    doc = PREAMBLE % (args.size, ABSTRACT) + body + back + \
        "\n\\bibliographystyle{oup-abbrvnat}\n\\bibliography{paper}\n\\end{document}\n"
    for bad, good in GLYPHS.items():
        doc = doc.replace(bad, good)

    (OUT / "note.tex").write_text(doc)
    shutil.copy(HERE / "paper.bib", OUT / "paper.bib")
    shutil.copy(HERE.parent / "figures" / "main.pdf", OUT / "main.pdf")

    subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "note.tex"],
                   cwd=OUT, capture_output=True)
    log = (OUT / "note.log").read_text(errors="replace")
    pages = re.search(r"Output written on note\.pdf \((\d+) pages", log)
    missing = len(re.findall(r"Citation `(?!fig:)[^']+' .* undefined", log))
    if not pages:
        sys.exit("latex did not write a pdf; see " + str(OUT / "note.log"))
    print(f"{args.size}: {pages.group(1)} pages, {missing} undefined citations -> {OUT/'note.pdf'}")


if __name__ == "__main__":
    main()
