# Annex Lesson 2 — Copies: get, drop & sync

**Goal:** work with the same data in several places, fetch only what you need, free space
safely, and understand how annex refuses to lose your last copy.

**Commands:** `git clone` · `git annex get` · `git annex drop` · `git annex list` ·
`git annex numcopies` · `git annex sync`

**Prerequisite:** [Lesson 1](annex-lesson-01-first-annex-repo.md) — you have
`~/annex-practice` with three FASTQ files committed.

---

## 1. A clone is *metadata only*

When you `git clone` an annex repository you get the full Git history, but the annexed files
are **dangling symlinks** — the content isn't there yet.

```
 workstation (has the content)             laptop (fresh clone)
 raw/s1.fastq ──▶ content ✔                raw/s1.fastq ──▶ (missing) ✘
                                                 │
                                                 └── git annex get raw/s1.fastq ──▶ content ✔
```

This is the superpower for big projects: **cloning a 2 TB project takes seconds**, and you
`get` only the samples you're working on.

## 2. Commands

| Command | What it does |
|---------|--------------|
| `git annex get <path>` | Download content from any repository that has it |
| `git annex drop <path>` | Remove the **local** content (the symlink stays) — only if enough other copies exist |
| `git annex whereis <path>` | Which repositories hold this file? |
| `git annex list [path]` | A table of files × repositories (`X` marks where content is) |
| `git annex find [--in/--not --in here]` | List files whose content is (not) here |
| `git annex numcopies N` | Require at least N copies before `drop` is allowed (stored in the repo) |
| `git annex sync --no-content` | Exchange Git and annex *metadata* with other repos |
| `git annex move --to <remote>` | Move content to another repository |

## 3. `drop` is guarded

`git annex drop` will **refuse** unless it can *verify* that the required number of other
copies exist elsewhere. That's how you free space on the cluster scratch without risking
the only copy of your sequencing data.

`--force` overrides the safety check. **Don't** unless you truly mean it.

## 4. Why `sync`?

Git doesn't automatically know what other repos have done. `git annex sync` commits, pulls,
merges and pushes the Git branches **and the `git-annex` branch** — so each repo learns
where content now lives. (Content itself moves only with `get`, `copy`, `move` — or
`sync --content`, Lesson 3.)

We write `sync --no-content` to say "metadata only" explicitly: a plain `git annex sync` warns
that a future git-annex version will transfer content too.

---

## Exercise 2

### Part A — "The laptop": clone with no data

```bash
git clone ~/annex-practice ~/annex-laptop
cd ~/annex-laptop
git annex init "laptop"
ls -l raw                             # broken (red) symlinks?
du -sh .git                           # tiny!
cat raw/sample1_R1.fastq 2>&1 | head -2   # what happens?
git annex whereis raw/sample1_R1.fastq    # where is the content?
```

### Part B — Get what you need

```bash
git annex get raw/sample1_R1.fastq
head -4 raw/sample1_R1.fastq          # works now
git annex whereis raw/sample1_R1.fastq    # 2 copies
git annex list                        # the table: which files are where?
git annex find                        # files whose content is HERE
git annex find --not --in here        # files whose content is NOT here
```

### Part C — Drop safely, and see the safety net

```bash
# On the laptop: another copy exists on the workstation, so dropping is fine
git annex drop raw/sample1_R1.fastq
ls -l raw/sample1_R1.fastq            # symlink still there, content gone

# On the workstation: sample2 exists in only ONE place — the workstation
cd ~/annex-practice
git annex drop raw/sample2_R1.fastq   # REFUSED. Read the message.
```

### Part D — Synchronize so each repository knows what the other has

```bash
cd ~/annex-laptop
git annex get raw/sample2_R1.fastq    # the laptop now holds sample2
git annex sync --no-content           # push what the laptop knows

cd ~/annex-practice
git remote add laptop ~/annex-laptop  # the workstation must know the laptop exists
git annex sync --no-content           # pull what the laptop knows
git annex whereis raw/sample2_R1.fastq    # now lists the laptop too
git annex list
```
> `git annex sync --no-content` creates and merges branches named `synced/main` and
> `synced/git-annex` — this is normal; it's how it exchanges state without touching your
> checked-out branch.

### Part E — Raise the safety level with `numcopies`

```bash
cd ~/annex-practice
git annex numcopies 2                 # "always keep at least 2 copies"
git annex numcopies                   # check the setting
git annex drop raw/sample2_R1.fastq   # 2 copies exist (workstation + laptop). Allowed or not? Why?
```

### On your own

First, set the safety level back to one copy, so the drops below are allowed:

```bash
cd ~/annex-practice
git annex numcopies 1
git annex sync --no-content
cd ~/annex-laptop
git annex sync --no-content
```

1. On the laptop, `git annex get raw/` to fetch the whole folder. Then drop only
   `sample3_R1.fastq`. Check with `git annex list`.
2. Run `git annex sync --no-content` on the laptop, then on the workstation. Now run
   `git annex whereis` on **all** files from the workstation. Which file exists in only one
   place?
3. `git annex get` accepts the same matching options as `find`. Drop `sample1` and
   `sample2` on the laptop, then run `git annex get --not --in here` — what does it fetch?
4. See what `--force` can cost you, using a throwaway file that exists **only on the
   laptop**:
   ```bash
   cd ~/annex-laptop
   head -c 200000 /dev/urandom > raw/scratch.bin
   git annex add raw/scratch.bin
   git commit -m "Add a throwaway file"
   git annex drop raw/scratch.bin            # refused: no other copy
   git annex drop --force raw/scratch.bin    # never do this with data you care about
   git annex whereis raw/scratch.bin         # what does it say now?
   git rm raw/scratch.bin                    # tidy up
   git commit -m "Remove the throwaway file"
   ```

### Questions

1. Why are the symlinks broken in a fresh clone?
2. Why was `drop` on the laptop allowed but on the workstation refused?
3. What's the difference between `git annex get` and `git annex sync`?
4. After `git annex numcopies 2`, why was dropping `sample2` on the workstation refused
   although two copies existed?
5. How would this help on an HPC cluster with a scratch quota?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. A clone brings the Git history (including the symlinks) but not the annex *content*;
   the symlinks point to content that hasn't been fetched yet.
2. With the default `numcopies 1`, annex needs one **other** verified copy before dropping.
   On the laptop the workstation had one. On the workstation, `sample2` had no other known
   copy, so dropping would lose the data.
3. `get` transfers file **content**. `sync` exchanges Git history and *knowledge* about where
   content is. (`sync --content` can do both.)
4. Dropping removes one copy; `numcopies 2` demands that **at least 2 *other* copies**
   remain. With two copies total, only 1 would remain, so annex refuses. You'd need a third
   copy (e.g. a backup — Lesson 3).
5. You can `drop` large intermediates (BAMs) from scratch whenever you're low on quota —
   annex guarantees copies exist elsewhere — and `get` them back later by name. The
   *record* of each file never leaves the repo.

</details>

**Previous:** [Lesson 1](annex-lesson-01-first-annex-repo.md) ·
**Next:** [Lesson 3 — Storage & data integrity](annex-lesson-03-storage-and-integrity.md)
