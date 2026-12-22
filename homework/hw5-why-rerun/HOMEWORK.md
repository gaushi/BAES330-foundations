# Homework 5 — Why did it re-run? (about 45 min)

> **Homework.** Work through it **alone** (a classmate is welcome where noted). Try each part **before** opening its hint, and open hints one at a time.
> Write your answers in a file as you go; mistakes are fine and useful. **Answers are posted after the deadline** (`ANSWERS.md`).
> If you get stuck for more than 15 minutes on one part, write down where, and move on.


```bash
bash setup.sh ~/why && cd ~/why
cat Snakefile config.yaml
ls -l counts results
```
The workflow was run to completion. Afterwards **five things changed** (you can see them with `cat`, `ls -l` and `git`-style
thinking: compare `config.yaml`, `scripts/count.py`, the file times in `data/`, what is missing in `counts/`).

**Part 1 — predict (15 min), before running anything.** Fill in what the dry run `snakemake -n` will say (it prints a `reason:` for every job):

| Job | Will it run? | Reason (predicted) | Reason (actual) |
|---|---|---|---|
| count s1 | | | |
| count s2 | | | |
| count s3 | | | |
| count s4 | | | |
| merge | | | |
| all | | | |

**Part 2 — check (10 min).** Run `snakemake -n`. Read every `reason:` line.
Find your wrong predictions. **Two of the five changes were not noticed at all, or were noticed in a way you did not expect.**
Which two? Which jobs ran for more than one reason?

**Part 3 — decide (15 min).**
1. A change was made to `scripts/count.py` but **no job says "code changed"**. Why does Snakemake not see it? Fix the *Snakefile* so a
   script edit is noticed next time (hint: what does Snakemake know about files that appear only inside a `shell:` string?). Verify with `snakemake -n`.
2. `touch data/s2.txt` did not re-run `count s2`. Why not? (Compare with what a `Makefile` would do.)
3. The `s1` job re-runs for **one** reason only. Which change, and why does it hit every sample?
4. Run `snakemake -n --rerun-triggers mtime`. Which jobs disappear? Is that **good or dangerous**? When would you use `mtime` only?
5. Run the workflow for real. Check `results/merged.tsv`: are all four samples present, and was the new cutoff applied to all?

**Part 4 — one sentence each:** (a) which of the five changes would a plain `Makefile` have noticed, and which not? (b) what would you tell a labmate who says
"I only edited the script, why did nothing run?"

---

## Hints

### Part 1: predicting
<details><summary>Hint 1</summary>

Compare `config.yaml` with the numbers printed by `ls -l counts`. Which files are missing? Which sample is new?
</details>
<details><summary>Hint 2</summary>

Snakemake remembers more than file times: it also remembers the **parameters**, the **input files** and the **code** of each rule when it last ran.
</details>

### Part 2: checking
<details><summary>Hint</summary>

Read only the `reason:` lines of `snakemake -n`. A job can have several reasons separated by semicolons.
</details>

### Part 3: deciding
<details><summary>Hint: the silent script edit</summary>

Snakemake only knows what appears in `input:`, `output:`, `params:` and `script:`/`run:` blocks. The script is just text inside `shell:`. How could you make it an input?
</details>
<details><summary>Hint: the fix</summary>

```python
rule count:
    input: data="data/{sample}.txt", script="scripts/count.py"
    shell: "python {input.script} {input.data} {output} {params.cut}"
```
</details>
<details><summary>Hint: touch</summary>

Does the **content** of `data/s2.txt` differ from what it was at the last run?
</details>
<details><summary>Hint: mtime only</summary>

Compare the job list with and without `--rerun-triggers mtime`. Which jobs vanished, and are their results still right?
</details>
