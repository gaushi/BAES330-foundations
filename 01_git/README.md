# Part 1 — Git & GitHub: Hands-On Lessons

A practical, exercise-driven introduction to Git and GitHub. Every lesson has a short
concept section followed by exercises you type in your own terminal.

## Lessons

| # | Lesson | You will learn |
|---|--------|----------------|
| 1 | [Your first repository](lesson-01-first-repository.md) | `init`, `status`, `add`, `commit`, the three areas |
| 2 | [History & ignoring files](lesson-02-history-and-gitignore.md) | `log`, `diff`, `show`, `.gitignore` |
| 3 | [Undoing things](lesson-03-undoing-things.md) | `restore`, `commit --amend`, `revert`, `reset`, `reflog` |
| 4 | [Branches](lesson-04-branches.md) | `branch`, `switch`, `merge` |
| 5 | [Merge conflicts](lesson-05-merge-conflicts.md) | causing and resolving conflicts |
| 6 | [GitHub & remotes](lesson-06-github-and-remotes.md) | `remote`, `push`, `pull`, `clone`, `fetch` |
| 7 | [Collaboration & pull requests](lesson-07-pull-requests-and-collaboration.md) | forks, pull requests, feature-branch workflow |
| 8 | [Power tools](lesson-08-extras.md) | `stash`, `rebase`, tags, `cherry-pick`, aliases, optional Git prompt |
| ⭐ | [Cheat sheet](git-cheatsheet.md) | every command from this part on one page |

## Slides

- [`slides/git-intro.pdf`](slides/git-intro.pdf): the whole of Part 1 (25 slides).
- [`slides/git-session1.pdf`](slides/git-session1.pdf): Session 1 only: the first-day introduction, then the Lesson 1 activities and a short `.gitignore` demo (21 slides; the "On your own" tasks are in the lesson files; Lesson 2 is read at home).
- [`slides/git-session2.pdf`](slides/git-session2.pdf): Session 2 only: a Lesson 2 warm-up, then the Lesson 3 (undo) and Lesson 4 (branches) activities and the Homework 1 introduction (26 slides; the two merge animations advance step by step, so the PDF has 31 pages).
- [`slides/git-session3.pdf`](slides/git-session3.pdf): Session 3 only: a Lessons 3-4 and Homework 1 warm-up, then the Lesson 5 (merge conflicts) and Lesson 6 (GitHub and remotes) activities (24 slides).
- [`slides/git-session4.pdf`](slides/git-session4.pdf): Session 4: a Lessons 5-6 warm-up, the Lesson 7 (pull requests) activities, then the git-annex introduction and Annex Lesson 1 activities, a preview of annex Lessons 2-4, and the Homework 2 introduction (46 slides, with diagrams).

## Homework

After the lessons there is a broken-on-purpose [homework](../homework/README.md) for Git, git-annex and DataLad, with hints.
Your instructor posts the answers after the deadline.

## Before you start

1. **Install Git** and check it works:
   ```bash
   git --version
   ```
2. **Tell Git who you are** (once per computer — this goes into every commit you make):
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```
3. **Pick an editor Git will open** for commit messages (optional — the default is often vim):
   ```bash
   git config --global core.editor "nano"     # or "vim", or "code --wait" for VS Code
   ```
   > **Stuck in vim?** Press `Esc`, type `:wq`, press `Enter` to save and quit.

## How to work through the lessons

- Type every command yourself — don't copy-paste blocks blindly. Read the output.
- Run `git status` constantly. It is the single most useful command in Git.
- Each lesson ends with **"On your own"** tasks and **questions**. Answers are at the
  bottom of each lesson — try first, then check.
- All lessons use the same practice folder, `~/git-practice`, and build on each other.

## Record your terminal (optional)

Recording is **optional** (your instructor may ask for it). Install, the credentials warning and
`tools/check_cast.py` are described in **[RECORDING.md](../RECORDING.md)**. Short version:

```bash
asciinema rec <lastname>_git_L01.cast -t "Git Lesson 1" -i 2    # -i 2 trims pauses > 2 s
# ... do the exercise ...
exit                                                            # stop recording
python3 tools/check_cast.py <lastname>_git_L01.cast --expect "git init"
```
> ⚠️ Everything that appears on your screen is recorded. Never type a real password or token on the command line.

## Related course

- [**git-annex for Bioinformatics**](../02_git-annex/README.md) — managing large sequencing and reference files with Git (introduction + 4 lessons + cheat sheet). Take it after Lesson 6 or later.
- [**DataLad for Genomics**](../03_datalad/README.md) — datasets, provenance (`datalad run`), nested datasets and sharing, built on Git + git-annex (introduction + 6 lessons + cheat sheet). Take it after Part 2 (git-annex).
