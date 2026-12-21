# Lesson 4 — Software Environments & Provenance

**Goal:** make a workflow record *which software* produced each result, and produce
evidence of what ran, when and why.

**Keywords:** `conda:` · `container:` · `report()`
**Commands:** `--use-conda` · `--list-conda-envs` · `--report` · `--summary` · `--detailed-summary` · `--lint`

**Prerequisite:** [Lesson 3](03-config-logs-resources.md) — your config-driven workflow in
`~/snakemake-practice`.

> **Needs a recent conda** for Part B (Snakemake 9 requires conda ≥ 24.7.1; with `datalad`
> active, check `conda --version`). An older one stops with "Conda must be version 24.7.1 or
> later". Fix it for this course by adding a newer conda to the `datalad` environment only:
>
> ```bash
> conda install -n datalad -c conda-forge "conda>=24.7.1"   # about 6 minutes with an old conda
> conda activate datalad && conda --version                  # now 24.7.1 or newer
> ```
>
> This only adds packages. Afterwards `pip check` may complain that conda wants a newer
> `packaging`; it did not affect Snakemake, DataLad or this lesson. (Installing Miniforge also works.)
> If you can't create environments, read Part B and do Parts C–E.

---

## 1. "Which version of the tool?" — the other half of reproducibility

The same rule with a different version of `samtools`, `STAR` or `seqtk` can produce
different results. Snakemake lets each rule *declare* its software:

```python
rule seqtk_stats:
    input:  "data/{sample}.fastq"
    output: "results/{sample}.fqchk.txt"
    conda:  "envs/seqtk.yaml"
    shell:  "seqtk fqchk {input} > {output}"
```
with `envs/seqtk.yaml`:
```yaml
channels:
  - conda-forge
  - bioconda
dependencies:
  - seqtk=1.4          # PIN the version!
```
Run with `snakemake --use-conda --cores 2` and Snakemake **creates the environment
automatically** (once, cached under `.snakemake/conda/`) and runs the rule *inside* it.

| Practice | Why |
|----------|-----|
| One environment file per tool/rule | Small, fast, no dependency conflicts |
| **Pin versions** (`seqtk=1.4`) | The environment is the same next year |
| Keep `envs/*.yaml` in Git | The software is versioned with the code |
| Changing an env file | Snakemake detects it and re-runs the affected rules (the `software-env` trigger) |

## 2. Containers (for maximum reproducibility)

Conda pins versions; **containers** pin the *entire* operating system layer:

```python
container: "docker://continuumio/miniconda3:24.7.1-0"       # for the whole workflow

rule x:
    container: "docker://quay.io/biocontainers/seqtk:1.4--h577a1d6_2"   # or per rule
```
Run with `--use-apptainer` (Apptainer/Singularity, common on HPC clusters). You can combine
both: conda environments *inside* a container.

## 3. Provenance: evidence of what happened

| Command | Gives you |
|---------|-----------|
| `snakemake --summary` | Every output: rule, date, status (`ok`, `update pending`…) |
| `snakemake --detailed-summary` | Plus the exact **shell command** and inputs |
| `snakemake --list-changes input\|params\|code` | Which outputs are stale and why |
| `snakemake --report report.html` | A self-contained **HTML report**: workflow graph, rules' code, runtimes, plus the results you mark with `report()` |
| `snakemake --lint` | A style/reproducibility checker for your workflow |

### A report you can attach to a paper

```python
rule summarize:
    ...
    output:
        report("results/summary.tsv", caption="report/summary.rst", category="Summary")
```
`caption` is a small `.rst` text file describing the result. Reports need the `pygments`
package (included in the conda install of Snakemake).

## 4. A reproducibility checklist

- [ ] All software versions pinned (conda env files or containers)
- [ ] Config file for every setting; no magic numbers in rules
- [ ] Random seeds set (e.g. a `seed` entry in the config, passed to tools via `params`)
- [ ] Reference genome *version* and source recorded (Lesson 5: git-annex `addurl`)
- [ ] Every rule has a `log:`
- [ ] Snakefile, config and env files committed to Git; data tracked by git-annex
- [ ] A `README` says how to run it: `snakemake --use-conda --cores N`

---

## Exercise 4

```bash
cd ~/snakemake-practice
mkdir -p envs
```

### Part A — Check your workflow with the linter

```bash
snakemake --lint 2>&1 | head -40
```
Read the messages. Which of your rules lack a `log:`? Which lack a `conda:`/`container:`?
(Linting is a suggestion list, not a failure.)

### Part B — A rule with its own conda environment

