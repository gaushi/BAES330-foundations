# Lesson 3 — Config, Logs & Resources

**Goal:** keep settings out of your code, record every job's output and cost, and see how
Snakemake notices when a *parameter* changes.

**Keywords:** `configfile` · `config[...]` · `params` · `log` · `benchmark` · `threads` · `resources`
**Commands:** `--config key=value` · `--list-changes` · `--detailed-summary`

**Prerequisite:** [Lesson 2](02-wildcards-and-dag.md)

---

## 1. Why a config file?

Hard-coding sample names and thresholds in the Snakefile means editing code for every new
dataset. Put **settings** in `config/config.yaml`, keep the **logic** in the Snakefile:

```yaml
# config/config.yaml
samples:
  - sample1
  - sample2
  - sample3
min_length: 100
```
```python
configfile: "config/config.yaml"
# ... later:
config["samples"]        # → ["sample1", "sample2", "sample3"]
config["min_length"]     # → 100
```
The same workflow now runs on another project by swapping the config file — and the config
is a small text file that Git tracks beautifully.

Override a value for one run without editing anything:
```bash
snakemake --cores 2 --config min_length=130
```

## 2. `params` — settings used in the command

```python
rule filter_reads:
    input:  "data/{sample}.fastq"
    output: "results/filtered/{sample}.fastq"
    params:
        min_len = config["min_length"]
    shell:
        "... {params.min_len} ..."
```
Snakemake **records `params`** for each output. If you later change `min_length`, it knows
the existing outputs are stale and re-runs them — **even though no input file changed**.
That's how a parameter change can't silently leave old results lying around.

## 3. Logs and benchmarks

```python
    log:
        "logs/filter_reads/{sample}.log"
    benchmark:
        "benchmarks/{sample}.count.tsv"
```
- `log:` — a file for the job's messages. In the command: `2> {log}`. **Always use it** —
  when sample 47 of 200 fails you'll thank yourself.
- `benchmark:` — Snakemake records run time (and memory, when available) in a TSV: evidence
  for how much to request from a cluster.

Both must use the **same wildcards** as the output.

## 4. `threads` and `resources`

```python
    threads: 4
    resources:
        mem_mb = 8000
    shell:
        "bwa mem -t {threads} ..."
```
- `threads` is how many cores the job *uses* — and Snakemake schedules by it: with
  `--cores 8` it runs at most two 4-thread jobs at once.
- `resources` are other limited things (memory, GPU slots, disk). Cap the total with
  `snakemake --resources mem_mb=32000`. On a cluster they become the job request.

## 5. Seeing *why* things changed

| Command | Tells you |
|---------|-----------|
| `snakemake -n` | The reason for each planned job (e.g. "Params have changed…") |
| `snakemake --list-changes input` | Files whose **input** changed |
| `snakemake --list-changes params` | Files whose **params** changed |
| `snakemake --list-changes code` | Files whose rule **code** changed |
| `snakemake --detailed-summary` | Every output, when it was made, by which rule and command |

### What makes a job run again?

Snakemake compares five things with what it stored at the last run. `snakemake -n` names the one that fired
in the `reason:` line, and `--rerun-triggers` chooses which of them count:

| Trigger | A job re-runs when… |
|---------|---------------------|
| `mtime` | an input is newer than the output (file *times*) |
| `input` | the set of input files changed |
| `params` | a `params:` value changed (Part C) |
| `code` | the rule's own definition (its `shell:` text or `run:` code) changed |
| `software-env` | the conda environment of the rule changed (Lesson 4) |

```bash
snakemake -n --rerun-triggers mtime   # judge by file times only (what Make does)
```

**A trap.** `code` only sees the text *inside the rule*. If a rule runs `python scripts/count.py ...` in its
`shell:`, then editing `scripts/count.py` changes nothing Snakemake looks at, and the next run says
"Nothing to be done". To make a script edit count, list the script as an input:

```python
    input:
        data   = "data/{sample}.txt",
        script = "scripts/count.py"
    shell:
        "python {input.script} {input.data} {output}"
```

---

## Exercise 3

```bash
cd ~/snakemake-practice
mkdir -p config
```

### Part A — Create the config

`config/config.yaml`:
```yaml
samples:
  - sample1
  - sample2
  - sample3
min_length: 100
```

### Part B — A config-driven workflow with logs and benchmarks

Replace `Snakefile` with:

```python
configfile: "config/config.yaml"

rule all:
    input:
        "results/summary.tsv"

rule filter_reads:
    input:
        "data/{sample}.fastq"
    output:
        "results/filtered/{sample}.fastq"
    params:
        min_len = config["min_length"]
    log:
        "logs/filter_reads/{sample}.log"
    threads: 1
    shell:
        """
        awk -v min={params.min_len} '
            NR % 4 == 1 {{ h = $0 }}
            NR % 4 == 2 {{ s = $0 }}
            NR % 4 == 3 {{ p = $0 }}
            NR % 4 == 0 {{ if (length(s) >= min) {{ print h; print s; print p; print $0; kept++ }} total++ }}
            END {{ print "kept", kept, "of", total > "/dev/stderr" }}
        ' {input} > {output} 2> {log}
        """

rule count_reads:
    input:
        "results/filtered/{sample}.fastq"
    output:
        "results/{sample}.read_count.txt"
    benchmark:
        "benchmarks/{sample}.count.tsv"
    shell:
        "echo $(( $(wc -l < {input}) / 4 )) > {output}"

rule summarize:
    input:
        expand("results/{sample}.read_count.txt", sample=config["samples"])
    output:
        "results/summary.tsv"
    shell:
        "for f in {input}; do echo -e \"$(basename $f .read_count.txt)\\t$(cat $f)\"; done > {output}"
```

