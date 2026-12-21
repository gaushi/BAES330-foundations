# Part 3 — DataLad for Genomics: Hands-On Lessons

A practical introduction to **DataLad**: version control for *datasets* — code, data,
and the **record of how every result was made** — built on Git and git-annex.

Every lesson has a short concept section followed by exercises you type in your own
terminal, in the same style as the [Part 1: Git & GitHub](../01_git/README.md) and the
[Part 2: git-annex](../02_git-annex/README.md).

> **In class:** Lessons 1–3 are taught in class. Lessons 4–6 are **self-study**: read the lesson, do the exercises,
> then complete the short task your instructor sets. Recording is optional: see [RECORDING.md](../RECORDING.md).

> **Prerequisite:** Part 1 (Git) (Lessons 1–6) and ideally Part 2 (git-annex).
> DataLad *uses* both underneath — everything you learned still applies, and you can
> always drop down to `git …` or `git annex …` inside a DataLad dataset.

## Lessons

| # | Lesson | You will learn |
|---|--------|----------------|
| 1 | [Your first dataset](dl-lesson-01-first-dataset.md) | `create`, `save`, `status`, the largefiles rule, the **text2git trap** |
| 2 | [Provenance: `datalad run`](dl-lesson-02-run-and-rerun.md) | `run`, `rerun`, `{inputs}`/`{outputs}`, checking reproducibility |
| 3 | [Consuming data](dl-lesson-03-clone-get-drop.md) | `clone`, `get`, `drop`, `download-url`, "data *or* recipe" |
| 4 | [Nested datasets & YODA](dl-lesson-04-nesting-and-yoda.md) | subdatasets, `clone -d .`, the YODA layout, pinning input versions |
| 5 | [Sharing & collaboration](dl-lesson-05-sharing.md) | RIA stores, `create-sibling-ria`, `push`, `update`, GitHub + storage |
| 6 | [Power tools](dl-lesson-06-power-tools.md) | `addurls`, containers, `rerun --since`, Snakemake, HPC tips |
| ⭐ | [Cheat sheet](datalad-cheatsheet.md) | every command from this part on one page |

---

# Introduction: why DataLad for genomics?

## The problem git-annex leaves open

git-annex solved *"where is my data and is it intact?"* But three questions remain in
every genomics project:

1. **"How was this file made?"** — Which script, which parameters, which inputs, which
   version of the reference? A commit message like *"add counts"* doesn't say.
2. **"Which version of the reference / the raw data did I use?"** — GRCh38 patch 13 or 14?
   The FASTQs before or after the re-demultiplexing? Copying the reference into every
   project wastes TBs; symlinking to `/shared/refs/` records nothing.
3. **"Can someone else re-run it?"** — Six months later, a reviewer asks. Or a new student.

## The idea: datasets that know their history *and* their recipes

DataLad adds three things on top of Git + git-annex:

```
 ┌───────────────────────── a DataLad dataset = Git repo + annex ────────────────────────┐
 │                                                                                        │
 │  code/  README  config/          ← Git                                                 │
 │  raw/*.fastq  results/*.bam      ← annex (checksums, get/drop, many storage places)    │
 │                                                                                        │
 │  ① datalad run "…command…"       → commit records the exact command + inputs + outputs │
 │  ② inputs/ref/   (a subdataset)  → another dataset, pinned to an exact version         │
 │  ③ datalad clone / get / push    → one command each, Git + annex handled together      │
 └────────────────────────────────────────────────────────────────────────────────────────┘
```

| Feature | What it means for you |
|---------|-----------------------|
| **① Provenance (`datalad run`)** | Wrap any command — `bwa`, `STAR`, `samtools`, an R script — and DataLad commits its outputs together with a machine-readable record of the command, inputs and outputs. `datalad rerun` re-executes it later. |
| **② Nesting (subdatasets)** | A reference genome, a raw-data collection, or a public dataset becomes a **subdataset** inside your analysis, pinned to an exact commit. No copies — and you know *exactly* which version you used. |
| **③ One interface** | `datalad save` = `git annex add` + `git add` + `git commit`, applying your large-file rules. `datalad push` = `git push` + `git annex copy` to the right places. Works across nested datasets with `-r`. |

