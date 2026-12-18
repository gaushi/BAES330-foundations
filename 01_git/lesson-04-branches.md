# Lesson 4 — Branches

**Goal:** work on new ideas in isolation, then bring them back into the main line of
development.

**Commands:** `git branch` · `git switch` · `git switch -c` · `git merge` ·
`git branch -d` · `git log --oneline --graph --all`

**Prerequisite:** [Lesson 3](lesson-03-undoing-things.md)

---

## 1. What is a branch?

A branch is just a **movable label pointing at a commit**. When you commit, the current
branch's label moves forward to the new commit. **HEAD** points at the branch you're on.

```
                    main
                     ▼
A ── B ── C ── D ── E          (HEAD → main)
```

Create a branch `feature` and commit twice on it:

```
                    main
                     ▼
A ── B ── C ── D ── E
                     \
                      F ── G
                           ▲
                        feature   (HEAD → feature)
```

`main` is untouched — your experiment is fully isolated. Branches are cheap: creating one
is instant, so use them for **every** feature, fix, or experiment.

## 2. Branch commands

| Command | What it does |
|---------|--------------|
| `git branch` | List branches (`*` marks the current one) |
| `git branch <name>` | Create a branch (but stay where you are) |
| `git switch <name>` | Move to a branch — your files change to match it |
| `git switch -c <name>` | Create a branch **and** switch to it |
| `git merge <name>` | Bring `<name>`'s commits into the **current** branch |
| `git branch -d <name>` | Delete a branch that has been merged |
| `git branch -D <name>` | Force-delete a branch, even if unmerged ⚠️ |
| `git branch -m <old> <new>` | Rename a branch |

> You may see `git checkout <branch>` in older tutorials. It does the same as
> `git switch`, but `checkout` does many other things too — `switch` is clearer.

## 3. Two kinds of merge

**Fast-forward** — `main` has not moved since the branch was created. Git just slides the
`main` label forward. No new commit is created.

```
Before:  A ── B ── C (main)            After:  A ── B ── C ── D ── E (main, feature)
                    \
                     D ── E (feature)
```

**Three-way merge** — *both* branches have new commits. Git combines them and creates a
**merge commit** with two parents.

```
Before:  A ── B ── C ── X (main)       After:  A ── B ── C ── X ──── M (main)
                    \                                   \          /
                     D ── E (feature)                    D ──── E (feature)
```

If both branches changed **the same lines**, Git can't decide for you — that's a
**merge conflict** (Lesson 5).

## 4. `master` vs `main`

Older Git versions name the first branch `master`; GitHub and most projects now use
`main`. We'll rename ours and make `main` the default for future repos.

## 5. Keeping your branches tidy

Branches are cheap, so they pile up. Two commands tell you which ones are safe to delete:

```bash
git branch --merged       # branches whose commits are already in your current branch: safe to delete
git branch --no-merged    # branches with work that is NOT merged yet: look before you delete
```

- **Habit:** once a branch is merged, delete it with `git branch -d <name>`. Deleting removes only the
  *label*; the commits stay in history because the merge brought them in.
- An **unmerged** branch still holds real work. `git branch -d` refuses to delete it, and `-D` forces
  it, leaving its commits with **no label** pointing at them.
- A commit that no branch (or tag) points to is called a **dangling** (or unreachable) commit. It is not
  erased at once: `git reflog` still finds it for a while (Lesson 3), and Git cleans it up later.
  Run `git branch --no-merged` *before* you force-delete, so you know what you would be abandoning.

---

## Exercise 4

```bash
cd ~/git-practice
```

### Part A — Rename `master` to `main`

> Already on `main` (`git branch` shows `* main`)? Then skip the rename: `git branch -m master main` would fail because there is no `master`. Just run the last command.

```bash
git branch                               # shows: * master
git branch -m master main
git branch                               # shows: * main
git config --global init.defaultBranch main   # future `git init`s use main
```

### Part B — A feature branch with a fast-forward merge

```bash
git switch -c feature-greeting           # create + switch
git branch                               # * feature-greeting
echo "Hello, Git!" > greeting.md
git add greeting.md
git commit -m "Add greeting"
echo "Branches are cheap" >> greeting.md
git commit -am "Extend greeting"
git log --oneline --graph --all          # where is main? where is feature-greeting?

git switch main
ls                                       # where did greeting.md go?!
git switch feature-greeting
ls                                       # ...and it's back

git switch main
git merge feature-greeting               # look for the words "Fast-forward"
ls                                       # greeting.md is now on main
git branch -d feature-greeting           # merged, so safe to delete
git log --oneline --graph --all
```

### Part C — Diverging branches and a merge commit

```bash
git switch -c feature-todo
echo "Learn branches" >> todo.md
git commit -am "Add branches task to todo"

git switch main
echo "Branches are labels on commits" >> notes.md   # a DIFFERENT file — no conflict
git commit -am "Add branch note"

git log --oneline --graph --all          # see the fork in history

git merge feature-todo                   # editor opens with "Merge branch..." — save & quit
                                         # (vim: :wq · nano: Ctrl+O, Enter, Ctrl+X · or: git merge --no-edit feature-todo)
git log --oneline --graph --all          # see the merge commit join both lines
cat todo.md notes.md                     # main has both changes
git branch -d feature-todo
```

> 💡 After the editor closes, Git prints **`Merge made by the 'ort' strategy.`** That is
> normal. `ort` is the name of Git's default algorithm for combining two lines of history
> (recent Git versions; older ones print `recursive`). You don't need to choose or
> configure anything. The message just confirms a real merge happened, unlike a
> fast-forward, which prints `Fast-forward` instead.

### On your own

1. **Throwaway experiment:** create a branch `experiment`, commit a file on it, switch
   back to `main`, and try `git branch -d experiment`. What happens? Delete it anyway.
2. **See the merge commit's parents:** run `git show --stat HEAD` on the merge commit from
   Part C. What's special about the `Merge:` line?
3. **Uncommitted changes travel:** edit `notes.md` *without committing*, then
   `git switch -c test-branch`. Run `git status`. Did the edit come with you? Switch back
   to `main`, run `git restore notes.md`, and delete `test-branch`.
4. **Tidy up:** run `git branch --merged` and `git branch --no-merged`. Which of your branches are
   safe to delete? Delete the merged ones with `git branch -d`.

### Questions

1. Why did `greeting.md` disappear when you switched to `main` in Part B?
2. Why was Part B a fast-forward, but Part C created a merge commit?
3. Why does `git branch -d` refuse to delete an unmerged branch?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. `git switch` makes your working directory match the commit the branch points to.
   `main` didn't contain `greeting.md` yet, so Git removed it from disk — it was still
   safely stored in the `feature-greeting` branch.
2. In Part B, `main` had no new commits after the branch was created, so Git could just
   move `main` forward. In Part C both branches had new commits, so Git had to create a
   merge commit that combines the two lines of history.
3. Commits only reachable from that branch would no longer be on any branch, and you could
   lose that work. `-d` protects you; `-D` means "I know, delete it anyway". (Reflog can
   still rescue them for a while.)
   Bonus for On-your-own #2: a merge commit has **two parents**, one from each branch.

</details>

**Previous:** [Lesson 3](lesson-03-undoing-things.md) ·
**Next:** [Lesson 5 — Merge conflicts](lesson-05-merge-conflicts.md)