```bash
rm -rf results                        # fresh start (keep data/ and config/)
snakemake -n
snakemake --cores 2
cat results/summary.tsv
cat logs/filter_reads/sample1.log     # "kept N of 1000"
cat benchmarks/sample1.count.tsv
```

### Part C — A parameter change triggers re-runs

```bash
snakemake --cores 2                   # nothing to do
snakemake -n --config min_length=130  # read the REASONS
snakemake --cores 2 --config min_length=130
cat results/summary.tsv               # fewer reads kept
```
Now change it *back* in the file instead:
```bash
sed -i 's/min_length: 100/min_length: 60/' config/config.yaml
snakemake -n                          # why will jobs run?
snakemake --cores 2
cat results/summary.tsv
```

### Part D — Inspect provenance

```bash
snakemake --list-changes params       # which outputs are affected by param changes?
snakemake --detailed-summary | cut -c1-160
ls .snakemake/metadata | head -3      # one record per output file
```

### Part E — Threads and resources (watch the scheduler)

Make each `filter_reads` job take 3 seconds so you can *see* scheduling: add the line
`sleep 3` as the first line inside its `shell:` triple-quoted block, and keep `threads: 1`.

```bash
rm -rf results logs benchmarks
time snakemake --cores 2              # 3 jobs, 1 thread each, 2 cores → about 2 rounds (~6 s + ~2 s start-up)
```
Now change `threads: 1` to `threads: 2`:
```bash
rm -rf results logs benchmarks
time snakemake --cores 2              # each job fills both cores → 3 rounds (~9 s + start-up)
```
Same work, different timing: Snakemake packs jobs so that the sum of their `threads` never
exceeds `--cores`. (Your times include about 2 seconds of Snakemake's own start-up; the *difference*
between the runs is what matters.)

Finally cap a resource. Add `resources: mem_mb = 600` to `filter_reads` (and set
`threads: 1` again), then:
```bash
rm -rf results logs benchmarks
time snakemake --cores 4 --resources mem_mb=1200   # only 2 jobs fit in memory at a time
```
Remove the `sleep 3` line when you're done.

### On your own

1. Add a second parameter `min_quality` (any number) to the config and pass it to a rule
   `params:` — then change it and watch what re-runs.
2. Put a **log** on `count_reads` too (`log: "logs/count_reads/{sample}.log"`; write
   `echo "counting {wildcards.sample}" > {log}`).
3. Add a per-sample threshold: in the config use
   ```yaml
   min_length:
     sample1: 100
     sample2: 80
     sample3: 120
   ```
   and read it with `params: min_len = lambda wildcards: config["min_length"][wildcards.sample]`.
   Which jobs re-run when you change only `sample2`'s value?
4. Run with `--config samples="[sample1]"` (quote carefully). What changes?

### Questions

1. Why is a config file better than editing the Snakefile for each project?
2. The inputs didn't change in Part C, yet jobs ran. Why?
3. What goes wrong if two jobs write to the **same** log file?
4. What's the difference between `threads` and `--cores`?
5. Why record benchmarks?
6. A teammate edits `scripts/count.py`, which a rule calls from its `shell:`. Why does `snakemake -n` say
   "Nothing to be done", and what do you change in the Snakefile?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. The workflow (logic) stays identical and reusable; only a small data file describing the
   *project* changes. Config files are easy to review and diff in Git, and nothing needs
   re-testing when you only change settings.
2. Snakemake stores each job's `params` in `.snakemake/metadata`. When `min_length` changed,
   the stored params differed from the new ones, so the outputs were declared stale
   ("Params have changed since last execution").
3. They overwrite or interleave each other's output. Logs must contain the wildcards (e.g.
   `{sample}`) so each job has its own file.
4. `threads` is what **one job** needs; `--cores` is the **total** available. Snakemake packs
   jobs so the sum of their threads stays within `--cores`.
5. They give real numbers (time, memory) for the resources you request on a cluster, and
   show which step dominates your pipeline's run time.
6. Snakemake tracks the text of the rule, not the files it mentions inside a shell string, so the script
   is invisible to it. List it under `input:` (and call it as `{input.script}`) and its content is
   tracked like any other input.
7. *(On your own #3)* Only `sample2`'s `filter_reads` and `count_reads` jobs re-run, then `summarize`
   and `all`: the stored parameter for `sample1` and `sample3` is unchanged.
8. *(On your own #4)* Only `summarize` and `all` re-run, and `results/summary.tsv` now lists just `sample1`.
   The per-sample files for the other two stay on disk, because nothing asked for them to go.

</details>

**Previous:** [Lesson 2](02-wildcards-and-dag.md) · **Next:** [Lesson 4 — Environments & provenance](04-environments-and-provenance.md)
