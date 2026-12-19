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

# gs 10 refuses to read a file from -c without -dNOSAFER, so the page count
# comes from the PDF's own page tree instead.
pages () { python3 -c "
import re, sys
d = open(sys.argv[1], 'rb').read()
print(max(int(n) for n in re.findall(rb'/Count\\s+(\\d+)', d)))" "$1"; }
echo "paper      $(pages paper/paper.pdf) pages"
echo "supplement $(pages paper/supplement.pdf) pages"
echo "review     $(pages paper/review.pdf) pages  <- read this one"
