#!/usr/bin/env bash
# S6 Make it fail on purpose. A workflow where one sample is bad, plus a SLURM profile to REVIEW (not run).
# Usage: setup.sh <target-dir>
set -euo pipefail
T="${1:?usage: setup.sh <target-dir>}"
[ -e "$T" ] && { echo "$T exists; choose a new path"; exit 1; }
mkdir -p "$T"/{data,scripts,profiles/slurm} && cd "$T"
for s in a b c d e f; do printf "x\t%s\n" 1 2 3 4 5 > data/$s.tsv; done
printf 'x\tbad\nx\tNOT_A_NUMBER\n' > data/d.tsv               # sample d is corrupt
cat > scripts/stats.py <<'PY'
import sys
inp, out = sys.argv[1], sys.argv[2]
vals = [float(l.split("\t")[1]) for l in open(inp)]           # fails on a non-number
open(out, "w").write("n=%d sum=%g\n" % (len(vals), sum(vals)))
PY
cat > Snakefile <<'SF'
SAMPLES = list("abcdef")

rule all:
    input: "results/summary.txt"

rule stats:
    input: "data/{s}.tsv"
    output: "stats/{s}.txt"
    log: "logs/stats_{s}.log"
    shell: "python scripts/stats.py {input} {output} 2> {log}"

rule summary:
    input: expand("stats/{s}.txt", s=SAMPLES)
    output: "results/summary.txt"
    shell: "cat {input} > {output}"

# A job that is killed half-way (e.g. by the scheduler, with Snakemake itself killed) leaves a partial output:
rule slow:
    output: "stats/slow.txt"
    shell: "echo partial > {output}; sleep 20; echo finished >> {output}"
SF
cat > profiles/slurm/config.yaml <<'Y'
# DRAFT slurm profile from a labmate. REVIEW it; do not run it.
executor: slurm
jobs: 1000
default-resources:
  slurm_account: baes330
  slurm_partition: campus
  mem_mb: 190000
  runtime: 10080
  cpus_per_task: 56
latency-wait: 5
printshellcmds: true
Y
cat > RUNNING.md <<'MD'
Run on the login node:  snakemake --profile profiles/slurm
MD
# simulate a killed run: SIGKILL Snakemake while "slow" is running, leaving a partial file
( timeout -s KILL 4 snakemake --cores 1 stats/slow.txt >/dev/null 2>&1 || true ) 2>/dev/null
echo "Ready in $T. Open HOMEWORK.md."
