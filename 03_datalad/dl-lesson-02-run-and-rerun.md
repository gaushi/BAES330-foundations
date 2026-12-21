# DataLad Lesson 2 — Provenance with `datalad run`

**Goal:** run analysis commands so that every output is committed *together with* the
exact command, inputs and outputs that produced it — and re-run them later.

**Commands:** `datalad run` · `datalad rerun` · `datalad diff`

**Prerequisite:** [Lesson 1](dl-lesson-01-first-dataset.md)

---

## 1. The problem with ordinary commits

```
$ git log --oneline
a1b2c3d add counts
```
*Which* command made the counts? With which inputs? Which version of the script? You'd
have to remember. `datalad run` makes the commit itself the lab notebook entry.

## 2. `datalad run`

```bash
datalad run -m "Count reads in sample1" \
    --input  raw/sample1_R1.fastq \
    --output results/sample1.tsv \
    "bash code/count_reads.sh {inputs} > {outputs}"
```

What DataLad does:

1. **Checks the dataset is clean** — otherwise it couldn't tell which changes the command made.
2. **`get`s the inputs** if their content isn't present (Lesson 3).
3. **Unlocks the outputs** if they already exist, so the command can overwrite them.
4. **Runs the command.**
5. **`datalad save`s** every change, with a commit message that contains a JSON record:

```
[DATALAD RUNCMD] Count reads in sample1

=== Do not change lines below ===
{
 "cmd": "bash code/count_reads.sh {inputs} > {outputs}",
 "inputs": ["raw/sample1_R1.fastq"],
 "outputs": ["results/sample1.tsv"],
 "exit": 0, "pwd": ".", "dsid": "…", …
}
^^^ Do not change lines above ^^^
```

| Option | Meaning |
|--------|---------|
| `-i, --input PATH` | Needed by the command; fetched first. Globs allowed: `-i 'raw/*.fastq'` |
| `-o, --output PATH` | Written by the command; unlocked first. |
| `{inputs}` `{outputs}` | Placeholders replaced by the paths (space-separated) |
| `{inputs[0]}` `{outputs[1]}` | One specific path |
| `-m "msg"` | Human-readable part of the commit message |
| `--explicit` | Save **only** the declared outputs; don't require a clean dataset |

> **Quote the command** (one string) when it contains `>`, `|`, `;` or `*` — otherwise
> *your* shell interprets them before DataLad ever sees them.
>
> `datalad run` does **not** create output directories. `mkdir -p results` first.

## 3. `datalad rerun`

```bash
datalad rerun                  # re-execute the run command in HEAD
datalad rerun <commit>         # re-execute a specific run commit
datalad rerun --report <commit>   # a dry run: show what would be done, don't do it
```
If the re-run produces **identical outputs**, they have the same checksum → nothing
changes → **no new commit** (`save (notneeded)`). That's a reproducibility test for free.
If outputs differ, you get a new commit and can `datalad diff` / `git diff` to compare.

---

## Exercise 2

### Part A — A script, saved before it's used

```bash
cd ~/datalad-course/dnaseq
datalad status                      # must be clean before run

cat > code/count_reads.sh <<'EOF'
#!/bin/bash
# usage: count_reads.sh <fastq> [<fastq> ...]   → table on stdout
for f in "$@"; do
  echo -e "$(basename "$f")\t$(( $(wc -l < "$f") / 4 ))"
done
EOF
datalad save -m "Add read-counting script" code/
```

### Part B — Your first `datalad run`

```bash
mkdir -p results
datalad run -m "Count reads in sample1" \
    -i raw/sample1_R1.fastq \
    -o results/sample1.tsv \
    "bash code/count_reads.sh {inputs} > {outputs}"

cat results/sample1.tsv
git log -1                          # read the whole record
git show --stat HEAD                # what did the run change?
```

### Part C — Globs and several inputs

```bash
datalad run -m "Count reads in all samples" \
    -i 'raw/*.fastq' \
    -o results/all_counts.tsv \
    "bash code/count_reads.sh {inputs} > {outputs}"
cat results/all_counts.tsv
git log -1 | grep -A3 '"inputs"'    # the glob is recorded as written — and re-expanded on rerun
```

### Part D — A bigger output (goes to the annex)

Subsample the first 10 000 reads of sample1 — the result is ~2 MB, so it is annexed:

```bash
datalad run -m "Subsample 10k reads from sample1" \
    -i raw/sample1_R1.fastq \
    -o results/sample1.sub10k.fastq \
    "head -n 40000 {inputs} > {outputs}"
ls -l results                        # which outputs are symlinks?
```

### Part E — Rerun = reproducibility check

