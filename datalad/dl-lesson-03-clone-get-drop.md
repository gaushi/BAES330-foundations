# DataLad Lesson 3 — Consuming Data: clone, get, drop

<!-- flipped -->
> **Flipped class: do this lesson _before_ class** (about 40 min). Record the **Exercise** with
> asciinema as `<lastname>_dl_L03.cast`, check it with `python3 tools/check_cast.py <file> --expect "datalad clone" --expect "datalad get" --expect "datalad drop"`,
> and submit it on Canvas. Details: [FLIPPED.md](../FLIPPED.md).

**Goal:** clone a dataset without its data, fetch only what you need, free space safely,
regenerate results from their recipe, and register public data by URL.

**Commands:** `datalad clone` · `datalad get` · `datalad drop` · `datalad siblings` ·
`datalad download-url`

**Prerequisite:** [Lesson 2](dl-lesson-02-run-and-rerun.md)

---

## 1. Cloning is cheap — data comes on demand

`datalad clone` = `git clone` + `git annex init` (+ DataLad setup). You get every file
*name*, every commit and every run record — but **no annexed content**:

```
laptop/raw/sample1_R1.fastq  →  ../.git/annex/objects/…   (broken symlink: content not here)
```

| Command | git-annex equivalent | What it does |
|---------|----------------------|--------------|
| `datalad clone <src> [<dir>]` | `git clone` + `git annex init` | Clone a dataset (path, URL, SSH, RIA…) |
| `datalad get <path>` | `git annex get` | Fetch content (files or whole directories) |
| `datalad drop <path>` | `git annex drop` | Remove local content — **only if a copy verifiably exists elsewhere** |
| `datalad siblings` | `git remote -v` | List the other copies this dataset knows about |

> A sibling is DataLad's word for a remote.

## 2. Data *or* recipe

After `datalad run`, every output can come back in two ways:

```
                        ┌── datalad get    (download a stored copy)
results/x.bam missing ──┤
                        └── datalad rerun  (recompute from the recorded command)
```
On an HPC scratch disk with a quota, this is the key idea: intermediate files are
**disposable**, because the recipe is in Git.

## 3. `drop` is safe by default

`datalad drop` refuses if it can't verify that enough other copies exist (git-annex's
`numcopies`, default 1). If this is the **only** copy:

```
drop(error): … [unsafe; Could not verify the existence of the 1 necessary copy.]
```
You *can* override with `--reckless availability` — only do it for data you can
regenerate with `datalad rerun`, never for raw data.

## 4. Data from the web: `datalad download-url`

```bash
datalad download-url -m "msg" -O ref/genome.fa.gz <URL>
```
downloads the file, saves it, **and records the URL** as a source. Any clone can later
`datalad get` it straight from the web — you never have to host public references yourself.

---

## Exercise 3

### Part A — Clone the dataset as "laptop"

```bash
cd ~/datalad-course
datalad clone rnaseq laptop
cd laptop

ls -l raw                           # symlinks are there...
head -2 raw/sample1_R1.fastq        # ...but the content is not
du -sh .git                         # tiny
git log --oneline                   # full history, including run records
datalad siblings                    # here + origin (the rnaseq folder)
datalad status --annex all          # how much is present vs. total?
```

### Part B — Get and drop

```bash
datalad get raw/sample1_R1.fastq
head -2 raw/sample1_R1.fastq        # works now
git annex whereis raw/sample1_R1.fastq    # 2 copies: origin + here

datalad get raw/                    # a whole directory
datalad status --annex all

datalad drop raw/sample2_R1.fastq   # OK — origin still has it
git annex whereis raw/sample2_R1.fastq
```

### Part C — Data or recipe: regenerate a result

```bash
ls -lL results/sample1.sub10k.fastq       # not present in this clone
git log --oneline --grep "Subsample"      # find the run commit

datalad rerun <that-commit>               # recomputes it (fetching inputs if needed)
ls -lL results/sample1.sub10k.fastq       # present again
git log --oneline -2                      # no new commit: identical checksum!
```

### Part D — When drop refuses

Make an output that exists **only** in the laptop clone:

```bash
datalad run -m "Convert sample3 FASTQ to FASTA" \
    -i raw/sample3_R1.fastq -o results/sample3.fa \
    "sed -n '1~4s/^@/>/p;2~4p' {inputs} > {outputs}"
head -4 results/sample3.fa
datalad drop results/sample3.fa                          # refused — the only copy
datalad drop --reckless availability results/sample3.fa  # OK: we have the recipe
datalad rerun HEAD                                       # and it's back
```
*(`1~4` / `2~4` are GNU sed "every 4th line" addresses — Linux. On macOS use `gsed`.)*

### Part E — A reference-genome dataset from a URL

We'll build a separate dataset for the *E. coli* K-12 MG1655 reference (1.4 MB) — it
becomes an input for the analysis in Lesson 4.

```bash
cd ~/datalad-course
datalad create -c text2git ecoli-ref    # OK here: big files will all be .gz (binary)
cd ecoli-ref
datalad download-url -m "E. coli K-12 MG1655 genome (NCBI RefSeq)" -O genome.fa.gz \
  "https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/005/845/GCF_000005845.2_ASM584v2/GCF_000005845.2_ASM584v2_genomic.fna.gz"

ls -l
git annex whereis genome.fa.gz      # here AND web (with the URL)
zcat genome.fa.gz | head -1
git log -1
```
> If NCBI is unreachable, use any public file > 100 kB.

### On your own

1. In `laptop`, `datalad drop raw/` and then `datalad run` the read counting from Lesson 2
   on all samples. Does it fetch the inputs by itself?
2. In `ecoli-ref`: `datalad drop genome.fa.gz`. Why is that allowed even though this is the
   only *repository* that has it? Then `datalad get` it — from where?
3. What happens if you `datalad drop` a file that is in **Git** (e.g. `README.md`)?
4. In `laptop`, run `git annex whereis results/` — which results exist where?

### Questions

1. What does a fresh `datalad clone` contain, and what not?
2. Explain "data or recipe" in one sentence.
3. Why did `datalad rerun` in Part C not create a commit?
4. When is `--reckless availability` acceptable?
5. Why is `download-url` better than `wget` followed by `datalad save`?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. All of Git: every commit, every file name, run records, small files, the `git-annex`
   branch (where everything is). **Not** the annexed content — you `get` what you need.
2. Every `datalad run` output can be either downloaded from a sibling with `get` or
   recomputed from its recorded command with `rerun`.
3. The recomputed file had the same content → the same annex key → nothing changed in Git.
4. Only for files you can **regenerate** (run outputs whose inputs are safe elsewhere), or
   that exist on the web. Never for raw data, never with nothing else to fall back on.
5. `download-url` records the **source URL** in the annex, so the content can be dropped and
   re-fetched by anyone, and the commit documents where the data came from. With `wget` +
   `save`, the URL is lost and your copy is the only one.
6. *(On your own #1)* Yes — `datalad run` gets declared inputs automatically.
   *(#2)* The `web` counts as a copy. *(#3)* Nothing to drop — Git files are always present.

</details>

**Previous:** [Lesson 2](dl-lesson-02-run-and-rerun.md) · **Next:** [Lesson 4 — Nested datasets & YODA](dl-lesson-04-nesting-and-yoda.md)
