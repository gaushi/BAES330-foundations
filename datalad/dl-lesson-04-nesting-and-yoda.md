# DataLad Lesson 4 — Nested Datasets & the YODA Layout

<!-- flipped -->
> **Flipped class: do this lesson _before_ class** (about 50 min). *Self-study lesson: no class time; a short graded task follows.* Record the **Exercise** with
> asciinema as `<lastname>_dl_L04.cast`, check it with `python3 tools/check_cast.py <file> --expect "datalad subdatasets" --expect "datalad clone" --expect "datalad update"`,
> and submit it on Canvas. Details: [FLIPPED.md](../FLIPPED.md).

**Goal:** build an analysis dataset that *links* its inputs (a reference genome, a raw-data
collection) as subdatasets pinned to exact versions, and run analyses across them.

**Commands:** `datalad create -c yoda` · `datalad clone -d .` · `datalad subdatasets` ·
`datalad get -n` · `datalad update` · `datalad save -r`

**Prerequisite:** [Lesson 3](dl-lesson-03-clone-get-drop.md)

---

## 1. Subdatasets — datasets inside datasets

A **subdataset** is a complete DataLad dataset living in a folder of another one (the
*superdataset*). Under the hood it's a **Git submodule**: the superdataset records only
the subdataset's location and its **exact commit**.

```
ecoli-analysis/                 ← superdataset (your analysis)
├── code/                       ← your scripts (Git)
├── inputs/
│   ├── ref/        ──────────▶ ecoli-ref dataset   @ commit 3f9c…   (pinned!)
│   └── rnaseq/     ──────────▶ rnaseq dataset      @ commit 8a12…   (pinned!)
└── results/                    ← outputs of datalad run (annex/Git)
```

Why this matters for genomics:

| Without subdatasets | With subdatasets |
|---------------------|------------------|
| Copy GRCh38 into every project (3 GB × N) | One reference dataset; each analysis links it |
| `ln -s /shared/refs/hg38.fa` — which version? | The commit pins the exact version |
| Raw data folder grows forever, can't be cloned | Split per run/batch; clone only what you need |
| "Which FASTQs did Figure 3 use?" | `git log` + run record + pinned subdataset commit |

## 2. YODA: a layout that keeps analyses reproducible

**Y**ODA's **O**rganigram on **D**ata **A**nalysis — three principles:

1. **One analysis = one dataset.** Everything needed to reproduce it lives inside.
2. **Inputs are subdatasets** (under `inputs/`), never copies, and are not modified.
3. **Use relative paths only** — so the dataset works wherever it's cloned (laptop, HPC).

`datalad create -c yoda` sets up `code/` (always Git), `README.md`, `CHANGELOG.md`.

## 3. Commands

