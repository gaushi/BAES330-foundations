# Snakemake for Reproducible Bioinformatics — Hands-On Course

Learn **Snakemake**, the workflow manager that turns a pile of shell commands into a
reproducible, restartable, scalable pipeline.

This course is the fourth part of a series, in the same hands-on style:

1. **Git & GitHub** — version your *code*
2. **git-annex** — version and distribute your *data*
3. **DataLad** — datasets that record *how every result was made*
4. **Snakemake** (this course) — automate the *analysis* itself

> **Prerequisites:** basic Git (commits, branches, remotes) and a Unix shell. Lessons 1–4
> need nothing else. The **DataLad course** (which builds on git-annex) is needed for the
> last lesson. **No bioinformatics software is required** — the
> exercises use `awk`, `wc` and Python on small, fake FASTQ files, so everything runs on a
> laptop in seconds.

## Lessons

| # | Lesson | You will learn |
|---|--------|----------------|
| 1 | [Your first rules](lessons/01-first-rules.md) | `rule`, `input`, `output`, `shell`, dry-runs, what makes Snakemake re-run |
| 2 | [Wildcards & the DAG](lessons/02-wildcards-and-dag.md) | `{sample}`, `expand`, `rule all`, `glob_wildcards`, drawing the workflow |
| 3 | [Config, logs & resources](lessons/03-config-logs-resources.md) | `config.yaml`, `params`, `log`, `benchmark`, `threads`, change detection |
| 4 | [Environments & provenance](lessons/04-environments-and-provenance.md) | `conda:`, containers, reports, `--summary`, `--list-changes` |
| 5 | [Real projects: DataLad & clusters](lessons/05-real-projects.md) | project layout, `include`, `--lint`, `datalad run snakemake`, reproducing from a clone, SLURM profile |
| ⭐ | [Cheat sheet](cheatsheet.md) | every command and directive on one page |

---

# Introduction: why Snakemake for reproducibility?

## "It worked on my machine" is not a result

A typical analysis grows like this:

```bash
fastqc raw/*.fastq.gz
trimmomatic ... > trimmed/s1.fq      # which parameters again?
bwa mem ref.fa trimmed/s1.fq | samtools sort > aligned/s1.bam
Rscript scripts/plot.R               # which version of the BAMs did this use?
```

Months later — or when a reviewer asks for a change — questions pile up:

- *In what order* did I run these commands, with *which parameters*?
- I fixed a parameter. *Which* steps must be re-run? *All* of them?
- Which *version of the software* produced this figure?
- It ran on my workstation — how do I run it on the **cluster**, or give it to a collaborator?
- A job died at step 3 of 200 — how do I continue without starting over?

Shell scripts can answer *some* of these. **Snakemake answers all of them.**

## The idea: describe *what you want*, not *the order to run things*

A Snakemake workflow is a set of **rules**. Each rule says: *"to make these output files, I
need these input files, and I run this command."* Snakemake works out the rest:

```
 raw/s1.fastq ──▶ [filter_reads] ──▶ filtered/s1.fastq ──▶ [count_reads] ──▶ s1.count.txt ──┐
 raw/s2.fastq ──▶ [filter_reads] ──▶ filtered/s2.fastq ──▶ [count_reads] ──▶ s2.count.txt ──┼▶ [summarize] ──▶ summary.tsv
 raw/s3.fastq ──▶ [filter_reads] ──▶ filtered/s3.fastq ──▶ [count_reads] ──▶ s3.count.txt ──┘
```

That graph (a **DAG**: directed acyclic graph) is built automatically from the file names.
From it, Snakemake can:

| Snakemake gives you… | …which solves |
|---|---|
| **Automatic ordering & parallelism** | No hand-written order; independent samples run at the same time |
| **Only re-runs what's out of date** | Change one input, parameter or script → only the affected steps re-run |
| **Provenance built in** | The exact command, parameters, and code of every output are recorded |
| **Config separated from code** | Same workflow, different `config.yaml` — no editing of the pipeline |
| **Per-rule software environments** | `conda:` / containers pin each tool's version — "which version?" has an answer |
| **Logs & benchmarks per job** | Debugging a failed sample takes minutes, not days |
| **Resumable** | A crashed run continues where it stopped |
| **Same workflow, laptop → cluster → cloud** | Add a *profile* (SLURM, …); the Snakefile doesn't change |
| **Self-documenting reports** | `--report` produces an HTML report with the workflow, code and results |

