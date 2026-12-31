#!/bin/bash
# Build the note, the supplement, and one file with both in it for reading.
#
# The two PDFs are what gets submitted. review.pdf exists only so the whole
# thing can be read in one sitting, and is not part of the submission.
set -euo pipefail
cd "$(dirname "$0")/.."

typst compile --root . paper/paper.typ paper/paper.pdf
typst compile --root . paper/supplement.typ paper/supplement.pdf

gs -dBATCH -dNOPAUSE -q -sDEVICE=pdfwrite -dPDFSETTINGS=/prepress \
   -sOutputFile=paper/review.pdf paper/paper.pdf paper/supplement.pdf

# The page count comes from Ghostscript's own page tree walk.  A /Count regex
# over the raw bytes reports the largest node, which on a merged PDF is wrong:
# it called this 12 pages when the file had 9.
pages () { gs -q -dNODISPLAY -dNOSAFER -c "($1) (r) file runpdfbegin pdfpagecount = quit"; }
echo "paper      $(pages paper/paper.pdf) pages"
echo "supplement $(pages paper/supplement.pdf) pages"
echo "review     $(pages paper/review.pdf) pages  <- read this one"
