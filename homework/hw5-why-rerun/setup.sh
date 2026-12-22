#!/usr/bin/env bash
# S5 Why did it re-run? A finished Snakemake project that was then changed in five ways. Needs snakemake.
# Usage: setup.sh <target-dir>
set -euo pipefail
T="${1:?usage: setup.sh <target-dir>}"
[ -e "$T" ] && { echo "$T exists; choose a new path"; exit 1; }
mkdir -p "$T"/{data,scripts} && cd "$T"
for s in s1 s2 s3; do for i in $(seq 1 $(( ${s#s} * 3 ))); do echo "read$i $(( RANDOM % 300 ))"; done > data/$s.txt; done
cat > config.yaml <<'Y'
samples: [s1, s2, s3]
min_value: 100
Y
cat > scripts/count.py <<'PY'
import sys
inp, out, cut = sys.argv[1], sys.argv[2], int(sys.argv[3])
n = sum(1 for l in open(inp) if int(l.split()[1]) >= cut)
open(out, "w").write("%d\n" % n)
PY
cat > Snakefile <<'SF'
configfile: "config.yaml"

rule all:
    input: "results/merged.tsv"

rule count:
    input: "data/{sample}.txt"
    output: "counts/{sample}.txt"
    params: cut=config["min_value"]
    shell: "python scripts/count.py {input} {output} {params.cut}"

rule merge:
    input: expand("counts/{sample}.txt", sample=config["samples"])
    output: "results/merged.tsv"
    run:
        with open(output[0], "w") as o:
            for f in input:
                o.write(f.split("/")[1].replace(".txt", "") + "\t" + open(f).read())
SF
snakemake --cores 1 -q >/dev/null 2>&1
sleep 1.1
# the five changes
sed -i 's/min_value: 100/min_value: 150/' config.yaml                       # 1 parameter changed
echo "# counts reads >= cut" >> scripts/count.py                              # 2 script edited
touch data/s2.txt                                                           # 3 input touched (same content)
rm counts/s3.txt                                                            # 4 an output deleted
sed -i 's/samples: \[s1, s2, s3\]/samples: [s1, s2, s3, s4]/' config.yaml   # 5 new sample...
echo "read1 400" > data/s4.txt                                              #   ...with data
echo "Ready in $T. Open HOMEWORK.md."
