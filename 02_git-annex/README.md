# Part 2 — git-annex for Bioinformatics: Hands-On Lessons

A practical introduction to **git-annex**: Git for the files Git can't handle — FASTQ,
BAM/CRAM, VCF, reference genomes, indices, and every other multi-gigabyte file in a
bioinformatics project.

Every lesson has a short concept section followed by exercises you type in your own
terminal, in the same style as the [Part 1: Git & GitHub](../01_git/README.md).

> **Prerequisite:** Part 1 (Git), at least Lessons 1–6 (commits, branches, remotes).
> git-annex *extends* Git — you'll use all the same commands, plus `git annex …`.

## Lessons

| # | Lesson | You will learn |
|---|--------|----------------|
| 1 | [Your first annex repository](annex-lesson-01-first-annex-repo.md) | `init`, `add`, how files become symlinks, `whereis` |
| 2 | [Copies: get, drop & sync](annex-lesson-02-copies-get-drop.md) | `get`, `drop`, `list`, `numcopies`, `sync` |
| 3 | [Storage & data integrity](annex-lesson-03-storage-and-integrity.md) | special remotes, `copy`, `fsck`, surviving corruption |
| 4 | [Working with real data](annex-lesson-04-working-with-data.md) | `unlock`, metadata, `addurl` for references, project layout |
| ⭐ | [Cheat sheet](annex-cheatsheet.md) | every command from this part on one page |

## Slides

- [`slides/annex-intro.pdf`](slides/annex-intro.pdf): the whole of Part 2 (this introduction as slides, with diagrams; 22 slides).
- [`slides/annex-session5.pdf`](slides/annex-session5.pdf): Session 5, activity slides for Lessons 1 and 2.
- The Session 4 Git deck, [`../01_git/slides/git-session4.pdf`](../01_git/slides/git-session4.pdf), ends with the first slides of this introduction (the idea and the Teasdale et al. example, no typing).

---

# Introduction: why git-annex for bioinformatics?

## The problem: Git was built for text, bioinformatics is mostly *big binary data*

A typical genomics project looks like this:

| Kind of file | Typical size |
|--------------|--------------|
| Raw reads (FASTQ.gz), one sample | 1–50 GB |
| Alignments (BAM/CRAM), one sample | 5–100 GB |
| Reference genome (human GRCh38) | ~3 GB |
| Aligner index (STAR, BWA, …) | 5–30 GB |
| Variant calls (VCF.gz), cohort | 1–100 GB |
| Single-cell matrices, images, … | GBs |
| **Your scripts, configs, notebooks** | **kilobytes** |

You want the *scripts* under version control — and you want to be able to say, exactly,
**"this result came from this code run on this data."** But if you put the data in plain
Git:

- **Every clone gets every version of every file.** Cloning the project means downloading
  *all* the data ever committed — on a laptop, that's impossible.
- **History bloats forever.** Commit a 20 GB BAM, delete it next week — it's still in
  `.git/`, still downloaded by everyone.
- **Hosting limits:** GitHub warns above 50 MB and rejects files above 100 MB.
- **Git is slow** on huge binary files, and can't meaningfully diff them anyway.

The usual workaround — *"data lives in some folder on the cluster, code in Git"* — creates
a different mess: `final_v2_REAL_fixed.bam`, no checksums, no record of which copy is where,
and "which FASTQs did this figure use?" becomes archaeology.

## The idea: track *where data is and what it is*, not the data itself

git-annex keeps **Git for the small stuff** and adds a layer that tracks big files by
**checksum**:

```
   Git repository (tiny, KBs)                    Annex storage (huge, GBs–TBs)
 ┌───────────────────────────────┐             ┌──────────────────────────────┐
 │ scripts/, Snakefile, README   │             │ laptop    (only what you need)│
 │ raw/sample1.fastq  ──symlink──┼──points to─▶│ HPC scratch                   │
 │ raw/sample2.fastq  ──symlink──┼─  a content │ lab server                    │
 │ results/aligned.bam─symlink───┼─  checksum  │ S3 / Glacier / external drive │
 └───────────────────────────────┘             └──────────────────────────────┘
        git-annex branch: "which repository holds which checksum"
```

- The files appear in your folders under normal names, but Git only stores a **tiny symlink**
  whose target is the file's **SHA-256 checksum** (e.g. `SHA256E-s3213890--a77f60…`).
- The actual content lives elsewhere — in `.git/annex/objects` locally and in as many other
  places as you choose.
- A special `git-annex` branch records **which repositories hold which content**, so you can
  always ask: *"where is this file?"*

## What this gives a bioinformatician