```bash
datalad rerun                        # re-executes HEAD's command
git log --oneline -3                 # a new commit? why not?
```
Now change the script and re-run an older command:

```bash
sed -i 's/\\t/\\t reads=/' code/count_reads.sh    # change the output format
datalad save -m "Change count output format" code/
datalad rerun --report HEAD~2        # dry run: what would happen? (HEAD~2 = the "all samples" run)
datalad rerun HEAD~2
git log --oneline -3                 # this time: a new commit
git show HEAD -- results/all_counts.tsv   # the diff of the result
```

### Part F — Reproduce an *old* result exactly

`rerun` replays the *command* with the *current* files — after Part E, that means the new
script. To check that an old result still reproduces with the code it was made with,
replay it on top of the commit **before** it, on a separate branch:

```bash
start=$(git branch --show-current)           # your branch: main or master
git log --oneline --grep "all samples"       # two run commits: note both
that=$(git log --format=%h --grep "all samples" | tail -1)   # the OLDER one (a short commit hash)
echo $that
datalad rerun --onto ${that}^ --branch check $that
cat code/count_reads.sh                      # the old script version is checked out
git diff $that check --stat                  # empty → reproduced exactly
git switch "$start" && git branch -D check
```
> `$that` is the commit hash of the older run. `--onto ${that}^` starts from its parent
> (old code, old inputs);
> `--branch check` keeps your own branch untouched. Lesson 6 replays *all* runs this way.

### Part G — Why the dataset must be clean

```bash
echo "scratch notes" > notes.txt
datalad run "echo hi > results/hi.txt"      # refused: unsaved changes
datalad run --explicit -o results/hi.txt "echo hi > results/hi.txt"   # OK: only saves hi.txt
datalad status                              # notes.txt is still untracked
rm notes.txt
```

**When the rule saves you.** Suppose you edit `code/count_reads.sh`, forget to save it, and run
an analysis. Without the clean-dataset rule, DataLad would see two changes, the result *and*
your edited script, and commit both as outputs of the command: the history would claim the
command changed the script, the script version would have no commit of its own, and a later
`datalad rerun` would treat the script as an output and overwrite it. With the rule, DataLad
refuses; you `datalad save` the script first, and the history shows the script change, then
the run that used it. That ordering is what lets Part F find the *old* script.

### On your own

1. `datalad run` a command that **fails** (e.g. `"false"`). What does DataLad do with the
   outputs? What is the suggested command in the message for?
2. Use `{inputs[0]}` and `{outputs[0]}` in a run that takes two inputs but uses only the first.
3. Run `git log --grep="DATALAD RUNCMD" --oneline`. How could you use this in a methods section?
4. Revert the format change (`git revert` the script commit) and `datalad rerun` the
   "all samples" run again. Do you get the original output back, byte for byte?

### Questions

1. Name the five things `datalad run` does, in order.
2. Why must the dataset be clean before `datalad run` (without `--explicit`)?
3. What happens when you `datalad rerun` a deterministic command whose inputs haven't changed?
4. Why quote the command string?
5. Your aligner reads `ref/genome.fa` *and* `ref/genome.fa.fai`, but you only declared
   `-i ref/genome.fa`. What can go wrong?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. Check for a clean dataset → `get` the inputs → unlock existing outputs → run the
   command → `save` all changes with the JSON run record in the commit message.
2. DataLad finds the command's outputs by looking at *what changed*. If the dataset already
   had unsaved changes, it couldn't tell them apart and would record them as outputs of
   the command. `--explicit` avoids that by saving only the declared outputs.
3. Identical output → identical checksum (annex key) or identical Git blob → nothing to
   commit → `save (notneeded)`. Proof the step is reproducible.
4. So that `>`, `|`, `*`, `;` reach DataLad (which runs the command in a shell) rather than
   being interpreted by your shell — where `> results/x` would capture DataLad's own
   output and `*` would be expanded too early.
5. In a fresh clone, `datalad run`/`rerun` only fetches *declared* inputs, so the `.fai`
   would be missing and the aligner would fail (or worse, re-index silently). The record
   is also incomplete. Declare every input — globs help: `-i 'ref/genome.fa*'`.
6. *(On your own #1)* It does **not** commit. The outputs stay as unsaved changes and DataLad
   prints a `datalad save … -F .git/COMMIT_EDITMSG` command: you can inspect and, if you
   want, save them with the run record anyway (e.g. for a deliberate "failed run" record).

</details>

**Previous:** [Lesson 1](dl-lesson-01-first-dataset.md) · **Next:** [Lesson 3 — Consuming data](dl-lesson-03-clone-get-drop.md)
