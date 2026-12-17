#!/usr/bin/env bash
# S2 PR pair work. Builds a starter repo for ONE student of each pair (the "owner") to push to GitHub.
# Usage: setup.sh <target-dir>
set -euo pipefail
T="${1:?usage: setup.sh <target-dir>}"
[ -e "$T" ] && { echo "$T exists; choose a new path"; exit 1; }
mkdir -p "$T" && cd "$T" && git init -q -b main
cat > methods.md <<'MD'
# Methods

## Read trimming
Reads were trimmed with TOOL_A using a minimum quality of Q_VALUE.

## Alignment
Reads were aligned to the reference with ALIGNER.

## Variant calling
Variants were called with CALLER and filtered at depth MIN_DEPTH.
MD
printf '# Pair project\n\nMethods paragraph for our analysis. See methods.md.\n' > README.md
git add . && git commit -qm "Start methods draft"
echo "Starter repo ready in $T. The owner creates an empty GitHub repo, adds the remote, pushes, and invites the partner."
