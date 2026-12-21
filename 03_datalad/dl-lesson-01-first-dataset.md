# DataLad Lesson 1 — Your First Dataset

**Goal:** create a DataLad dataset, decide what goes into Git vs. the annex, and save
changes with a single command.

**Commands:** `datalad create` · `datalad save` · `datalad status` · `datalad unlock`

**Prerequisite:** the [introduction](README.md) and a working `datalad --version`.

---

## 1. A dataset is a Git repo with an annex — plus an ID

```bash
datalad create dnaseq
```
does, roughly:

```bash
git init && git annex init           # Git + annex, as in Part 2 (git-annex)
# + .datalad/config   with a unique dataset ID (a UUID that follows the dataset everywhere)
# + .gitattributes    with annex settings (backend MD5E by default; we switch to SHA256E in Part A)
# + one commit: "[DATALAD] new dataset"
```

So **every `git` and `git annex` command still works** inside it. DataLad just gives you
higher-level commands that do several steps at once.

## 2. `datalad save` = add + annex add + commit

| git-annex way | DataLad way |
|---------------|-------------|
| `git annex add .` <br> `git commit -m "msg"` | `datalad save -m "msg"` |
| `git annex add raw/` <br> `git commit -m "msg" raw/` | `datalad save -m "msg" raw/` |

`datalad save` with no path saves **everything** that changed. With a path, only that.
`datalad status` is the DataLad counterpart of `git status`.

## 3. What goes to the annex? — the largefiles rule in `.gitattributes`

DataLad follows git-annex's `annex.largefiles` rule. By default **everything** is annexed
(even your README and scripts — not what you want). You set the rule in
`.gitattributes`, which is committed, so everyone who clones gets the same behavior.

DataLad ships *procedures* that write common rules for you, e.g.
`datalad create -c text2git` = "text files → Git, binary files → annex".

### ⚠️ The text2git trap (important for genomics!)

`text2git` decides by **file type, not size**. FASTQ, SAM, VCF, BED, GTF and FASTA are
all **plain text** — so with `text2git`, a 20 GB uncompressed FASTQ goes **straight into
Git**, never into the annex. Your `.git` explodes and GitHub rejects the push.

(Compressed `.fastq.gz`/`.bam` are binary and *would* be annexed — but you can't rely on
every file being compressed.)

For genomics use a **size rule** instead:

```
* annex.largefiles=(largerthan=100kb)
*.md annex.largefiles=nothing
```
"Anything over 100 kB → annex. Markdown → always Git." Later rules override earlier ones.

---

## Exercise 1

### Part A — Create a dataset and set the rule

First, **once per computer**, tell DataLad to use SHA-256 checksums for every new dataset
(see the note after Part C for why):

```bash
git config --global datalad.repo.backend SHA256E
```

```bash
mkdir ~/datalad-course && cd ~/datalad-course
datalad create dnaseq
cd dnaseq
ls -a                               # .datalad .git .gitattributes
cat .datalad/config                 # the dataset ID
git log --oneline                   # one commit already

cat .gitattributes                  # what does DataLad set? first line: * annex.backend=SHA256E
cat >> .gitattributes <<'EOF'
* annex.largefiles=(largerthan=100kb)
*.md annex.largefiles=nothing
EOF
datalad status                      # modified: .gitattributes
datalad save -m "Annex files larger than 100 kB"
```

### Part B — Add fake sequencing data and a README

```bash
mkdir -p raw code
python3 - <<'EOF'
import random
random.seed(1)
for i in (1, 2, 3):
    with open(f"raw/sample{i}_R1.fastq", "w") as f:
        for r in range(15000):
            seq = "".join(random.choice("ACGT") for _ in range(100))
            f.write(f"@read{r}\n{seq}\n+\n{'I' * 100}\n")
EOF
echo "# DNA-seq practice dataset" > README.md
ls -lh raw                          # three ~3 MB FASTQ files

datalad status                      # untracked: raw, README.md
datalad save -m "Add raw FASTQ and README"
```

### Part C — Look at what happened

```bash
ls -l raw                           # symlinks into .git/annex/objects → annexed ✔
ls -l README.md                     # a normal file → in Git ✔
git annex whereis raw/sample1_R1.fastq
datalad status --annex all          # how much annexed data, and is it here?
git log --oneline
git show --stat HEAD
head -4 raw/sample1_R1.fastq        # reads normally
```

> **Which checksum?** Look at the symlink target in the `ls -l raw` output: the key starts
> with `SHA256E-` (the `E` means the file extension is kept). DataLad's own default is the older
> `MD5E`, and plain git-annex uses `SHA256E`; we switched with the `git config` line in Part A.
> Either works with either tool, because every key records the backend that made it, and one
> repository can mix both.
>
> **Why SHA-256 here?** MD5 is fast and its keys are short, and it catches accidental
> corruption just as well. But MD5 is cryptographically broken: someone could craft a different
> file with the *same* MD5, so it cannot guard against deliberate tampering. SHA-256 has no such
> known attack, so a file that was swapped on purpose fails `git annex fsck` (as long as you trust
> the Git history that holds the key). The price is slower checksumming and longer keys.
>
> Files saved before you changed the setting keep their old keys unless you run
> `git annex migrate`.

### Part D — Locked by default, unlock deliberately