| Command | What it does |
|---------|--------------|
| `datalad clone -d . <src> inputs/ref` | Clone `<src>` **as a subdataset** of the current dataset (`-d .`) and commit that |
| `datalad create -d . sub` | Create a new, empty subdataset |
| `datalad subdatasets` | List subdatasets (and whether they're installed) |
| `datalad get -n inputs/ref` | **Install** the subdataset (its Git part) without getting content |
| `datalad get inputs/ref/genome.fa.gz` | Installs the subdataset if needed **and** gets the file |
| `datalad save -r` / `status -r` | Work recursively through all subdatasets |
| `datalad update -d inputs/ref --how merge` | Bring a subdataset up to date with its origin |

> In a fresh clone of the superdataset, subdataset folders are **empty** until installed.
> `datalad get` and `datalad run -i inputs/…` install them automatically.

---

## Exercise 4

### Part A — A YODA analysis dataset

```bash
cd ~/datalad-course
datalad create -c yoda ecoli-analysis
cd ecoli-analysis
ls -a
cat code/.gitattributes          # everything in code/ → Git
git log --oneline
```

### Part B — Link the inputs as subdatasets

```bash
datalad clone -d . ../ecoli-ref inputs/ref
datalad clone -d . ../rnaseq    inputs/rnaseq

datalad subdatasets
cat .gitmodules                   # Git submodules, with DataLad IDs
git log --oneline -3              # each clone -d . made a commit
ls -l inputs/ref                  # the genome symlink — content not here yet
```

### Part C — An analysis that spans datasets

GC content of the *E. coli* genome:

```bash
cat > code/gc_content.py <<'EOF'
"""usage: gc_content.py <genome.fa.gz>  → prints GC fraction"""
import gzip, sys
gc = total = 0
with gzip.open(sys.argv[1], "rt") as f:
    for line in f:
        if line.startswith(">"):
            continue
        s = line.strip().upper()
        gc += s.count("G") + s.count("C")
        total += len(s)
print(f"{gc / total:.4f}")
EOF
datalad save -m "Add GC content script" code/

mkdir -p results
datalad run -m "GC content of E. coli K-12" \
    -i inputs/ref/genome.fa.gz \
    -o results/ecoli_gc.txt \
    "python3 code/gc_content.py {inputs} > {outputs}"
cat results/ecoli_gc.txt          # ≈ 0.5079
git log -1                         # input path points INTO the subdataset
```
DataLad fetched `genome.fa.gz` inside the subdataset for you.

### Part D — A fresh clone reproduces everything

```bash
cd ~/datalad-course
datalad clone ecoli-analysis analysis-check
cd analysis-check
ls inputs/ref                      # empty — subdataset not installed
datalad subdatasets                # listed, but not installed

datalad rerun HEAD                 # installs inputs/ref, gets the genome, recomputes
cat results/ecoli_gc.txt
git log --oneline -2               # no new commit → bit-identical result
cd ~/datalad-course && chmod -R u+w analysis-check && rm -rf analysis-check
```

### Part E — Pinned versions: update an input on purpose

The reference dataset gets a new file (say, an annotation). Your analysis keeps using
the **old** version until you decide to update:

```bash
cd ~/datalad-course/ecoli-ref
echo "E. coli K-12 MG1655, RefSeq GCF_000005845.2" > README.md
datalad save -m "Add README"

cd ~/datalad-course/ecoli-analysis
ls inputs/ref                       # no README — still pinned to the old commit
datalad update -d inputs/ref --how merge    # pull the new version into the subdataset
ls inputs/ref                       # README is there
datalad status                      # modified: inputs/ref (dataset)  ← new commit
git diff inputs/ref                 # Subproject commit old → new
datalad save -m "Update E. coli reference to include README"
```
That last commit is the **record that the analysis moved to a new reference version**.

### On your own

1. Use `datalad run` to count reads across `inputs/rnaseq/raw/*.fastq` from inside
   `ecoli-analysis` (re-use `inputs/rnaseq/code/count_reads.sh`!). Look at the run record.
2. Create an empty subdataset for results that will be large:
   `datalad create -d . results/alignments`. What appears in `git log`?
3. Run `datalad status -r` and `datalad save -r -m "..."` after editing a file inside
   `inputs/rnaseq`. How many commits are made, and where? *(Rule 2 of YODA says inputs
   shouldn't be modified — undo afterwards with `git -C inputs/rnaseq reset --hard HEAD~1`
   and `datalad save`.)*
4. Sketch the dataset tree for one of **your** projects: which subdatasets (references,
   raw runs, indices), and where should results go?

### Questions

1. What does the superdataset store about a subdataset?
2. Why are inputs linked as subdatasets instead of copied or symlinked?
3. After a fresh clone, why is `inputs/ref/` empty, and what installs it?
4. You run an analysis, then the reference dataset gets a corrected genome. Does your
   analysis change? What do you do if you *want* the correction?
5. Why does YODA insist on relative paths?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. Its path, where to clone it from (URL + DataLad ID, in `.gitmodules`), and the **exact
   commit** it's at (the Git submodule "gitlink").
2. No duplicated data, **exact version pinning**, and the inputs carry their own history and
   provenance. A symlink to a shared folder records nothing and silently changes when the
   folder changes.
3. Subdatasets are Git submodules: a clone gets only the pointer. `datalad get -n <path>`,
   `datalad get <file inside>`, or a `run`/`rerun` with inputs inside it installs it.
4. No — it stays pinned to the commit it recorded. To adopt the correction:
   `datalad update -d inputs/ref --how merge`, `datalad save`, then `datalad rerun` the
   affected run commits so the results match the new reference.
5. Absolute paths (`/home/you/…`, `/scratch/…`) break on any other machine. Relative paths
   inside the dataset work wherever it's cloned — and the run records stay re-executable.

</details>

**Previous:** [Lesson 3](dl-lesson-03-clone-get-drop.md) · **Next:** [Lesson 5 — Sharing & collaboration](dl-lesson-05-sharing.md)
