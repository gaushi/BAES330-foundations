# Annex Lesson 1 — Your First Annex Repository

<!-- flipped -->
> **Flipped class: do this lesson _before_ class** (about 30 min). Record the **Exercise** with
> asciinema as `<lastname>_annex_L01.cast`, check it with `python3 tools/check_cast.py <file> --expect "git annex init" --expect "git annex add" --expect "git annex whereis"`,
> and submit it on Canvas. Details: [FLIPPED.md](../FLIPPED.md).

**Goal:** create a git-annex repository, add large files, and understand what git-annex
puts in Git versus what it keeps aside.

**Commands:** `git annex init` · `git annex add` · `git annex whereis` · `git annex info` ·
`git annex config`

**Prerequisite:** the [introduction](README.md) and a working `git annex version`.

---

## 1. The big picture

A **git-annex repository is an ordinary Git repository** plus:

1. an **annex content store** at `.git/annex/objects/` — where file *contents* live, named
   by checksum;
2. a **`git-annex` branch** — a hidden Git branch that records which repository holds which
   content (you never commit to it by hand);
3. **symlinks** in your working tree for each annexed file, pointing into the content store.

```
 raw/sample1.fastq  ──symlink──▶  .git/annex/objects/…/SHA256E-s3213890--a77f60…
 (committed to Git: ~200 bytes)    (content: 3 MB, GBs in real life — NOT in Git history)
```

## 2. Commands

| Command | What it does |
|---------|--------------|
| `git annex init "name"` | Turns a Git repo into an annex repo and gives *this* copy a human-readable name |
| `git annex add <path>` | Moves content into the annex, replaces the file with a symlink, stages the symlink |
| `git annex whereis <file>` | Lists every repository known to hold the file's content |
| `git annex info` | Summary: repositories, sizes, free disk space |
| `git annex config --set annex.largefiles '<rule>'` | Sets a rule for what is "large" (shared with everyone using the repo) |

After `git annex add`, you finish like normal Git: `git commit`.

## 3. What's "large"? — `annex.largefiles`

By default `git annex add` annexes **everything** you give it. In a real project you want
scripts and small tables in plain Git (so you can `diff` them and GitHub shows them) and
only the big stuff annexed. The rule:

```bash
git annex config --set annex.largefiles 'largerthan=100kb and not (include=*.md or include=*.txt or include=*.tsv)'
```

With that rule, `git annex add .` sends big files to the annex and small/text ones to
plain Git — in one command.

---

## Exercise 1

### Part A — Create the repo and some fake data

```bash
mkdir ~/annex-practice && cd ~/annex-practice
git init -b main
git annex init "workstation"          # name this copy!
git status                            # an ordinary repo...
git branch -a                         # ...plus a git-annex branch? (try `git branch -a`)

mkdir -p raw ref results
python3 - <<'EOF'
import random
random.seed(1)
for i in (1, 2, 3):
    with open(f"raw/sample{i}_R1.fastq", "w") as f:
        for r in range(15000):
            seq = "".join(random.choice("ACGT") for _ in range(100))
            f.write(f"@read{r}\n{seq}\n+\n{'I' * 100}\n")
EOF
ls -lh raw                            # three ~3 MB "FASTQ" files
echo "# RNA-seq project" > README.md
```

### Part B — Tell annex what counts as large, then add everything

```bash
git annex config --set annex.largefiles 'largerthan=100kb and not (include=*.md or include=*.txt or include=*.tsv)'
git annex add .                       # watch which files say "non-large" vs. annexed
git status                            # what is staged?
git commit -m "Add raw FASTQ and README"
```

### Part C — Look at what annex did

```bash
ls -l raw                             # symlinks! where do they point?
ls -l README.md                       # a normal file (it's small)
git annex whereis raw/sample1_R1.fastq
git annex info
cat raw/sample1_R1.fastq | head -4    # you can still read it as usual
du -sh .git                           # how big is .git? (the content lives in .git/annex)
git show --stat HEAD                  # what did the commit actually record?
git show HEAD:raw/sample1_R1.fastq    # the content Git stores: just a link path
```

### Part D — Try to tamper with locked data

```bash
echo "oops" >> raw/sample1_R1.fastq   # what happens?
```

### On your own

1. Create `scripts/qc.sh` with a couple of lines. Add and commit it with
   `git annex add .` — is it annexed or in plain Git? How can you tell? (`ls -l`)
2. Copy `raw/sample1_R1.fastq` to `raw/sample1_copy.fastq`, then `git annex add raw`. Compare
   the symlink targets of the two files. What does that tell you about duplicates?
3. Run `git log --stat` and `git annex whereis` for each file. How many copies of each file
   does annex know about?

### Questions

1. What does Git actually store for `raw/sample1_R1.fastq`?
2. Why are annexed files read-only by default?
3. What is the `git-annex` branch for?
4. Why do we need `annex.largefiles`?
5. How many copies of the data exist right now? Is that safe?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. A **symlink** whose target is the content store path containing the file's **key**
   (`SHA256E-size--checksum`). The data itself is *not* in Git history.
2. To protect your data from accidental modification: the content is addressed by its
   checksum, so changing it in place would break that link. To change a file you
   `git annex unlock` it deliberately (Lesson 4).
3. It records which repositories hold which content (plus metadata and settings), so the
   information travels with the repository and can be merged between copies.
4. So the same command (`git annex add .`) puts big files into the annex but keeps scripts,
   READMEs and small tables in plain Git, where you can diff them and view them on GitHub.
5. **One** — only your workstation (`whereis` says "1 copy"). That's not safe: one disk
   failure loses it. Lessons 2–3 fix this.
6. *(On your own #2)* Identical content has the **identical key**, so both symlinks point to
   the same object: duplicates cost no extra space.

</details>

**Previous:** [Introduction](README.md) · **Next:** [Lesson 2 — Copies: get, drop & sync](annex-lesson-02-copies-get-drop.md)