| Need | How git-annex helps |
|------|---------------------|
| **Clone a project without downloading 2 TB** | A clone is only the symlinks (KBs). `git annex get <file>` fetches just what you need, when you need it. |
| **Data on many machines** (laptop, HPC login node, scratch, lab server, S3, tape, USB drive) | One repo, many *remotes*. `git annex whereis` shows which machine holds each file. |
| **HPC disk quotas** | `git annex drop` regenerable intermediates (BAMs) to free scratch space — then `get` them back later. The record of them is never lost. |
| **Never lose the only copy** | `numcopies` makes `drop` **refuse** unless enough other copies verifiably exist. |
| **Detect corruption & verify transfers** | Every file has a checksum. `git annex fsck` re-verifies your data — bit rot, interrupted copies, and bad drives are caught. |
| **Reproducibility** | A Git commit pins the exact *checksum* of every input and output. Check out an old commit → get the exact old data. |
| **Public reference data** | `git annex addurl` records "this file is at this URL" with its checksum — fetch genomes on demand, nothing duplicated. |
| **Sample metadata** | Attach key-value metadata (`population=north`, `collected=2025`) to files and query it. |
| **Any storage, no central server** | Special remotes for S3, Glacier, rsync/SSH, WebDAV, plain directories, and more — with optional **encryption**. |
| **Works offline & is decentralized** | It's just Git. Any repo can sync with any other. |

## How it compares

| Tool | Where the big files go | Strengths | Trade-offs |
|------|-----------------------|-----------|------------|
| **Plain Git** | Into `.git` | Simple | Everything above breaks down beyond ~100 MB |
| **Git LFS** | One central LFS server | Easy, GitHub-integrated | Needs server support & quota; single central store; no "where's my copy?" tracking |
| **DVC** | Cloud/remote cache | Pipeline definitions, Python-friendly | Tied to its own pipeline model; one cache remote at a time is typical |
| **git-annex** | Any number of storage back-ends | Most flexible: multi-location, checksums, partial checkouts, offline, encryption | Steeper learning curve; symlinks need care on Windows; not a workflow engine |
| **DataLad** | Uses git-annex underneath | Adds datasets, nesting, and provenance (`datalad run`) — popular in neuroimaging | An extra layer on top of what you'll learn here — see the [Part 3: DataLad](../03_datalad/README.md) |

git-annex is **not** a pipeline manager. Pair it with **Snakemake** or **Nextflow**: they
decide *what to compute*; git-annex decides *where the data lives and what version it is*.

## A real example: Teasdale et al. (2025)

The code-and-data repository for **Teasdale *et al.* (2025), *Cell Host & Microbe***
([`coevolutionlab/teasdale-2025-public`](https://github.com/coevolutionlab/teasdale-2025-public),
archived on Zenodo, DOI [10.5281/zenodo.15828128](https://doi.org/10.5281/zenodo.15828128)) is a git-annex repository
on GitHub. Readers work only with the GitHub repository: it holds the code, the symlinks and the `git-annex` branch, which
point git-annex to an **S3 bucket on mpcdf-s3** where the large data files are. So after cloning, `git annex get` on a folder
fetches the files from the bucket by way of the repository, and `git annex fsck` then checks them. Its [`git-annex.md`](https://github.com/coevolutionlab/teasdale-2025-public/blob/main/git-annex.md)
is a good short example of how to hand annexed data to readers. (The sequencing reads and genomes are also deposited in ENA, project PRJEB91362.)

## Honest limits

- **GitHub does not store annexed file content** — only the small symlinks and the
  `git-annex` metadata branch. The content goes to *other* storage (a server, S3, a
  directory…). Lesson 3 shows how.
- **Not a compliance tool.** For patient or controlled-access data, annex doesn't make
  anything legally safe. Follow your institution's rules, never push such data to a public
  remote, and use encrypted special remotes where appropriate.
- **Locked files are read-only symlinks.** Tools that edit files in place must be pointed
  at *unlocked* copies (Lesson 4). Output written to a new file is no problem.
- **Windows:** use WSL, or git-annex's "adjusted branches". Linux and macOS work natively.

## How it works in one picture (you'll see this for real in Lesson 1)

```
$ ls -l raw/
sample1.fastq -> ../.git/annex/objects/2q/P0/SHA256E-s3213890--a77f60…/SHA256E-s3213890--a77f60…
                                                  └── size ──┘   └── checksum ──┘
```
- **key** = backend + size + checksum → identical content always has the identical key
  (so duplicates are stored once, and corruption is detectable).
- **Locked** (the default): the file is a read-only symlink; the content can't be modified
  by accident.

---

## Before you start

1. **Install git-annex** and check:
   ```bash
   git annex version
   ```
   Install options: `sudo apt install git-annex`, `conda install -c conda-forge git-annex`,
   `brew install git-annex`, or a standalone build from <https://git-annex.branchable.com/install/>.
2. **Git must be configured** (`user.name`, `user.email`) — see [Part 1 (Git)
   README](../01_git/README.md).
3. Use a filesystem that supports symlinks (any Linux/macOS disk). Some HPC parallel
   filesystems handle many small symlinks slowly — keep annex repos per-project, not one
   giant repo for everything.

## How to work through the lessons

- Type the commands yourself and **read the output** — especially `ls -l` and `whereis`.
- All lessons use three folders in your home directory: `~/annex-practice` (the main repo,
  "workstation"), `~/annex-laptop` (a second copy), and `~/annex-backup` (a storage
  folder). They build on each other; a cleanup block is at the end of Lesson 4.
- The exercises create small *fake* sequencing files (a few MB) — safe on any laptop.
- Recording your session with asciinema works exactly as in Part 1 (Git).

> Recording is optional: see [RECORDING.md](../RECORDING.md).
