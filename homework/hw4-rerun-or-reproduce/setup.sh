#!/usr/bin/env bash
# S4 Re-run or reproduce? A DataLad dataset with four recorded runs, each with a different flaw.
# Usage: setup.sh <target-dir>      Needs datalad + git-annex.
set -euo pipefail
T="${1:?usage: setup.sh <target-dir>}"
[ -e "$T" ] && { echo "$T exists; choose a new path"; exit 1; }
export GIT_AUTHOR_NAME=Bot GIT_AUTHOR_EMAIL=bot@example.com GIT_COMMITTER_NAME=Bot GIT_COMMITTER_EMAIL=bot@example.com
datalad create -c text2git -c yoda "$T" >/dev/null && cd "$T"
mkdir -p data code results
printf 'sample\tgroup\treads\nS1\tA\t1200\nS2\tA\t980\nS3\tB\t1510\nS4\tB\t770\nS5\tB\t40\n' > data/raw.tsv
printf '500\n' > data/min_reads.txt
cat > code/count.py <<'PY'
import csv, collections
c = collections.Counter(r["group"] for r in csv.DictReader(open("data/raw.tsv"), delimiter="\t"))
open("results/per_group.tsv", "w").write("group\tn\n" + "".join("%s\t%d\n" % kv for kv in sorted(c.items())))
PY
cat > code/filter.py <<'PY'
import csv
cut = int(open("data/min_reads.txt").read())          # <- read from a file
rows = [r for r in csv.DictReader(open("data/raw.tsv"), delimiter="\t") if int(r["reads"]) >= cut]
open("results/kept.tsv", "w").write("sample\n" + "".join(r["sample"] + "\n" for r in rows))
PY
cat > code/stamp.py <<'PY'
import time
open("results/report.txt", "w").write("Report generated at %s\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
PY
cat > code/mean.py <<'PY'
import csv
rows = list(csv.DictReader(open("data/raw.tsv"), delimiter="\t"))
open("results/mean.txt", "w").write("mean reads: %.1f\n" % (sum(int(r["reads"]) for r in rows) / len(rows)))
PY
datalad save -m "Add data and code" >/dev/null
# Run 1: properly declared
datalad run -m "RUN1 count samples per group" -i data/raw.tsv -o results/per_group.tsv "python3 code/count.py" >/dev/null
# Run 2: UNDECLARED input (min_reads.txt is read but not listed)
datalad run -m "RUN2 filter low-read samples" -i data/raw.tsv -o results/kept.tsv "python3 code/filter.py" >/dev/null
# Run 3: not deterministic (timestamp)
datalad run -m "RUN3 write report" -o results/report.txt "python3 code/stamp.py" >/dev/null
sleep 1
# Run 4: properly declared, but its input changes afterwards
datalad run -m "RUN4 mean reads" -i data/raw.tsv -o results/mean.txt "python3 code/mean.py" >/dev/null
# Later someone edits inputs (and saves)
printf 'sample\tgroup\treads\nS1\tA\t1200\nS2\tA\t980\nS3\tB\t1510\nS4\tB\t770\nS5\tB\t40\nS6\tA\t2000\n' > data/raw.tsv
printf '1000\n' > data/min_reads.txt
datalad save -m "Update data: add S6, raise cutoff to 1000" >/dev/null
echo "Ready in $T. Open HOMEWORK.md."
