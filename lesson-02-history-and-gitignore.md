# Lesson 2 — History & Ignoring Files

<!-- flipped -->
> **Flipped class: do this lesson _before_ class** (about 45 min). Record the **Exercise** with
> asciinema as `<lastname>_git_L02.cast`, check it with `python3 tools/check_cast.py <file> --expect "git diff" --expect "git log" --expect ".gitignore"`,
> and submit it on Canvas. Details: [FLIPPED.md](FLIPPED.md).

**Goal:** explore your project's history, see exactly what changed, and keep unwanted
files (secrets, logs) out of Git.

**Commands:** `git log` · `git show` · `git diff` · `git diff --staged` · `.gitignore`

**Prerequisite:** [Lesson 1](lesson-01-first-repository.md) — you have `~/git-practice`
with a few commits.

---

## 1. Viewing history — `git log`

| Command | Shows |
|---------|-------|
| `git log` | Full details: hash, author, date, message |
| `git log --oneline` | One line per commit |
| `git log --stat` | Which files each commit changed |
| `git log -p` | The actual line-by-line changes in each commit |
| `git log --oneline --graph --all` | A drawing of history, including branches (great in Lesson 4) |

- Every commit has a unique **hash** (e.g. `781bcbc…`) — its ID. The first 7 characters
  are usually enough to refer to it.
- **HEAD** means *"where you are right now"* — normally the latest commit on your branch.
- Press `q` to exit a long log.

## 2. Seeing what changed — `git diff`

Remember the three areas? `git diff` compares between them:

```
Working dir  ◀─ git diff ─▶  Staging  ◀─ git diff --staged ─▶  Last commit
```

| Command | Compares |
|---------|----------|
| `git diff` | Changes you have **not staged** yet |
| `git diff --staged` | Changes you **have staged** — exactly what the next commit will contain |
| `git diff <hash1> <hash2>` | Any two commits |
| `git show <hash>` | A single commit: its message plus its changes |

In the output, lines starting with `+` were **added** and lines starting with `-` were
**removed**.

> **Habit worth building:** run `git diff --staged` right before every commit.

## 3. Ignoring files — `.gitignore`

Some files must **never** be committed:

- secrets: `.env`, API keys, passwords
- logs: `*.log`
- generated stuff: `build/`, `node_modules/`, `__pycache__/`

List them in a file named `.gitignore` in the project root:

```gitignore
*.log          # every file ending in .log
.env           # one specific file
build/         # an entire folder
```

> ⚠️ `.gitignore` only affects **untracked** files. If a file is already committed,
> adding it to `.gitignore` will not make Git forget it (Lesson 3 shows how to fix that).

---

## Exercise 2

```bash
cd ~/git-practice
```

### Part A — Explore history

```bash
git log
git log --oneline
git log --stat
git show <hash-of-your-first-commit>      # copy it from git log --oneline
```

### Part B — `diff` in action

```bash
echo "Learn git diff" >> todo.md
git diff                    # your unstaged change, shown with a + line
git add todo.md
git diff                    # empty! Why?
git diff --staged           # there it is
git commit -m "Add diff task to todo"
```

### Part C — `.gitignore`

```bash
echo "password=1234" > .env
echo "debug stuff" > app.log
git status                  # both appear as untracked

echo ".env" > .gitignore    # >  creates the file
echo "*.log" >> .gitignore  # >> APPENDS — a single > here would erase the .env line!
cat .gitignore              # must show BOTH lines

git status                  # what happened to .env and app.log?
git add .gitignore
git diff --staged           # confirm: only .gitignore is going in
git commit -m "Add gitignore for secrets and logs"
```

> ⚠️ **Real-world trap:** if you use `>` instead of `>>` on the second line, `.gitignore`
> ends up containing only `*.log`, `.env` stays visible, and it's easy to commit your
> secret by accident. Always read `git status` and `git diff --staged` before committing.
> Accidentally leaked secrets on GitHub are found by bots within minutes.

### On your own

1. Use `git diff <hash1> <hash2>` to compare your **first** commit with your **latest**.
2. **Two versions of one file:**
   - Change `notes.md` and stage it with `git add`.
   - Change `notes.md` **again**, but don't stage this second change.
   - Run `git status`. Why is `notes.md` listed in **two** sections?
   - Compare `git diff` and `git diff --staged`, then stage and commit everything.

### Questions

1. In Part B, why was `git diff` empty right after `git add`?
2. Why do we commit `.gitignore` itself, but not `.env`?
3. In "On your own" #2, why does the same file appear as both staged and not staged?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. Plain `git diff` compares your files with the **staging area**. After `git add`, they
   are identical — the change has moved into staging, which is why `git diff --staged`
   shows it.
2. `.gitignore` contains *project rules* that everyone cloning the repo should share.
   `.env` contains *your* secrets, which must never be shared.
3. `git add` stages a **snapshot of the file at that moment**. Edits made afterwards are
   not included until you `git add` again — so one file can have a staged version and a
   newer unstaged version at the same time.

</details>

**Previous:** [Lesson 1](lesson-01-first-repository.md) ·
**Next:** [Lesson 3 — Undoing things](lesson-03-undoing-things.md)
