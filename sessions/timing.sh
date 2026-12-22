#!/usr/bin/env bash
# Regenerate the footer timing files, then rebuild every session deck (two passes: the footer is an overlay).
set -u
cd "$(dirname "$0")/.."
python3 sessions/timing.py || exit 1
for d in $(python3 - <<'PY'
import re,pathlib
s=pathlib.Path('sessions/timing.py').read_text()
print(' '.join(re.findall(r'^ "([^"]+)": \[',s,re.M)))
PY
); do
  dir=$(dirname $d); f=$(basename $d)
  ( cd $dir && timeout 300 pdflatex -interaction=nonstopmode $f.tex >/dev/null 2>&1; timeout 300 pdflatex -interaction=nonstopmode $f.tex >/dev/null 2>&1; echo "$f: $(pdfinfo $f.pdf | awk '/Pages/{print $2}') pages" )
done
cd sessions && bash update.sh