```bash
echo "@oops" >> raw/sample1_R1.fastq      # Permission denied — locked, like in git-annex

datalad unlock raw/sample1_R1.fastq
ls -l raw/sample1_R1.fastq                # a normal, writable file now
echo "@extra" >> raw/sample1_R1.fastq
datalad status                            # modified
datalad save -m "Append a read to sample1 (demo)"
ls -l raw/sample1_R1.fastq                # a symlink again — save re-locks it
git log --oneline -3
```

### Part E — See the text2git trap for yourself

```bash
cd ~/datalad-course
datalad create -c text2git trap-demo
cp dnaseq/raw/sample2_R1.fastq trap-demo/
cd trap-demo
datalad save -m "Add a FASTQ"
ls -l                               # a regular file, NOT a symlink!
git annex whereis sample2_R1.fastq  # nothing — annex doesn't know it
du -sh .git                         # ~1 MB: the FASTQ is in Git history (compressed),
                                    # downloaded by every clone, forever
cat .gitattributes                  # the rule: only binary files are annexed

cd ~/datalad-course
chmod -R u+w trap-demo && rm -rf trap-demo  # throw it away (some files are read-only)
```

### Part F — Optional: turn an existing folder into a dataset

You do not have to start from an empty folder. `--force` lets `datalad create` work in a folder
that already has files:

```bash
mkdir -p ~/old-project/data && cd ~/old-project
head -c 300000 /dev/urandom | base64 > data/reads.txt     # something that is already there
echo "# notes" > notes.md

datalad create --force .             # make this existing folder a dataset
datalad status                       # your files are listed as untracked
cat >> .gitattributes <<'EOF'
* annex.largefiles=(largerthan=100kb)
*.md annex.largefiles=nothing
EOF
datalad save -m "Add existing project"
ls -l data notes.md                  # reads.txt is annexed (a symlink), notes.md is in Git

cd ~ && chmod -R u+w ~/old-project && rm -rf ~/old-project
```

What `--force` does: it adds only the dataset machinery (`.git`, `.datalad`, `.gitattributes`)
and one "new dataset" commit. It does not touch or move your files. If the folder is already a
Git repository, the history is kept, and DataLad appends its lines to an existing `.gitattributes`.

Its downsides:

- **No safety net against the wrong folder.** Without `--force`, DataLad refuses a non-empty
  folder. With it, it will turn any directory into a dataset, including your home directory.
  Check `pwd` first.
- **No history for the old work.** Existing files start untracked, and the first `datalad save`
  puts them all in one commit. The dataset's provenance starts the day you convert it.
- **No size rule yet.** A fresh dataset has none, so the first `save` would annex every file,
  including scripts. Add the rule to `.gitattributes` *before* saving.
- **Stray files are swept in** (caches, scratch outputs). Add a `.gitignore` first.
- **Running it twice is not refused.** On a folder that is already a dataset, `create --force`
  reports `create(ok)` again. Check `git log` if you are unsure.

### On your own

1. In `dnaseq`, create `code/README.md` and a small `samples.tsv` (sample, condition).
   `datalad save` them. Are they in Git or annex? How can you tell?
2. Make a 200 kB text file (`yes ACGT | head -c 200000 > big.txt`) and save it. Annexed?
   Why? Then remove it with `git rm big.txt && datalad save -m "remove"`.
3. Run `git annex info --fast` inside `dnaseq`. Which annex name did DataLad give this copy?
4. Look at `git log -p .gitattributes`. Why is it valuable that this rule is *committed*?
5. DataLad (like `git init`) creates **no `.gitignore`**. Add one for tool clutter that
   should never be saved — e.g. `.snakemake/`, `work/` (Nextflow), `*.tmp` — and
   `datalad save` it. Check with `datalad status` that a `foo.tmp` file is now ignored.

### Questions

1. What is the difference between `datalad save` and `git commit`?
2. Why is `datalad create -c text2git` dangerous for a genomics project?
3. You have both `samples.tsv` (2 kB) and `counts_matrix.tsv` (400 MB). With the size
   rule above, where does each go? Is that what you want?
4. What does `datalad save` do to a file you had unlocked?
5. Is a DataLad dataset still a Git repository? Can you use `git log`, `git diff`, branches?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. `datalad save` *also* stages the changes, decides annex vs. Git per file using
   `annex.largefiles`, runs `git annex add` where needed, and commits — in one step. It
   also works recursively through nested datasets (Lesson 4).
2. It decides by **MIME type**, not size: FASTQ/SAM/VCF/FASTA are text, so large
   uncompressed sequence files go into Git history, which you can never shrink and which
   every clone downloads in full.
3. `samples.tsv` → Git (small, diffable — good). `counts_matrix.tsv` → annex (400 MB > 100 kB
   — good: you don't want 400 MB in Git, even though it's text). The size rule does the
   right thing for both.
4. It annexes the new content (new checksum = new key) and turns the file back into a
   locked symlink. The old version stays in the annex and is reachable from the old commit.
5. Yes — completely. Every Git and git-annex command works. DataLad is a layer on top,
   not a replacement.
6. *(On your own #2)* Yes, 200 kB > 100 kB, so it's annexed even though it's text.

</details>

**Previous:** [Introduction](README.md) · **Next:** [Lesson 2 — Provenance with `datalad run`](dl-lesson-02-run-and-rerun.md)
