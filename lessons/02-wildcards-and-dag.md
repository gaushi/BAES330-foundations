# Lesson 2 — Wildcards & the DAG

<!-- flipped -->
> **Flipped class: do this lesson _before_ class** (about 45 min). Record the **Exercise** with
> asciinema as `<lastname>_smk_L02.cast`, check it with `python3 tools/check_cast.py <file> --expect "snakemake -n" --expect "snakemake --cores"`,
> and submit it on Canvas. Details: [FLIPPED.md](../FLIPPED.md).

**Goal:** write one rule that works for *every* sample, collect results, and draw the
workflow Snakemake builds.

**Keywords:** `{sample}` wildcards · `expand()` · `glob_wildcards()` · `run:`
**Commands:** `snakemake --dag` · `--rulegraph` · `--cores N`

**Prerequisite:** [Lesson 1](01-first-rules.md) — `~/snakemake-practice` with
`data/sample1..3.fastq`.

---

## 1. Wildcards: one rule, many samples

Copy-pasting a rule per sample doesn't scale. Instead, put a **wildcard** in the file names:

```python
rule count_reads:
    input:
        "data/{sample}.fastq"
    output:
        "results/{sample}.read_count.txt"
    shell:
        "echo $(( $(wc -l < {input}) / 4 )) > {output}"
```

If you ask for `results/sample2.read_count.txt`, Snakemake matches the pattern, sets
`sample = "sample2"`, and fills in `input = data/sample2.fastq`. **One rule now serves every
sample.**

Rules of the game:
- The **output** pattern decides what wildcards exist; `input` can use only those.
- Every output of a rule must use the **same** wildcards.
- Wildcards match *anything* (`.+`), so keep patterns specific enough to be unambiguous.

## 2. `expand()` — list many files at once

`rule all` has to *ask* for all the files. `expand()` builds the list:

```python
SAMPLES = ["sample1", "sample2", "sample3"]

rule all:
    input:
        expand("results/{sample}.read_count.txt", sample=SAMPLES)
```
This is shorthand for the three explicit file names. (Plain Python: `SAMPLES` is a list.)

## 3. Discovering samples automatically

```python
SAMPLES, = glob_wildcards("data/{sample}.fastq")     # note the comma!
SAMPLES = sorted(SAMPLES)                             # make the order stable
```
`glob_wildcards` looks at the folder and returns every value `{sample}` matches — no list
to maintain. (In Lesson 3 you'll move the list into a config file instead, which is
usually better: it states which samples you *intend* to analyse.)

## 4. Collecting results: a rule with many inputs

```python
rule summarize:
    input:
        counts = expand("results/{sample}.read_count.txt", sample=SAMPLES),
        gcs    = expand("results/{sample}.gc.txt", sample=SAMPLES)
    output:
        "results/summary.tsv"
    run:
        with open(output[0], "w") as out:
            out.write("sample\treads\tgc_fraction\n")
            for sample, c, g in zip(SAMPLES, input.counts, input.gcs):
                out.write(f"{sample}\t{open(c).read().strip()}\t{open(g).read().strip()}\n")
```
- Named inputs (`counts = …`) are accessed as `input.counts`.
- `run:` runs **Python** instead of a shell command; `input`, `output`, `wildcards` are
  available as variables.

## 5. The DAG

Snakemake turns your rules into a **directed acyclic graph**: boxes are jobs, arrows
mean "needs the output of". Independent jobs run **in parallel**:

```
                    ┌─ count_reads (sample1) ─┐
 data/sample1.fastq ┤                         ├─▶ summarize ─▶ all
                    └─ gc_content  (sample1) ─┘
 (same for sample2, sample3 — all six jobs can run at the same time)
```

| Command | Output |
|---------|--------|
| `snakemake --dag \| dot -Tpng > dag.png` | The job graph (one box per job) |
| `snakemake --rulegraph \| dot -Tpng > rulegraph.png` | A compact graph (one box per rule) |

(`dot` comes from Graphviz.)

---

## Exercise 2

```bash
cd ~/snakemake-practice
```

### Part A — Turn your Snakefile into a generic one

Replace `Snakefile` with:

