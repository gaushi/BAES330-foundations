# Lesson 5 — Real Projects: DataLad, Git, git-annex & Clusters

**Goal:** organize a workflow like a professional project, wrap it in a **DataLad dataset**
(Git + git-annex) so one commit pins code, data *and the record of the run*, and learn how
the same workflow scales to a cluster.

**Keywords:** `include:` · `workflow/` layout · profiles
**Commands:** `--lint` · `--keep-going` · `--rerun-incomplete` · `--profile` · `datalad run` · `datalad rerun`

**Prerequisite:** [Lesson 4](04-environments-and-provenance.md). For Parts A–D: the
**Part 3 (DataLad)** (at least Lessons 1–3: `create`, `save`, `run`, `clone`, `get`) — and
therefore Git and git-annex. DataLad must be installed (`datalad --version`).

---

## 1. The standard project layout

Snakemake has a recommended layout, understood by tooling and the
[Snakemake workflow catalog](https://snakemake.github.io/snakemake-workflow-catalog/):

```
my-project/
├── README.md                  ← how to run it
├── .gitignore                 ← .snakemake/, logs/, ...
├── config/
│   └── config.yaml            ← settings (and sample sheet)
├── workflow/
│   ├── Snakefile              ← includes the rules below
│   ├── rules/
│   │   ├── qc.smk             ← groups of related rules
│   │   └── report.smk
│   ├── envs/                  ← conda environment files
│   ├── scripts/               ← Python/R scripts the rules call
│   └── report/                ← .rst captions for the report
├── resources/                 ← small reference files
├── data/ (or results/raw)     ← input data   → annex (via DataLad)
└── results/                   ← outputs      → annex (big) / Git (small)
```

- Snakemake automatically finds `workflow/Snakefile` (run it from the project root).
- Paths in rules (`"data/…"`, `"results/…"`) are relative to the **project root** (where you
  run `snakemake`).
- Paths inside `include:`, `script:`, `conda:` and `report()` captions are relative to
  **the file they're written in**.
- Split rules into `.smk` files with `include: "rules/qc.smk"`.

## 2. Snakemake + DataLad (Git + git-annex)

A **DataLad dataset** is a Git repository with git-annex underneath, so your project
becomes one dataset:

| What | Where it lives |
|------|----------------|
| `workflow/`, `config/`, `README.md`, small tables | **Git** |
| FASTQ, reference genomes, BAMs, big results | **git-annex** (annexed) |
| `.snakemake/`, `logs/`, `report.html` | **ignored** (`.gitignore`) |

The two tools split the work cleanly:

| | does | records |
|---|---|---|
| **Snakemake** | the DAG: which of the 200 jobs must run, in which order, in parallel | per-output code, params, environment |
| **DataLad** | wraps the *whole invocation*: fetches inputs, unlocks outputs, commits | the exact command, inputs, outputs, in the Git history |

The routine:

```bash
datalad run -m "Run workflow" \
    -i data/ -o results/ \
    "snakemake --cores 4"
git tag -a v1.0 -m "Results for the paper"
```

- `-i data/` — DataLad `get`s the input content first. `-o results/` — DataLad unlocks
  existing (annexed, read-only) outputs so Snakemake can overwrite them.
- The run needs a **clean dataset**: `datalad save` your Snakefile and config *first*, so
  the run commit contains only results.
- Snakemake follows annex symlinks transparently, and still re-runs only what changed.
- `datalad rerun <commit>` replays the exact invocation later. If every result comes out
  byte-identical, DataLad reports `save (notneeded)` — a free reproducibility test.
- To reproduce elsewhere: `datalad clone` → `datalad get data` → delete `results/` →
  `snakemake --use-conda --cores N` (Part D). Do not rely on `datalad rerun` in a fresh clone:
  it removes the recorded outputs first, but Snakemake sees that the final tables still
  exist and does not rebuild the intermediate files, so the new commit would *delete* them.

> **Without DataLad?** The same thing works with plain git-annex: `git annex get data`,
> `snakemake`, `git annex add .`, `git commit`. You just lose the automatic run record.

## 3. Failure-friendly runs

| Flag | Use |
|------|-----|
| `--keep-going` (`-k`) | Don't stop at the first failed job; finish everything else |
| `--rerun-incomplete` | Clean up and redo jobs that were interrupted mid-write |
| `--printshellcmds` (`-p`) | Show commands (good for logs) |
| `--touch` | Mark outputs as up-to-date without running (e.g. after moving files) |

## 4. Scaling to a cluster (read this, run it on your HPC)

The Snakefile **doesn't change**. You add a **profile** — a YAML file of command-line options:

```yaml
# profiles/slurm/config.yaml
executor: slurm
jobs: 100                       # at most 100 jobs queued at once
default-resources:
  slurm_account: "my_lab"
  slurm_partition: "standard"
  mem_mb: 4000
  runtime: 60                   # minutes
use-conda: true
keep-going: true
rerun-incomplete: true
printshellcmds: true
```
```bash
pip install snakemake-executor-plugin-slurm       # one-time
snakemake --profile profiles/slurm
```
A rule's `threads:` and `resources:` become that job's SLURM request — this is why Lesson 3's
benchmarks matter. Run Snakemake itself on a login node (or inside a short interactive
job); it submits the real work. Ask your cluster admins about Snakemake/SLURM conventions.

---

## Exercise 5

### Part A — Build a professional layout inside a DataLad dataset

```bash
datalad create -c text2git -c yoda ~/snakemake-project
cd ~/snakemake-project
echo '* annex.largefiles=((mimeencoding=binary)or(largerthan=100kb))' >> .gitattributes
mkdir -p workflow/rules workflow/envs workflow/report config data
cp ~/snakemake-practice/data/sample{1,2,3}.fastq data/
echo "Run with: datalad run -i data/ -o results/ 'snakemake --cores 2'" >> README.md
```
`text2git` keeps *all* text files in Git, however large (a 2 GB `.sam` included). The first
`.gitattributes` line adds a size rule: anything binary or over 100 kB goes to the annex.
**Set it when you create the project, before the first `datalad save`**: the rule only affects
files saved afterwards; a big file already committed to Git stays in Git history. `yoda` adds a `README.md`, `CHANGELOG.md` and a
`code/` folder (we use the Snakemake-standard `workflow/` instead — that's fine). We also keep the
input FASTQ files in `data/` of this one dataset, for simplicity; YODA's full pattern links shared inputs as
**subdatasets** (DataLad Lesson 4, Part B), which is what you would do in a real project.
This is the "text2git trap" from DataLad Lesson 1: FASTQ files *are* text. Our FASTQ files
(200-640 kB) are over the 100 kB limit, so they are annexed.

`config/config.yaml`:
```yaml
samples: [sample1, sample2, sample3]
min_length: 100
```

`workflow/Snakefile`:
```python
configfile: "config/config.yaml"

include: "rules/qc.smk"
include: "rules/report.smk"

rule all:
    input:
        "results/summary.tsv"
```

`workflow/rules/qc.smk`:
```python
rule filter_reads:
    input:
        "data/{sample}.fastq"
    output:
        "results/filtered/{sample}.fastq"
    params:
        min_len = config["min_length"]
    log:
        "logs/filter_reads/{sample}.log"
    shell:
        """
        awk -v min={params.min_len} '
            NR % 4 == 1 {{ h = $0 }}
            NR % 4 == 2 {{ s = $0 }}
            NR % 4 == 3 {{ p = $0 }}
            NR % 4 == 0 {{ if (length(s) >= min) {{ print h; print s; print p; print $0 }} }}
        ' {input} > {output} 2> {log}
        """

rule count_reads:
    input:
        "results/filtered/{sample}.fastq"
    output:
        "results/{sample}.read_count.txt"
    shell:
        "echo $(( $(wc -l < {input}) / 4 )) > {output}"
```

`workflow/rules/report.smk`:
```python
rule summarize:
    input:
        expand("results/{sample}.read_count.txt", sample=config["samples"])
    output:
        report("results/summary.tsv", caption="../report/summary.rst", category="Summary")
    shell:
        "for f in {input}; do echo -e \"$(basename $f .read_count.txt)\\t$(cat $f)\"; done > {output}"
```
*(Note the `../report/…` — captions are relative to the `.smk` file.)*

`workflow/report/summary.rst`:
```
Number of reads kept per sample after length filtering.
```

Check the workflow *before* running anything:
```bash
snakemake -n                          # runs from the project root: Snakemake finds workflow/Snakefile
snakemake --lint 2>&1 | head -20
```

### Part B — Save the project, then run it with `datalad run`

```bash
cat > .gitignore <<'EOF'
.snakemake/
logs/
report.html
EOF
datalad status                        # everything is untracked
datalad save -m "Add raw data" data .gitattributes
datalad save -m "Add workflow, config and README"
git log --oneline
ls -l data                            # symlinks into .git/annex: the FASTQs are annexed
```
Now the run itself — one command, the whole pipeline:
```bash
datalad run -m "Run workflow (min_length=100)" \
    -i data/ -o results/ \
    "snakemake --cores 2"
cat results/summary.tsv
git log -1                            # the JSON record: command, inputs, outputs
snakemake --report report.html        # still available; ignored by Git
```
*(If `--report` stops with "Python package pygments must be installed", run `pip install pygments`
once; a pip-installed Snakemake does not bring it along. See Lesson 4, Part C.)*

### Part C — Change a parameter, rerun, replay

```bash
sed -i 's/min_length: 100/min_length: 120/' config/config.yaml
datalad save -m "Use min_length=120" config
snakemake -n                          # reasons? (Params have changed...)
datalad run -m "Re-run with min_length=120" -i data/ -o results/ "snakemake --cores 2"
cat results/summary.tsv
git tag -a v1.0 -m "Results with min_length=120"
git log --oneline
```
Now prove it is reproducible — replay the last run:
```bash
datalad rerun HEAD
```
Look for `save (notneeded)`: the results are byte-identical, so there is nothing new to
commit. (Snakemake saw nothing to do and DataLad re-checked it. For a *real*
recomputation, see Part D.)

### Part D — Reproduce from a clone

```bash
datalad clone ~/snakemake-project ~/snakemake-clone
cd ~/snakemake-clone
ls -l data                            # broken symlinks: no input data yet!
snakemake -n                          # "Nothing to be done" — why? (look at the end of the output)
```
The *results* came along with the clone, so Snakemake thinks the work is finished (it also
warns that metadata is missing). To prove the workflow really reproduces them, delete the
results and recompute:

```bash
datalad get data                      # fetch input content first
rm -rf results
snakemake -n                          # now the full job list appears
snakemake --cores 2
diff results/summary.tsv ~/snakemake-project/results/summary.tsv && echo REPRODUCED
datalad status                        # results/filtered/*: modified (symlink): recomputed files are plain files, not annex symlinks
git restore results                   # go back to the committed versions
cd ~ && chmod -R u+w snakemake-clone && rm -rf snakemake-clone
```
The clone carries the full history, so `git log` tells any reader *exactly how* the
results were made: the `[DATALAD RUNCMD]` commits.

> **Trap: `datalad rerun` in a fresh clone.** Try `datalad rerun HEAD` in a new clone (after
> `datalad get data`). DataLad deletes the annexed outputs it recorded (`results/filtered/*`),
> Snakemake finds the final tables already present and rebuilds nothing, and the new commit
> *deletes* three files. `datalad rerun` is a good check in the dataset where the run was made
> (Part C); to reproduce in a clone, delete `results/` and run Snakemake, as above.

### Part E — Failures and resuming

Simulate a broken sample. In `workflow/rules/qc.smk`, replace the `shell:` of `count_reads`
with:

```python
    shell:
        """
        if [ "{wildcards.sample}" = "sample2" ]; then echo "simulated failure" >&2; exit 1; fi
        echo $(( $(wc -l < {input}) / 4 )) > {output}
        """
```
```bash
cd ~/snakemake-project
rm -rf results
snakemake --cores 1                   # while debugging, call Snakemake directly: stops at the first failure
ls results results/filtered
rm -rf results
snakemake --cores 1 --keep-going      # sample1 and sample3 still complete
ls results
```
Now repair the rule. The committed `workflow/rules/qc.smk` is the working version, so simply restore it:
```bash
git restore workflow/rules/qc.smk     # back to the committed rule (the one-line shell: command)
```
*(Retyping it by hand also works, but any difference from the commit, even a space, makes
`datalad status` report the file as modified. `git restore` is the safe way to abandon an experiment.)*
Then finish the job:
```bash
snakemake --cores 2 --rerun-incomplete    # only the missing pieces run
cat results/summary.tsv
datalad status                        # results differ: recomputed annexed files are plain files now. Why?
git restore results                   # go back to the committed ones
datalad status                        # clean
```
*(While debugging, call `snakemake` directly; record the final, working run with `datalad run`.)*

### Part F — Capstone challenge 🏆

Extend the project so that it:
1. adds a rule `gc_content` (from Lesson 1) and puts the GC fraction in a third summary column;
2. has a `log:` on every rule and a per-rule conda env where you use an external tool;
3. passes `snakemake --lint` with as few warnings as you can manage;
4. produces a `report.html`;
5. is recorded with `datalad run`, so that `datalad clone` + `datalad get data` + deleting
   `results/` + `snakemake --cores 2` reproduces `results/summary.tsv` exactly;
6. has a `README.md` explaining how to run it, using the checklist from Lesson 4.

### On your own

1. Write a SLURM profile `profiles/slurm/config.yaml` for *your* cluster (partition,
   account, default memory/time) — don't run it yet; ask your admins to review it. (Without the
   plugin, Snakemake answers `invalid choice: 'slurm'`; that is expected on a laptop.)
2. Browse the [Snakemake workflow catalog](https://snakemake.github.io/snakemake-workflow-catalog/)
   and open one pipeline in your field. Find its `workflow/Snakefile`, `config/` and `envs/`.
3. Add a tiny reference genome under `resources/` with `datalad download-url` (or as a
   subdataset — DataLad Lesson 4) and use it in a rule.
4. Combine DataLad Lesson 6 with this one: record a run with `datalad containers-run`
   so the container image is part of the provenance (needs the extension: `pip install datalad-container`).

### Questions

1. Why run `snakemake` from the project root instead of inside `workflow/`?
2. How do Git, git-annex, DataLad and Snakemake each contribute to reproducing a result?
3. Why must you `datalad get` input data before running Snakemake in a fresh clone?
4. What does `--keep-going` do, and why does it matter for 200-sample runs?
5. What changes in the Snakefile when you move from a laptop to a cluster?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. Paths such as `data/{sample}.fastq` and `results/…` are relative to the working directory.
   Running from the root makes them consistent everywhere, and Snakemake still finds
   `workflow/Snakefile` by itself.
2. **Git** versions the pipeline, config and environment files; **git-annex** pins the exact
   data (checksums) and tracks where copies live; **DataLad** ties them together and records
   the command, inputs and outputs of each run; **Snakemake** defines how inputs become
   outputs and records parameters, code and environments for each output.
3. A clone has only the annex *symlinks*, not their content. Without the content, jobs that
   need the inputs fail — `datalad get` (or `git annex get`) fetches it first. (`datalad run -i`
   does this automatically.)
4. It lets independent jobs continue after one fails, so a single bad sample doesn't stop
   the other 199; you then fix the failure and re-run only what's missing.
5. **Nothing.** You add a profile (executor, job limits, default resources). The rules,
   including `threads` and `resources`, stay the same.

</details>

**Previous:** [Lesson 4](04-environments-and-provenance.md) · 🎉 **Part complete!**
See the [cheat sheet](../cheatsheet.md).
