#!/usr/bin/env bash
# S1 Rescue mission: builds a repo with three problems. Usage: setup.sh <target-dir>
set -euo pipefail
T="${1:?usage: setup.sh <target-dir>}"
[ -e "$T" ] && { echo "$T exists; choose a new path"; exit 1; }
mkdir -p "$T" && cd "$T"
git init -q -b main
git config user.name "Rescue Bot"; git config user.email "bot@example.com"
echo "# Soil microbiome pipeline" > README.md
printf 'sample\treads\nS1\t1200\nS2\t980\n' > counts.tsv
git add . && git commit -qm "Start project"
# problem 1: a (fake) credential committed
printf 'NCBI_API_KEY=FAKE-0123456789abcdef-not-real\nDB_PASSWORD=fake-hunter2\n' > .env
git add .env && git commit -qm "Add settings"
# problem 2: valuable work, then lost by reset --hard
printf 'sample\treads\nS1\t1200\nS2\t980\nS3\t1510\nS4\t770\n' > counts.tsv
cat > analyse.py <<'PY'
import csv
rows = list(csv.DictReader(open("counts.tsv"), delimiter="\t"))
print("mean reads:", sum(int(r["reads"]) for r in rows) / len(rows))
PY
git add . && git commit -qm "Add S3, S4 and analysis script"
git reset -q --hard HEAD~1
# problem 3: conflict markers left in a file and committed by accident
cat > notes.md <<'MD'
# Notes
<<<<<<< HEAD
Use 16S V4 primers.
=======
Use 16S V3-V4 primers.
>>>>>>> alice-notes
MD
git add notes.md && git commit -qm "Merge notes"
echo "Rescue repo ready in $T. Open HOMEWORK.md."
