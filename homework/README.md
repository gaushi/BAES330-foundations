# Homework

One broken-on-purpose assignment for each stage of the Git, git-annex and DataLad lessons. Each folder has a
`HOMEWORK.md` (the task, with **hints** in collapsed sections at the end) and a `setup.sh` that builds the broken
repository. Work alone unless it says otherwise, try each part **before** opening its hint, and write your answers down as you go.
Your instructor posts the answers after the deadline.

| Homework | After | You need | About |
|---|---|---|---|
| [HW1 — Rescue mission](hw1-rescue/HOMEWORK.md) | Git Lessons 3–4 | git | 45 min |
| [HW2 — Pull requests, in a pair](hw2-pr-pair/HOMEWORK.md) | Git Lesson 7 | git, GitHub account, a partner (solo variant in the hints) | 60 min |
| [HW3 — Where is my data?](hw3-where-is-my-data/HOMEWORK.md) | git-annex Lessons 1–3 | git-annex | 45 min |
| [HW4 — Re-run or reproduce?](hw4-rerun-or-reproduce/HOMEWORK.md) | DataLad Lessons 2–3 | datalad, git-annex | 45 min |

```bash
bash homework/hw1-rescue/setup.sh ~/rescue     # always give a NEW folder name
```
Times are estimates. git-annex files are read-only: to delete a practice folder use `chmod -R u+w <folder> && rm -rf <folder>`.
