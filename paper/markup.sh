#!/bin/bash
# Build paper/markup.pdf: the note and the supplement set up to be printed and
# written on.  Wide right margin for notes, double spacing, and a continuous
# line number down the left so a comment can name a line out loud.
#
# Not a submission file.  paper.pdf and supplement.pdf are what gets submitted,
# and review.pdf (build.sh) is the compact copy for reading on screen.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH"

# The source files set their own page and paragraph rules, so a wrapper that
# merely sets different ones first would be overridden.  Rewrite those two
# lines instead, into a throwaway copy beside the original (the figures are
# referenced from the project root, so the copy has to live under it too).
widen () {
  sed -e 's/margin: 1in/margin: (left: 0.9in, right: 2.4in, top: 0.9in, bottom: 0.9in)/' \
      -e 's/leading: 0.65em/leading: 1.30em/' \
      -e '/^#set par(/a\
#set par.line(numbering: "1", numbering-scope: "document", number-clearance: 0.5em)
' "$1" > "$2"
}

widen paper/paper.typ       paper/_markup_note.typ
widen paper/supplement.typ  paper/_markup_supp.typ
trap 'rm -f paper/_markup_note.typ paper/_markup_supp.typ' EXIT

typst compile --root . paper/_markup_note.typ /tmp/markup_note.pdf
typst compile --root . paper/_markup_supp.typ /tmp/markup_supp.pdf

gs -dBATCH -dNOPAUSE -q -sDEVICE=pdfwrite -dPDFSETTINGS=/prepress \
   -sOutputFile=paper/markup.pdf /tmp/markup_note.pdf /tmp/markup_supp.pdf
rm -f /tmp/markup_note.pdf /tmp/markup_supp.pdf

# The page count comes from Ghostscript's own page tree walk.  A /Count regex
# over the raw bytes reports the largest node, which on a merged PDF is wrong:
# it called this 12 pages when the file had 9.
pages () { gs -q -dNODISPLAY -dNOSAFER -c "($1) (r) file runpdfbegin pdfpagecount = quit"; }
echo "markup.pdf $(pages paper/markup.pdf) pages  <- print this one"
