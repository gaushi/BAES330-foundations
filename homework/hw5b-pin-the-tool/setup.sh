#!/usr/bin/env bash
# HW5b Pin the tool: a small Snakemake workflow whose software is NOT pinned. Needs snakemake and conda >= 24.7.1.
# Usage: setup.sh <target-dir>
set -euo pipefail
T="${1:?usage: setup.sh <target-dir>}"
[ -e "$T" ] && { echo "$T exists; choose a new path"; exit 1; }
mkdir -p "$T"/{data,envs} && cd "$T"
python3 - <<'PY'
import random
random.seed(5)
for name, n in (("a", 300), ("b", 500)):
    with open(f"data/{name}.fastq", "w") as f:
        for r in range(n):
            L = random.randint(40, 120)
            f.write(f"@{name}{r}\n{''.join(random.choice('ACGT') for _ in range(L))}\n+\n{''.join(random.choice('5<AFI') for _ in range(L))}\n")
PY
cat > config.yaml <<'Y'
samples: [a, b]
Y
cat > envs/seqtk.yaml <<'Y'
channels:
  - conda-forge
  - bioconda
dependencies:
  - seqtk
Y
cat > Snakefile <<'SF'
configfile: "config.yaml"

rule all:
    input: "results/summary.tsv"

rule stats:
    input: "data/{sample}.fastq"
    output: "results/{sample}.fqchk.txt"
    conda: "envs/seqtk.yaml"
    shell: "seqtk fqchk {input} > {output}"

rule summary:
    input: expand("results/{sample}.fqchk.txt", sample=config["samples"])
    output: "results/summary.tsv"
    shell: "head -qn 1 {input} > {output}"
SF
echo "Ready in $T. Open HOMEWORK.md."