## What this gives a genomicist

| Need | How DataLad helps |
|------|-------------------|
| **"How was this BAM made?"** | `git log` shows the exact `datalad run` command, inputs and outputs. |
| **Re-run after a fix** | `datalad rerun <commit>` repeats the exact command. Same checksum → proven reproducible. |
| **Disk quota on scratch** | Drop any `run` output: you keep the *recipe*, so you can regenerate it — or `get` it back from storage. |
| **Shared references** | Each analysis links to a reference *dataset* (GRCh38, GENCODE, an index) as a subdataset — one stored copy, exact version pinned. |
| **Public data** | `download-url` / `addurls` register files with their source URL and checksum; anyone can `get` them later. |
| **Collaboration & publication** | Push to a lab RIA store (plain folders over SSH — HPC friendly); the Git side can live on GitHub. |
| **Software versions** | `datalad containers-run` records *which container image* produced a result. |

## How it compares

| Tool | Focus | Notes |
|------|-------|-------|
| **git-annex** | Where data lives, checksums | DataLad uses it underneath; all annex commands still work |
| **DataLad** | Datasets, nesting, provenance, one-command workflows | Python CLI; popular in neuroimaging, growing in genomics |
| **DVC** | ML pipelines + data cache | Own pipeline format; no nested datasets |
| **Snakemake / Nextflow** | *What* to compute, and in which order | Complementary: run your workflow **inside** `datalad run` (Lesson 6) |

## Honest limits

- **Not a workflow manager.** It records *one* command per `run`; use Snakemake/Nextflow
  for DAGs and parallelism, and wrap them (Lesson 6).
- **Many small files hurt.** 10 000 annexed files per dataset is fine; a million is slow.
  Split big collections into subdatasets (per sample, per run, per batch).
- **Not a compliance tool.** For human/controlled-access data follow your institution's
  rules; never push such content to a public sibling.
- **`datalad run` records, it doesn't sandbox.** If your command reads a file you didn't
  declare (or a tool from `$PATH`), the record is incomplete. Declare inputs; use containers.
- **Windows:** use WSL. Linux and macOS work natively.

---

## Before you start

1. **Install DataLad** (it needs git-annex ≥ 8; conda installs both):
   ```bash
   conda install -c conda-forge datalad            # or: pip install datalad  (+ git-annex separately)
   datalad --version                               # these lessons were tested with 1.8.0
   git annex version | head -1
   ```
   Optional for Lesson 6: `pip install datalad-container`.
2. **Git must be configured** (`user.name`, `user.email`) — see [Part 1 (Git)
   README](../01_git/README.md).
3. Use a filesystem that supports symlinks (any Linux/macOS disk).

## Slides

- [`slides/datalad-intro.pdf`](slides/datalad-intro.pdf): introduction to Part 3.
- [`slides/datalad-session6.pdf`](slides/datalad-session6.pdf): Session 6, activity slides for annex Lessons 3 and 4 and DataLad Lesson 1.
- [`slides/datalad-session7.pdf`](slides/datalad-session7.pdf): Session 7, activity slides for DataLad Lessons 2 and 3 and Snakemake Lesson 1.

## How to work through the lessons

- Type the commands yourself and **read the output** — especially the `git log` after
  every `datalad run`.
- Everything lives in **one practice folder, `~/datalad-course`**, so cleanup is a single
  command (end of Lesson 6). Inside it you'll build:

  | Folder | Role |
  |--------|------|
  | `dnaseq/` | the main dataset ("workstation"), Lessons 1–2 |
  | `laptop/` | a clone of it, Lesson 3 |
  | `ecoli-ref/` | a reference-genome dataset, Lesson 3 |
  | `ecoli-analysis/` | a YODA analysis using both as subdatasets, Lessons 4–6 |
  | `ria-store/`, `collab/` | a lab storage server and a collaborator's clone, Lesson 5 |

- The exercises create small fake FASTQ files (~3 MB each) and download a tiny public
  *E. coli* genome (~1.4 MB) — safe on any laptop. Lessons 3–6 need internet once.
- You'll see `[INFO]` lines from DataLad — they're progress messages, not errors. The
  lines that matter end in `(ok)`, `(notneeded)`, `(impossible)` or `(error)`.
