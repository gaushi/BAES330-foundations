# Lesson 1 — Your First Repository

**Goal:** create a Git repository, and understand how a change travels from your files
into Git's history.

**Commands:** `git init` · `git status` · `git add` · `git commit` · `git log --oneline`

---

## 1. What is Git?

Git is a **version control system**: it records snapshots of a folder over time, so you can

- see **what** changed, **when**, and **who** changed it
- **go back** to any earlier version if something breaks
- try new ideas in parallel (**branches**) without touching working code
- **collaborate** with other people (via GitHub)

**Git ≠ GitHub.**
- **Git** is the tool that runs on your computer.
- **GitHub** is a website that hosts Git repositories so people can share them.

Lessons 1–5 are pure Git. GitHub arrives in Lesson 6.

## 2. The three areas

Every change moves through three places:

```
 Working directory  ──git add──▶  Staging area  ──git commit──▶  Repository
 (files you edit)                 (next snapshot)                 (saved history)
```

| Area | What it is |
|------|------------|
| **Working directory** | Your actual files, as you edit them |
| **Staging area** | The changes you've *chosen* to include in the next snapshot |
| **Repository** | The permanent history of snapshots (**commits**), stored in a hidden `.git/` folder |

**Why have a staging area at all?** Imagine you edited 5 files, but only 2 of them belong
to the same bug fix. You stage just those 2 and commit them together. Each commit then
represents **one clean, meaningful change** — which makes history easy to read and undo.

### What is `.git`?

`git init` creates one hidden folder, `.git`, inside your project. **That folder *is* the
repository**: every commit, every branch, the staging area and the settings live inside it.
Everything else in the project folder is just your working directory.

```bash
ls -a      # -a shows hidden files: you will see .git
ls .git    # objects/ (commits and file contents), refs/ (branches), HEAD, index, config
```

- **Don't edit it by hand**, and don't copy files into it. Git manages it for you.
- **Delete `.git` and you lose the history**: your files stay, but the project is no longer a repository.
- Because the whole history is inside, **copying a project folder with its `.git`** copies the full history.
- Never create a repository inside another repository (a second `.git` under the first).

## 3. The core commands

| Command | What it does |
|---------|--------------|
| `git init` | Turns the current folder into a Git repository |
| `git status` | Shows the state of your files — **run it constantly** |
| `git add <file>` | Moves a file's changes into the staging area (`git add .` = everything) |
| `git commit -m "message"` | Saves everything staged as a new snapshot |
| `git log --oneline` | Lists your commits, one per line |

## 4. The life of a file

| State | Meaning |
|-------|---------|
| **Untracked** | Git has never seen this file |
| **Staged** | Ready to go into the next commit |
| **Committed** | Safely stored in history, unchanged since |
| **Modified** | Tracked, but changed since the last commit |

```
Untracked ──add──▶ Staged ──commit──▶ Committed ──edit──▶ Modified ──add──▶ Staged ...
```

## 5. Writing good commit messages

Write a short summary in the **imperative mood**, as if finishing the sentence
*"This commit will…"*:

| ✅ Good | ❌ Avoid |
|--------|---------|
| `Add todo list` | `todo added` |
| `Fix typo in notes` | `fixed stuff` |
| `Add login page` | `changes` |

---

## Exercise 1

Read the output of **every** `git status` before moving on — that's where the learning is.

> **Before you start:** Git needs to know who you are, or your first commit fails with
> *"Author identity unknown"*. If you have not done this yet (see the [Git README](README.md#before-you-start)):
> `git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"`.
>
> **Don't be alarmed:** `git init` may print a long *hint* about the default branch name (`master`).
> It is only a hint. We rename the branch to `main` in Lesson 4.

```bash
# 1. Create a project folder and turn it into a repository
mkdir ~/git-practice && cd ~/git-practice
git init
git status

# 2. Create a file and check its state
echo "# My Notes" > notes.md
git status            # What state is notes.md in?

# 3. Stage it
git add notes.md
git status            # How did the message change?

# 4. Commit it
git commit -m "Add notes file"
git status            # "nothing to commit, working tree clean"

# 5. Change the file
echo "Git tracks snapshots" >> notes.md
git status            # What state is it in now?

# 6. Stage and commit the change
git add notes.md
git commit -m "Add first note"

# 7. Look at your history
git log --oneline
```

> **Shell tip:** `>` **overwrites** a file; `>>` **appends** to it. You'll need this
> distinction in Lesson 2.

### On your own

1. Create a second file, `todo.md`, with one line of text, and commit it **in its own
   commit** with a good message.
2. Open `todo.md` in a text editor, add a line, and commit that change too.

You should now have **4 commits** in `git log --oneline`.

### Questions

1. In step 2 the file was **"untracked"**, but in step 5 it was **"modified"**. Why the
   difference?
2. What happens if you run `git commit` *without* running `git add` first? Try it.

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. **Untracked** means Git has never seen the file. Once it has been committed, Git tracks
   it and compares it to the last snapshot — so any later edit makes it **modified**.
2. Git refuses: *"no changes added to commit"*. **Git only commits what is staged.**
   Editing a file is not enough — `git add` is what puts the change into the next commit.

</details>

**Next:** [Lesson 2 — History & ignoring files](lesson-02-history-and-gitignore.md)