## How it fits with Git and git-annex

Reproducibility has **five ingredients**, and each tool owns one:

| Ingredient | Tool | Question it answers |
|-----------|------|---------------------|
| **Code** (scripts, Snakefile, config) | **Git** | *Which version of the analysis?* |
| **Data** (FASTQ, references, results) | **git-annex** | *Which exact bytes? Where are copies?* |
| **Provenance** (what was run, when, on what) | **DataLad** (`datalad run`) | *Which command produced this commit's results?* |
| **Workflow** (steps and their order) | **Snakemake** | *How do inputs become outputs?* |
| **Software** (tools and versions) | **conda / containers** (declared in Snakemake) | *With which program versions?* |

A single Git commit then pins **everything**: the pipeline, its configuration, the
environment definitions, and (via annex checksums) the exact data. Clone it anywhere →
`datalad get` the data → `snakemake --cores N` (or `datalad rerun`) → get the same results.

**DataLad and Snakemake are complementary.** DataLad records *one command* per commit but
knows nothing about steps; Snakemake knows the whole DAG but not the Git history. In
Lesson 5 you wrap the whole pipeline in `datalad run "snakemake --cores N"` and get both.

## How it compares

| | Snakemake | Nextflow | Shell script / Make |
|---|---|---|---|
| Language | Python-flavoured, rule-based | Groovy-based DSL, dataflow | Bash / Make syntax |
| Strength | Readable, Python everywhere, file-based logic | Large community pipelines (nf-core), strong cloud/containers | Ubiquitous, no install |
| Learning curve | Gentle if you know Python/Make | Moderate | Low, but doesn't scale |
| Re-run only what changed | ✅ built in | ✅ (`-resume`) | Make: yes (timestamps only) |
| Cluster / cloud | Executor plugins (SLURM, …) | Built in | Manual |

Both Snakemake and Nextflow are respected, widely-used choices — pick one and learn it
well. This course teaches Snakemake.

## Honest limits

- **A workflow manager does not make science reproducible by itself.** You still need to
  pin software versions, fix random seeds, record reference-data versions, and keep
  data and code under version control (Parts 1–3 of this series!).
- **File-name-based thinking takes practice.** Wildcards feel strange for the first hour,
  then become second nature.
- **Heavy tools still need heavy machines.** Snakemake schedules your jobs; it doesn't make
  `STAR` use less RAM.

---

## How this course runs (flipped classroom)

You do each lesson **before** class and **record your terminal** with asciinema; you
submit the `.cast` file on Canvas. Class time is for troubleshooting and harder variants of the
exercises. **Read [FLIPPED.md](FLIPPED.md) first**: it explains the routine, how to record, how to check
your recording with `tools/check_cast.py`, how to submit on Canvas, and the file name and time for every lesson.

## Before you start

### Install Snakemake

The recommended way is a dedicated **conda/mamba environment**, which also installs
everything needed for reports:

```bash
mamba create -n snakemake -c conda-forge -c bioconda snakemake
conda activate snakemake
snakemake --version
```

- Lesson 4 uses per-rule conda environments, which need a **recent conda or mamba**
  (Snakemake 9 requires conda ≥ 24.7.1). Check with `conda --version`; install
  [Miniforge](https://github.com/conda-forge/miniforge) if yours is older.
- Alternative: `python3 -m venv smk && smk/bin/pip install snakemake pygments` (needs Python ≥ 3.11).
- **DataLad** (Lesson 5 only): `pip install datalad` or `conda install -c conda-forge datalad`
  (plus git-annex; see the DataLad course README). Tested with DataLad 1.8.
- **Graphviz** (`dot`) draws workflow diagrams: `sudo apt install graphviz` or `conda install graphviz`.

These lessons were written against **Snakemake 9.x**. Most things work on 8.x too.

### How to work through the lessons

- Type the commands yourself, read the output — **especially the "reason" Snakemake gives
  for every job**.
- Lessons 1–4 share one practice folder, `~/snakemake-practice`, and build on each other.
  Lesson 5 starts a fresh DataLad dataset, `~/snakemake-project`.
- **Always do a dry run (`-n`) first** — it's free and shows exactly what would happen.
- Each lesson ends with *On your own* tasks and *Questions*; answers are hidden at the bottom.
- **Flipped classroom:** you record each lesson with asciinema and submit it on Canvas; see [FLIPPED.md](FLIPPED.md).
