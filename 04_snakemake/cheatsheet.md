# Snakemake Cheat Sheet

## A minimal rule (Lesson 1)
```python
rule name:
    input:  "data/{sample}.fastq"
    output: "results/{sample}.txt"
    shell:  "wc -l < {input} > {output}"
```
`{{ }}` writes a literal `{ }` inside `shell:` (e.g. for `awk`).

## Rule directives
| Directive | Purpose |
|-----------|---------|
| `input:` / `output:` | Files needed / created (can be named: `input: a="x", b="y"` → `input.a`) |
| `shell:` / `run:` | A shell command / Python code |
| `params:` | Settings used in the command (change → re-run) |
| `log:` | Per-job log file (`2> {log}`) |
| `benchmark:` | Run-time / memory record |
| `threads:` | CPU cores the job uses (`{threads}`) |
| `resources:` | `mem_mb=`, `runtime=`, GPUs, … |
| `conda:` / `container:` | Software environment |
| `wildcard_constraints:` | Limit what a wildcard may match |
| `temp(...)` / `protected(...)` | Delete after use / make read-only |

## Workflow-level helpers (Lesson 2–3)
```python
configfile: "config/config.yaml"          # → config["key"]
SAMPLES = sorted(glob_wildcards("data/{sample}.fastq").sample)
expand("results/{sample}.txt", sample=SAMPLES)
include: "rules/qc.smk"
```

## Everyday commands
| Command | Meaning |
|---------|---------|
| `snakemake -n` | Dry run (always first!) |
| `snakemake -n -p` | …with commands; the `reason:` for each job is shown by default (older versions needed `-r`) |
| `snakemake --cores 4` | Run with 4 cores (`--cores all` = all) |
| `snakemake --cores 4 <file>` | Build one target |
| `snakemake -F --cores 4` | Force re-run everything (`--forceall`) |
| `snakemake -R <rule> --cores 4` | Re-run a rule and what depends on it |
| `snakemake --config key=value` | Override config |
| `snakemake -k` | `--keep-going` after failures |
| `snakemake --rerun-incomplete` | Redo interrupted jobs |
| `snakemake --touch` | Mark outputs up to date without running |
| `snakemake --use-conda --cores 4` | Use per-rule conda envs |
| `snakemake --use-apptainer --cores 4` | Use containers |
| `snakemake --profile profiles/slurm` | Run with a cluster profile |

## Inspecting (Lessons 2–4)
```bash
snakemake --dag | dot -Tpng > dag.png               # job graph
snakemake --rulegraph | dot -Tpng > rulegraph.png   # rule graph
snakemake --summary                                 # output files + status
snakemake --detailed-summary                        # + commands and inputs
snakemake --list-changes input|params|code          # what is stale, and why
snakemake --list-conda-envs
snakemake --lint                                    # best-practice checker
snakemake --report report.html                      # HTML report (needs pygments)
```

## What triggers a re-run?
Missing output · changed **input** · changed **params** · changed rule **code** · changed
**software environment**. (Restrict with `--rerun-triggers`.)

## Project layout (Lesson 5)
```
config/config.yaml   workflow/Snakefile   workflow/rules/*.smk   workflow/envs/*.yaml
workflow/scripts/    workflow/report/     resources/   data/   results/   logs/
```
Run from the project root. Ignore `.snakemake/`, `logs/`, `report.html`.

## DataLad routine (Git + git-annex underneath)
```bash
datalad create -c text2git -c yoda proj         # once, then, before the first save:
echo '* annex.largefiles=((mimeencoding=binary)or(largerthan=100kb))' >> .gitattributes
datalad save -m "Add workflow"                  # snakefile + config committed first (run needs a clean dataset)
datalad run -m "Run workflow" -i data/ -o results/ "snakemake --cores N"
datalad rerun HEAD                              # replay; "save (notneeded)" = byte-identical
git tag -a v1.0 -m "…"                          # name the result
datalad clone <url> copy && cd copy && datalad get data   # reproduce elsewhere
```
Without DataLad: `git annex get data` → `snakemake` → `git annex add . && git commit`.

## Golden rules
1. **Dry-run (`-n`) before every real run.**
2. Describe *files*, not *steps*: ask for the output you want.
3. Put settings in `config/`, not in rules.
4. Give every rule a `log:`.
5. Pin software (conda/containers); keep the env files in Git.
6. One workflow, any machine: scale with profiles, never by editing rules.