```python
SAMPLES = ["sample1", "sample2", "sample3"]

rule all:
    input:
        "results/summary.tsv"

rule count_reads:
    input:
        "data/{sample}.fastq"
    output:
        "results/{sample}.read_count.txt"
    shell:
        "echo $(( $(wc -l < {input}) / 4 )) > {output}"

rule gc_content:
    input:
        "data/{sample}.fastq"
    output:
        "results/{sample}.gc.txt"
    shell:
        """
        awk 'NR % 4 == 2 {{ total += length($0); gc += gsub(/[GC]/, "") }} END {{ printf "%.3f\\n", gc / total }}' {input} > {output}
        """

rule summarize:
    input:
        counts = expand("results/{sample}.read_count.txt", sample=SAMPLES),
        gcs    = expand("results/{sample}.gc.txt", sample=SAMPLES)
    output:
        "results/summary.tsv"
    run:
        with open(output[0], "w") as out:
            out.write("sample\treads\tgc_fraction\n")
            for sample, c, g in zip(SAMPLES, input.counts, input.gcs):
                out.write(f"{sample}\t{open(c).read().strip()}\t{open(g).read().strip()}\n")
```

```bash
rm -rf results                        # start clean
snakemake -n                          # job table: how many jobs of each rule?
snakemake --cores 3                   # run with up to 3 jobs in parallel
cat results/summary.tsv
```

### Part B — Look at the graph

```bash
snakemake --dag | dot -Tpng > dag.png
snakemake --rulegraph | dot -Tpng > rulegraph.png
```
Open `dag.png` and `rulegraph.png` in an image viewer. How many boxes in each? Why?

### Part C — Incremental re-runs

```bash
snakemake --cores 3                   # nothing to do
printf "@extra\nGGGG\n+\nIIII\n" >> data/sample2.fastq    # change ONE sample
snakemake -n                          # which jobs are planned? (read the reasons!)
snakemake --cores 3
cat results/summary.tsv
```
Only the jobs that depend on `sample2` re-run — plus `summarize` and `all`.

### Part D — Add a new sample

```bash
python3 - <<'EOF'
import random
random.seed(11)
with open("data/sample4.fastq", "w") as f:
    for r in range(500):
        n = random.randint(50, 150)
        f.write(f"@read{r}\n{''.join(random.choice('ACGT') for _ in range(n))}\n+\n{'I'*n}\n")
EOF
snakemake -n                          # nothing planned — why?
```
Now edit the first line of the Snakefile to `SAMPLES = ["sample1", "sample2", "sample3", "sample4"]`:
```bash
snakemake -n                          # how many jobs now?
snakemake --cores 3
cat results/summary.tsv
```

### Part E — Discover samples automatically

Replace the first line of the Snakefile with:
```python
SAMPLES = sorted(glob_wildcards("data/{sample}.fastq").sample)
```
```bash
snakemake -n                          # all up to date?
cp data/sample4.fastq data/sample5.fastq
snakemake -n                          # sample5 is picked up automatically
rm data/sample5.fastq
```

### On your own

1. Add a rule `gc_percent` that reads `results/{sample}.gc.txt` and writes
   `results/{sample}.gc_percent.txt` containing the value ×100 (hint: `awk '{{ print $1*100 }}' {input} > {output}`).
   Add it to the summary table as a fourth column.
2. Run `snakemake --cores 1` vs `--cores 6` on a clean `results/` — compare run times
   (`time snakemake …`). With tiny files, what do you notice?
3. Try requesting a file that no rule can make: `snakemake -n results/nonexistent.txt`.
   Read the error.
4. Break a rule on purpose: give `summarize` an input that uses `{sample}` (e.g. `"results/{sample}.gc.txt"`)
   but keep its output `results/summary.tsv`. What error does Snakemake report?

### Questions

1. What does `expand("results/{sample}.gc.txt", sample=SAMPLES)` produce?
2. Why did Part C re-run only some jobs?
3. In Part D, why was nothing planned before you edited `SAMPLES`?
4. What's the difference between `--dag` and `--rulegraph`?
5. Why can independent samples run in parallel without you writing any parallel code?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. A list of file names, one per sample: `["results/sample1.gc.txt", "results/sample2.gc.txt", …]`.
2. Snakemake compared inputs with outputs: only `sample2`'s data changed, so only the jobs
   depending on it are out of date (its two analysis jobs, then `summarize`, then `all`).
3. `rule all` only requests files for the samples in `SAMPLES`. `sample4.fastq` exists, but
   nobody asked for results from it. Snakemake does only what's *requested*.
4. `--dag` draws every individual **job** (one box per sample × rule); `--rulegraph` draws
   one box per **rule** — much more readable for big workflows.
5. The DAG shows which jobs don't depend on each other. With `--cores N`, Snakemake's
   scheduler runs as many independent jobs at once as the cores allow.
6. *(On your own #4)* Snakemake reports that wildcards in the input cannot be determined
   from the output. A wildcard must appear in a rule's **output**, because Snakemake gets
   its value by matching the requested file name against the output pattern.

</details>

**Previous:** [Lesson 1](01-first-rules.md) · **Next:** [Lesson 3 — Config, logs & resources](03-config-logs-resources.md)