Create `envs/seqtk.yaml`:
```yaml
channels:
  - conda-forge
  - bioconda
dependencies:
  - seqtk=1.4
```
Append to your `Snakefile`:
```python
rule seqtk_stats:
    input:
        "data/{sample}.fastq"
    output:
        "results/{sample}.fqchk.txt"
    log:
        "logs/seqtk_stats/{sample}.log"
    conda:
        "envs/seqtk.yaml"
    shell:
        "seqtk fqchk {input} > {output} 2> {log}"
```
```bash
snakemake -n --use-conda results/sample1.fqchk.txt        # plan
snakemake --use-conda --cores 1 results/sample1.fqchk.txt # first run builds the env (slow)
head results/sample1.fqchk.txt
snakemake --list-conda-envs --use-conda results/sample1.fqchk.txt   # where did it go?
```
The first run takes a few seconds to a few minutes (it downloads the package). A warning about
*strict channel priorities* is harmless. `--list-conda-envs` only lists the environments of the jobs
in the plan, so name the target (without one, the plan is just `rule all`, which uses no environment).
If conda's default solver errors, add `--conda-frontend conda`.

Now change the pin to `seqtk=1.3` in `envs/seqtk.yaml` and:
```bash
snakemake -n --use-conda results/sample1.fqchk.txt        # what reason does it give?
```
*(Change it back afterwards, or let it rebuild — your choice.)*

### Part C — Reports

Create `report/summary.rst` with one line of text, e.g.
`Reads that passed the length filter, per sample.`, and change `rule summarize`'s output to:

```python
    output:
        report("results/summary.tsv", caption="report/summary.rst", category="Summary")
```
```bash
snakemake --cores 2                   # re-run if needed
snakemake --report report.html
```
If it stops with "Python package pygments must be installed" (a Snakemake installed with `pip` does
not include it), run `pip install pygments` and repeat. Open `report.html` in a browser. Find: the workflow graph, the rule code, run statistics,
and your summary table.

### Part D — The paper trail

```bash
snakemake --summary | column -t -s $'\t' | head
snakemake --detailed-summary | cut -c1-200 | head -4
sed -i 's/min_length: .*/min_length: 90/' config/config.yaml
snakemake --list-changes params
snakemake -n                          # the plan reflects it
snakemake --cores 2
```

### Part E — Simulate "someone else runs it"

```bash
cd ~
rm -rf snakemake-copy && mkdir snakemake-copy
cp -rL snakemake-practice/{Snakefile,config,envs,report,data} snakemake-copy/ 2>/dev/null   # -L: copy file contents, not symlinks
cd snakemake-copy
snakemake --cores 2                   # needs no conda here; a rule with `conda:` would also need --use-conda
diff results/summary.tsv ../snakemake-practice/results/summary.tsv && echo IDENTICAL
cd .. && rm -rf snakemake-copy
```
Same code + config + data → identical results. *This* is reproducibility.

> **Why `cp -rL`?** If `~/snakemake-practice` is a DataLad dataset (as after the Snakemake 2–3 session),
> `data/*.fastq` are *symlinks* into `.git/annex/objects/`. A plain `cp -r` copies the symlinks, which
> point nowhere in the new folder, and Snakemake stops with `MissingInputException ... data/sample1.fastq`.
> `-L` copies the file contents instead. (The proper tool for sharing a dataset is `datalad clone`, Lesson 5.)

### On your own

1. Add a second rule with its own env, e.g. `samtools` (`envs/samtools.yaml`), that runs
   `samtools --version > results/samtools_version.txt`. Use `--use-conda`.
2. Add a `container:` directive to a rule (you don't need to run it) and look at what
   `snakemake -n --use-apptainer` says. Without Apptainer/Singularity installed it stops with
   "The apptainer or singularity command has to be available": expected on a laptop, and fine on an HPC cluster.
3. Make `snakemake --lint` print fewer warnings by adding logs and conda envs to your rules.
4. Write a short README for `~/snakemake-practice` using the checklist in section 4.

### Questions

1. Why pin the version in an environment file?
2. What happens when you edit `envs/seqtk.yaml`?
3. When would you choose a container over conda?
4. What's the difference between `--summary` and `--report`?
5. Name three things besides the Snakefile that must be versioned for a result to be reproducible.

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. An unpinned `seqtk` installs the *newest* version at the time — different next year,
   possibly with different behavior. Pinning fixes the version.
2. Snakemake notices the environment definition changed (the `software-env` trigger) and
   plans to re-run the rules that use it; it also builds the new environment.
3. When you need the whole OS-level stack fixed, on HPC systems that prefer containers, or
   for tools that are hard to install with conda.
4. `--summary` is a quick text table of file statuses in the terminal. `--report` is a
   shareable HTML document with workflow, code, statistics and results.
5. The **config**, the **environment definitions**, the **input data** (and reference
   genome versions), and the **scripts** the rules call — plus any random seeds.

</details>

**Previous:** [Lesson 3](03-config-logs-resources.md) · **Next:** [Lesson 5 — Real projects](05-real-projects.md)
