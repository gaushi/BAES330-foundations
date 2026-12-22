# Homework

One broken-on-purpose assignment for each stage of the Git, git-annex, DataLad, Snakemake and FAIR lessons. Each folder has a
`HOMEWORK.md` (the task, with **hints** in collapsed sections at the end) and a `setup.sh` that builds the broken
repository. Work alone unless it says otherwise, try each part **before** opening its hint, and write your answers down as you go.
Your instructor posts the answers after the deadline.

| Homework | After | You need | About |
|---|---|---|---|
| [HW1 — Rescue mission](hw1-rescue/HOMEWORK.md) | Git Lessons 3–4 | git | 45 min |
| [HW2 — Pull requests, in a pair](hw2-pr-pair/HOMEWORK.md) | Git Lesson 7 | git, GitHub account, a partner (solo variant in the hints) | 60 min |
| [HW3 — Where is my data?](hw3-where-is-my-data/HOMEWORK.md) | git-annex Lessons 1–3 | git-annex | 45 min |
| [HW4 — Re-run or reproduce?](hw4-rerun-or-reproduce/HOMEWORK.md) | DataLad Lessons 2–3 | datalad, git-annex | 45 min |
| [HW5 — Why did it re-run?](hw5-why-rerun/HOMEWORK.md) | Snakemake Lessons 1–3 | snakemake | 45 min |
| [HW5b — Pin the tool](hw5b-pin-the-tool/HOMEWORK.md) (optional bonus) | Snakemake Lesson 4 | snakemake, conda 24.7.1 or newer | 45 min |
| [HW6 — Make it fail on purpose](hw6-fail-on-purpose/HOMEWORK.md) | Snakemake Lessons 4–5 | snakemake | 45 min |
| [HW7 — Review a sample sheet](hw7-sample-sheet-review/HOMEWORK.md) | FAIR Lesson 1 | python3; **your instructor gives you a sheet number** | 45 min |
| [HW8 — Audit a dataset](hw8-audit/HOMEWORK.md) | FAIR Lesson 2 | python3; **your instructor tells you A or B** | 60 min |

```bash
bash homework/hw1-rescue/setup.sh ~/rescue     # always give a NEW folder name
```
HW1–HW6 have a `setup.sh` that builds the broken project. HW7 and HW8 come with their files: for HW7 the instructor gives you a number and you use `hw7-sample-sheet-review/files/sheet_NN.tsv`; for HW8 you audit `dataset_A` or `dataset_B`, whichever the instructor names.
Times are estimates. git-annex files are read-only: to delete a practice folder use `chmod -R u+w <folder> && rm -rf <folder>`.
