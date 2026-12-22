# Homework 5b — Pin the tool (about 45 min)

> **Homework.** Work through it **alone**. Try each part **before** opening its hint, and open hints one at a time.
> Write your answers in a file as you go; mistakes are fine and useful. **Answers are posted after the deadline** (`ANSWERS.md`).
> If you get stuck for more than 15 minutes on one part, write down where, and move on.

**You need** Snakemake with `datalad` active, and **conda 24.7.1 or newer** (`conda --version`; see the note at the top of
Snakemake Lesson 4). For Part 5 also `pip install pygments`.

```bash
bash setup.sh ~/pin && cd ~/pin
cat Snakefile envs/seqtk.yaml
```
A small workflow runs `seqtk fqchk` on two FASTQ files. Its software is **not pinned**.

**Part 1 — lint (5 min).** Run `snakemake --lint`. List every message. Which ones are about *software*, and which about something else?

**Part 2 — run it (10 min).**
1. `snakemake --use-conda --cores 2`. (The first run builds the environment; give it a minute.)
2. Which version of `seqtk` did conda install? Write down how you found out.
3. Save a fingerprint of the results: `md5sum results/*.fqchk.txt > before.md5`.

**Part 3 — pin it (10 min).**
1. Edit `envs/seqtk.yaml` so it pins **the version you found**, so nothing about the software changes.
2. **Predict:** will `snakemake -n --use-conda` plan any jobs? Then check it and read every `reason:`.
3. Run it, then `md5sum -c before.md5`. Were the results different?
4. Why did anything re-run, if you pinned the version you already had?

**Part 4 — an older version, and evidence (10 min).**
1. Change the pin to `seqtk=1.3` and run again. Check `md5sum -c before.md5`. Did the results change?
2. Add a rule `version` that writes the tool's version into `results/seqtk_version.txt`, using the same environment, and make `rule all` ask for it.
   Run it. What does the file say?
3. Which is better evidence about the software that made a result: an identical checksum, or the recorded version? Why?

**Part 5 — logs and a report (10 min).**
1. Give every rule a `log:` and run `snakemake --lint` again. What is still reported?
2. Mark `results/summary.tsv` with `report()` (a one-line caption in `report/summary.rst`) and create `report.html`.
   Find in it: the workflow graph, the code of the rules, and your table.

**Part 6 — one sentence each.**
(a) What does the `software-env` trigger protect you from? (b) Name four things, besides the Snakefile, that someone needs in a year to reproduce your
results. (c) What would you tell a labmate who says "I wrote `seqtk` in the env file, so it is reproducible"?

---

## Hints

### Part 2
<details><summary>Hint: finding the version</summary>

The environment lives under `.snakemake/conda/<hash>/`. Try `conda list -p .snakemake/conda/<hash> seqtk`, or `snakemake --list-conda-envs --use-conda` first to see where it is.
</details>

### Part 3
<details><summary>Hint: predict</summary>

Snakemake stores a fingerprint of the environment **file** for every job, not of the software inside. Did you change the file?
</details>

### Part 4
<details><summary>Hint: the version rule</summary>

`seqtk` prints its version in its usage text, which goes to stderr and exits with an error code. Snakemake runs shell commands with `set -o pipefail`, so
`(seqtk 2>&1 || true) | grep -i '^Version' > {output}` is one way to do it.
</details>

### Part 5
<details><summary>Hint: what lint still says</summary>

One message asks for a `conda:` or `container:` on a rule. Does `summary` need software beyond the shell?
</details>
<details><summary>Hint: report error</summary>

"Python package pygments must be installed": run `pip install pygments` and try again.
</details>
