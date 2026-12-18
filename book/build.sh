#!/usr/bin/env bash
# Build the manual: Markdown lessons -> LaTeX chapters -> PDF (XeLaTeX, tufte-book class).
set -euo pipefail
cd "$(dirname "$0")"
python3 build.py
xelatex -interaction=nonstopmode book.tex >/dev/null || true
xelatex -interaction=nonstopmode book.tex >/dev/null || true  # second pass: table of contents, cross-references
mv book.pdf baes330-foundations-manual.pdf
rm -f book.aux book.log book.out book.toc
echo "wrote baes330-foundations-manual.pdf"
