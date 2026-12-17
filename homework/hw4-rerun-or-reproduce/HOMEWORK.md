# Homework 4 — Re-run or reproduce? (about 45 min)

> **Homework.** Work through it **alone** (a classmate is welcome where noted). Try each part **before** opening its hint, and open hints one at a time.
> Write your answers in a file as you go; mistakes are fine and useful. **Your instructor posts the answers after the deadline.**
> If you get stuck for more than 15 minutes on one part, write down where, and move on.


```bash
bash setup.sh ~/rerun
cd ~/rerun
git log --oneline
```
The dataset has four recorded commands (`RUN1`–`RUN4`) and, **after** them, someone changed two input files.

**Part 1 — predict (10 min, write it down BEFORE running anything).**
For each run, predict what `datalad rerun <commit>` will do to the result file:

| Run | Result file changes? (yes/no) | Why? |
|---|---|---|
| RUN1 count | | |
| RUN2 filter | | |
| RUN3 report | | |
| RUN4 mean | | |

Use `git log`, `git show <commit>` (read the run record in the commit message), and `cat code/*.py`.

**Part 2 — test (20 min).** For each run: `datalad rerun <commit>` then `git diff HEAD~1 --stat` (or `datalad diff`).
Fix your table where you were wrong. Then answer:
1. Which run is **reproducible**, and which just **re-runs**? What is the difference?
2. One run has an **undeclared input**. Which, and how would you have noticed from the record alone? How do you fix the *record*?
3. One run is **not deterministic**. Is `rerun` the right tool to check it? What would you check instead?
4. For the run whose input changed: is the old result *wrong*, or is it *a result of the old data*? How does `datalad` let you get **both** versions?

**Part 3 — repair (10 min).** Re-record RUN2 so the record is **complete** (`-i` for every file it reads). Then show that the dataset is clean (`datalad status` empty) and `git log` shows the new record.

**Part 4 — say it (5 min).** In two sentences: what does a `datalad run` record promise, and what does it *not* promise?

---

## Hints

### Part 1: predicting
<details><summary>Hint 1</summary>

`git log` shows four commits starting `[DATALAD RUNCMD] RUN…`. `git show <commit>` prints the **run record** in the message: command, inputs, outputs.
</details>
<details><summary>Hint 2</summary>

Compare each record with what the script (`cat code/<script>.py`) really reads. Which file does a script read that the record never mentions?
</details>
<details><summary>Hint 3</summary>

Look at the **last** commit: which data files did it change? Which runs read those files?
Also: does any script write something that depends on **when** it runs?
</details>

### Part 2: testing
<details><summary>Hint</summary>

`datalad rerun <commit>` then `git diff HEAD~1 --stat`. If you want to try the next one from a clean state, `git reset --hard <the commit you started from>` (look at `git reflog` if you lose it).
</details>

### Part 3: repair
<details><summary>Hint</summary>

`datalad run -m "..." -i FILE1 -i FILE2 -o OUTPUT "command"`: one `-i` per input. `datalad status` should print nothing before you start (the dataset must be clean).
</details>
