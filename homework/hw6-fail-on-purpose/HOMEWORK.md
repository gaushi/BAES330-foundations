# Homework 6 — Make it fail on purpose (about 45 min)

> **Homework.** Work through it **alone** (a classmate is welcome where noted). Try each part **before** opening its hint, and open hints one at a time.
> Write your answers in a file as you go; mistakes are fine and useful. **Answers are posted after the deadline** (`ANSWERS.md`).
> If you get stuck for more than 15 minutes on one part, write down where, and move on.


```bash
bash setup.sh ~/fail && cd ~/fail
snakemake --cores 2 results/summary.txt
```

**Part 1 — read a failure (10 min).** The workflow fails. Find, **in this order**: the failing rule, the sample, the log file, the real error.
Which output files exist now? Is `results/summary.txt` complete, partial, or absent? Write the three lines of the log that tell you the cause.

**Part 2 — keep going (10 min).**
1. `snakemake --cores 2 results/summary.txt --keep-going`. What changed in what got done? Is that what you want on a cluster with 300 samples?
2. Fix the data (`d.tsv` is wrong: make its second column numeric) and re-run. How many jobs ran, and why only those?
3. A run of `stats/slow.txt` was **killed half-way** while you were not looking (like a job hitting its time limit). Look at `ls -l stats/` and `cat stats/slow.txt`. Run `snakemake --cores 1 stats/slow.txt` and read what Snakemake says about *incomplete* output. (If it says the directory is **locked**, read why and use `--unlock`; a killed run leaves its lock behind.) Then use `--rerun-incomplete` and explain the difference between "output exists" and "output is complete".

**Part 3 — review a SLURM profile (20 min).** A labmate wants to submit this to ISAAC next week, where our class has **2 nodes with 56 cores and 192 GB RAM each**.
Read `profiles/slurm/config.yaml` and `RUNNING.md` as if it were a **pull request**. Write review comments (at least five) on a copy of this checklist:

| Item | Problem? | Your comment |
|---|---|---|
| `jobs: 1000` | | |
| default `mem_mb`, `cpus_per_task` per job | | |
| default `runtime` | | |
| partition/account correct for us? | | |
| `keep-going`, `rerun-incomplete` missing? | | |
| where does the main `snakemake` process run? | | |
| logs and `latency-wait` | | |
| what happens if 200 students did this at once? | | |

**Part 4 — say it (5 min).** Complete: "Before I submit a large workflow I always …" (three items).

---

## Hints

### Part 1: reading a failure
<details><summary>Hint</summary>

The first error block names the **rule** and the **log file**. Open that log; the last lines are the real Python error. Use `ls stats` to see which jobs finished.
</details>

### Part 2: keep going
<details><summary>Hint 1: fixing the data</summary>

`d.tsv` has two columns separated by a tab. The second column must be a number.
`printf 'x\t1\nx\t2\n' > data/d.tsv` is enough.
</details>
<details><summary>Hint 2: the killed job</summary>

A killed Snakemake leaves the directory **locked** (`snakemake --unlock` removes the lock) and a **partial** output behind
(`snakemake ... --rerun-incomplete` redoes it). Do `--unlock` first, then re-run.
</details>

### Part 3: reviewing the profile
<details><summary>Hint 1</summary>

For every number in the file ask: how does it compare to **2 nodes × 56 cores × 192 GB**, and to what **one** typical job needs?
</details>
<details><summary>Hint 2</summary>

Also ask: what happens if this job fails for one sample out of 300? Which key in the profile would help? Where does the controlling `snakemake` process itself run?
</details>
