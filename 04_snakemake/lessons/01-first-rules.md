# Lesson 1 — Your First Rules

**Goal:** write a Snakefile, run it, and understand *why* Snakemake decides to run (or
skip) each step.

**Keywords:** `rule` · `input` · `output` · `shell` · `rule all`
**Commands:** `snakemake -n` · `snakemake --cores 1` · `-p` · `-F` · `-R`

**Prerequisite:** the [introduction](../README.md) and a working `snakemake --version`.

---

## 1. Rules: "to make this, I need that"

A **rule** says how to create output files from input files:

```python
rule count_reads:
    input:
        "data/sample1.fastq"
    output:
        "results/sample1.read_count.txt"
    shell:
        "echo $(( $(wc -l < {input}) / 4 )) > {output}"
```

| Part | Meaning |
|------|---------|
| `rule count_reads:` | The rule's name (unique) |
| `input:` | Files that must exist before the rule can run |
| `output:` | Files the rule creates |
| `shell:` | The command to run. `{input}` and `{output}` are replaced with the file names |

Rules live in a file called **`Snakefile`** (no extension) in your project folder.
Snakemake finds it automatically.

> A Snakefile is Python with extras. Indentation matters (use 4 spaces), strings need quotes,
> and **`{` `}` inside shell commands that are *not* placeholders must be doubled: `{{ }}`**
> (you'll see this with `awk`).

## 2. The key idea: you ask for a *file*

You don't say "run rule X". You say **"I want this file"**, and Snakemake finds the rule
that makes it, checks whether it's already up to date, and runs only what's needed:

```bash
snakemake --cores 1 results/sample1.read_count.txt
```
With no file named, Snakemake builds the **first rule** in the Snakefile — by convention a
rule called `all` that lists everything you want at the end.

## 3. Commands you'll use constantly

| Command | What it does |
|---------|--------------|
| `snakemake -n` | **Dry run**: show what *would* run, and *why*; change nothing |
| `snakemake -n -p` | Dry run that also prints the shell commands |
| `snakemake --cores 1` | Run, using at most 1 CPU core (`--cores` is required) |
| `snakemake -p` | Print the shell commands as they run |
| `snakemake --cores 1 <file>` | Build one specific file |
| `snakemake -F --cores 1` | Force: re-run **everything** (`--forceall`) |
| `snakemake -R <rule> --cores 1` | Re-run one rule (and what depends on it) |
| `snakemake --summary` | Table of every output file and its status |

## 4. When does Snakemake re-run a step?

A job runs if **any** of these is true:

1. an output file is **missing**;
2. an **input** file changed (content/modification time) since the output was made;
3. the rule's **parameters**, **code** or **software environment** changed (Lessons 3–4).

Otherwise: *"Nothing to be done."* That's what lets you iterate on step 7 without
recomputing steps 1–6.

---

## Exercise 1

### Part A — Make some fake data

```bash
mkdir ~/snakemake-practice && cd ~/snakemake-practice
mkdir data
python3 - <<'EOF'
import random
random.seed(7)
for i in (1, 2, 3):
    with open(f"data/sample{i}.fastq", "w") as f:
        for r in range(1000 * i):                 # sample1: 1000 reads, sample2: 2000, ...
            n = random.randint(50, 150)           # variable read length
            seq = "".join(random.choice("ACGT") for _ in range(n))
            f.write(f"@read{r}\n{seq}\n+\n{'I' * n}\n")
EOF
wc -l data/*.fastq                    # 4 lines per read
head -4 data/sample1.fastq
```

### Part B — Your first rule

Create a file named `Snakefile` (use your editor) containing:

```python
rule count_reads:
    input:
        "data/sample1.fastq"
    output:
        "results/sample1.read_count.txt"
    shell:
        "echo $(( $(wc -l < {input}) / 4 )) > {output}"
```

```bash
snakemake -n                          # dry run: read the job table and the "reason"
snakemake --cores 1 -p                # run it, printing the command
cat results/sample1.read_count.txt    # 1000
ls -a                                 # what is the new hidden .snakemake folder?
```

### Part C — Nothing to do

```bash
snakemake --cores 1                   # what does it say now?
```

### Part D — Change the input → it re-runs

```bash
printf "@extra\nACGT\n+\nIIII\n" >> data/sample1.fastq    # add one more read
snakemake -n                          # what reason does it give?
snakemake --cores 1
cat results/sample1.read_count.txt    # 1001
```
> A bare `touch data/sample1.fastq` does **not** re-run recent versions of Snakemake —
> it looks at *content*, not just the timestamp. Always change the file for real.

### Part E — Delete the output → it re-creates it

```bash
rm results/sample1.read_count.txt
snakemake -n                          # reason?
snakemake --cores 1
```

### Part F — Two rules and a final target

Replace your `Snakefile` with:

```python
rule all:
    input:
        "results/sample1.read_count.txt",
        "results/sample1.gc.txt"

rule count_reads:
    input:
        "data/sample1.fastq"
    output:
        "results/sample1.read_count.txt"
    shell:
        "echo $(( $(wc -l < {input}) / 4 )) > {output}"

rule gc_content:
    input:
        "data/sample1.fastq"
    output:
        "results/sample1.gc.txt"
    shell:
        """
        awk 'NR % 4 == 2 {{ total += length($0); gc += gsub(/[GC]/, "") }} END {{ printf "%.3f\\n", gc / total }}' {input} > {output}
        """
```

```bash
snakemake -n                          # which rules run? (count_reads is up to date)
snakemake --cores 1 -p
cat results/sample1.gc.txt            # ~0.500 (random DNA is half GC)
snakemake --summary                   # status of each output file
```

### Part G — Targets, forcing

```bash
snakemake --cores 1 results/sample1.gc.txt     # ask for just one file
snakemake -R gc_content --cores 1              # force one rule
snakemake -F --cores 1                         # force everything
```

### Part H — Optional: record the run with DataLad

*Needs a DataLad dataset, for example `dnaseq` from DataLad Lessons 1 and 2.* Snakemake works out
**what** must run; `datalad run` records **that it was run**. They fit together because you simply
put Snakemake inside a `datalad run`:

```bash
cd ~/datalad-course/dnaseq             # a DataLad dataset, NOT ~/snakemake-practice
cat > Snakefile <<'EOT'
rule all:
    input: "results/sample1.count.txt", "results/sample1.first_read.fastq"
rule count:
    input:  "raw/sample1_R1.fastq"
    output: "results/sample1.count.txt"
    shell:  "echo $(( $(wc -l < {input}) / 4 )) > {output}"
rule first_read:
    input:  "raw/sample1_R1.fastq"
    output: "results/sample1.first_read.fastq"
    shell:  "head -n 4 {input} > {output}"
EOT
echo ".snakemake/" > .gitignore         # keep Snakemake's bookkeeping out of Git
datalad save -m "Add Snakefile" Snakefile .gitignore

datalad run -m "Run the workflow" -i raw/ -o results/ "snakemake --cores 1"
git log -1                             # the record: command, inputs, outputs
datalad rerun                          # replay it: identical output, so nothing new to save
```

- Save the `Snakefile` and `.gitignore` **first**: `datalad run` needs a clean dataset, and without
  the `.gitignore` the `.snakemake/` files would be committed with the results.
- **Why `-i` and `-o` again?** DataLad does not read the `Snakefile`. `-i` makes it `get` the
  inputs first (in a clone their content is not there yet); `-o` makes it unlock the outputs, and
  both are recorded for `datalad rerun`.
- Use **directories**, `-i raw/ -o results/`, so a bigger workflow does not need every file listed;
  Snakemake still decides what actually runs.
- In a fresh clone, `datalad rerun` fetches `raw/` and rebuilds the results.
- Lesson 5 develops this into a full project.

### On your own

1. Add a rule `first_read` that writes the first 4 lines of `data/sample1.fastq` to
   `results/sample1.first_read.fastq` (hint: `head -n 4`). Add it to `rule all`.
2. Make a deliberate mistake: misspell an input file name. What error does Snakemake show,
   and does it still produce any output?
3. Look at a dry run with commands: `snakemake -n -p`. Every job shows a `reason:` line. (Older Snakemake versions, up to 7, needed `-r` for that; Snakemake 9 rejects `-r`.) What does the reason say?
4. Delete `.snakemake/` and run again. What did that folder hold?

### Questions

1. What does `snakemake` do when you don't name a target?
2. Why does the second run say "Nothing to be done"?
3. Why did `awk '{ … }'` need `{{ … }}` inside a `shell:` string?
4. Why does Snakemake need to know the *output* file names in advance?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. It builds the **first rule** in the Snakefile — conventionally `rule all`, which lists
   the final files you want.
2. The output exists and is newer than its inputs, and nothing about the rule changed, so
   there's nothing to recompute.
3. Snakemake treats `{name}` as a placeholder. To write a literal brace for `awk`, double it
   — `{{` and `}}` — and Snakemake turns them back into single braces.
4. File names are how Snakemake connects rules: it finds the rule whose output matches a
   requested file, then recursively finds how to make *that* rule's inputs. Without declared
   outputs it couldn't build the graph or check what's up to date.
5. *(On your own #4)* `.snakemake/` holds Snakemake's bookkeeping: logs of every run, and
   metadata (code, parameters, input info) of each job — used to detect changes. After you
   delete it, Snakemake still says "Nothing to be done" (the outputs exist and are newer than
   the inputs), but warns that the jobs have *missing provenance/metadata*: it can no longer
   notice that you changed the rule's code or parameters, only missing or updated files.

</details>

**Previous:** [Introduction](../README.md) · **Next:** [Lesson 2 — Wildcards & the DAG](02-wildcards-and-dag.md)
