# Homework 1 — Rescue mission (about 45 min)

> **Homework.** Work through it **alone** (a classmate is welcome where noted). Try each part **before** opening its hint, and open hints one at a time.
> Write your answers in a file as you go; mistakes are fine and useful. **Your instructor posts the answers after the deadline.**
> If you get stuck for more than 15 minutes on one part, write down where, and move on.


**Before you start.** `setup.sh` is in this folder of the course repository, so you need a copy of the course
repository on your computer (clone or download it). Build the practice repository in a **new folder outside
`git-practice`** (never put one repository inside another).

A teammate left you this repository. Three things are wrong. **Do not delete the folder and start over.**

```bash
bash setup.sh ~/rescue      # setup.sh is in this folder; ~/rescue must be a new folder
cd ~/rescue
git log --oneline
```

1. **Find the lost work.** Someone ran `git reset --hard` and the last day of work (new samples and an
   analysis script) disappeared. Bring it back **without retyping it**. Hint: `git reflog`.
2. **A credential is in the history.** A file with a key and password was committed. Find which commit added it.
   Then: (a) stop tracking it and ignore it going forward, (b) say what else must be done because it is
   in the history (the keys here are fake, but treat them as real). *Write your answer in `homework.md`.*
3. **Conflict markers were committed.** Fix `notes.md` so it has one primary line (choose V3-V4) and commit with a clear message.

Finish by running `git log --oneline --all` and `git status`. Then **explain in your own words**, in `homework.md`,
what each of your three fixes did to the history (added a commit, or rewrote history?).

## What to submit (on Canvas)

Upload **two files** to the Homework 1 assignment:

1. **`homework.md`**: copy this template and fill it in. Short answers are fine; commands go in backticks.
   The fields match how it is graded (*what was wrong* = diagnosis, *fix* = the repair, *learned* = reflection).

```markdown
# Homework 1: Rescue mission (<netid>)

## Problem 1: Lost work
- **What was wrong:**
- **Fix (commands):**
- **Added a commit, or rewrote history?**
- **What I learned:**

## Problem 2: Credential in the history
- **What was wrong:**
- **Fix (commands):**
- **What else must be done, and why:**
- **Added a commit, or rewrote history?**
- **What I learned:**

## Problem 3: Conflict markers
- **What was wrong:**
- **Fix (commands):**
- **Added a commit, or rewrote history?**
- **What I learned:**
```

2. **`<netid>_hw1.zip`**: your whole repository, including its hidden `.git` folder. The history inside it is how
   your fixes are checked. Make it from your home folder:

```bash
cd ~
zip -r <netid>_hw1.zip rescue      # replace <netid> with yours; install zip first if needed (sudo apt install zip)
```

Do not rename or delete anything inside `rescue` before zipping. Recording your terminal is optional
(see `RECORDING.md`); you do not need to submit a recording.

---

## Hints

### Part 1: the lost work
<details><summary>Hint 1</summary>

`git log` only shows where `main` points **now**. Git also keeps a diary of everywhere `HEAD` has been: `git reflog`.
</details>
<details><summary>Hint 2</summary>

In the reflog, find the line that says `commit: Add S3, S4 and analysis script` and copy its short id (the first column).
`git show <id>` lets you look before you touch anything.
</details>
<details><summary>Hint 3</summary>

You want that commit's changes back **on top of** where you are now: `git cherry-pick <id>`. (Other ways exist; this one adds a commit and rewrites nothing.)
</details>

### Part 2: the credential
<details><summary>Hint 1</summary>

`git log --oneline -- .env` lists the commits that touched that file.
</details>
<details><summary>Hint 2</summary>

To stop tracking a file but keep it on disk: `git rm --cached .env`. To keep it from coming back: add `.env` to `.gitignore`. Commit both.
</details>
<details><summary>Hint 3</summary>

Think about who could already have a **copy** of the old history (a clone, GitHub). What does that mean for the credential itself?
</details>
<details><summary>Hint 4</summary>

**Rotating** a key or password means creating a **new** one and **cancelling (revoking)** the old one, so the old one no longer works anywhere. Once the old key is dead, a copy of it in the history cannot be used.
</details>

### Part 3: the conflict markers
<details><summary>Hint</summary>

Open `notes.md`. Delete the three marker lines (`<<<<<<<`, `=======`, `>>>>>>>`) and the line you do not want. Then `git add notes.md` and `git commit`.
</details>
