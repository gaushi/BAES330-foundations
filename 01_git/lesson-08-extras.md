# Lesson 8 — Power Tools: stash, rebase, tags, cherry-pick & aliases

**Goal:** add the handful of extra commands that make daily Git work smoother.

**Commands:** `git stash` · `git rebase` · `git tag` · `git cherry-pick` ·
`git config alias.*`

**Prerequisite:** [Lesson 7](lesson-07-pull-requests-and-collaboration.md) — you're on
`main`, up to date with GitHub, with a clean working tree. Check:
```bash
cd ~/git-practice
git switch main && git pull && git status
```

> All exercises below happen on **local, throwaway branches** (except pushing a tag), so
> they're safe. Clean-up commands are at the end of each part.

---

## 1. `git stash` — park unfinished work

You're halfway through something when you need to switch tasks. Your changes aren't ready
to commit, and Git may refuse to switch branches. **Stash** puts them on a shelf.

| Command | What it does |
|---------|--------------|
| `git stash push -m "msg"` | Shelves your modified, tracked files; working tree becomes clean |
| `git stash push -u -m "msg"` | Also shelves **untracked** (new) files |
| `git stash list` | Lists the shelf: `stash@{0}`, `stash@{1}`, … |
| `git stash pop` | Re-applies the newest stash **and removes it** from the shelf |
| `git stash apply` | Re-applies it but **keeps** it on the shelf |
| `git stash drop` | Deletes the newest stash |
| `git stash show -p` | Shows what's inside the newest stash |

## 2. `git rebase` — a straighter history

**Merge** joins two lines of history with a merge commit. **Rebase** *replays* your
commits on top of another branch, so history looks like it happened in a straight line.

```
Before:       A ── B ── C   (base-line)         After `git rebase base-line` on topic:
                   \
                    D ── E  (topic)               A ── B ── C ── D' ── E'   (topic)
```

`D'` and `E'` are **new commits** with new hashes — same changes, new parent.

| Use **merge** when… | Use **rebase** when… |
|---------------------|----------------------|
| The branch is shared or already pushed | The branch is **private and unpushed** |
| You want to preserve exactly what happened | You want clean, linear history before opening a PR |

> ### 🛑 The golden rule of rebase
> **Never rebase commits that other people already have** (pushed shared branches,
> especially `main`). Rebase rewrites history — everyone else's copy would then disagree
> with yours. Same rule as `reset` and `--amend` from Lesson 3.

If a rebase hits a conflict, fix the file as in Lesson 5, then `git add <file>` and
`git rebase --continue`. To give up: `git rebase --abort`.

## 3. Tags — naming a version

A **tag** is a permanent label on one commit, normally used for releases: `v1.0.0`.
Unlike a branch, a tag never moves.

| Command | What it does |
|---------|--------------|
| `git tag` | Lists tags |
| `git tag v0.1.0` | Lightweight tag on the current commit |
| `git tag -a v1.0.0 -m "First release"` | **Annotated** tag (has author, date, message) — preferred for releases |
| `git tag -a v0.9.0 -m "msg" <hash>` | Tag an older commit |
| `git show v1.0.0` | Shows the tag and its commit |
| `git push origin v1.0.0` | Pushes **one** tag (tags aren't pushed by a normal `git push`) |
| `git push origin --tags` | Pushes all tags |
| `git tag -d v1.0.0` | Deletes a tag locally |
| `git push origin --delete v1.0.0` | Deletes it on GitHub |

Version numbers usually follow **semantic versioning**: `MAJOR.MINOR.PATCH` — bump MAJOR
for breaking changes, MINOR for new features, PATCH for bug fixes. On GitHub, a pushed tag
can be turned into a **Release** (with notes and downloads) under **Releases → Draft a new
release**.

## 4. `git cherry-pick` — copy one commit

Takes a single commit from anywhere and **copies** it onto your current branch (the copy
gets a new hash). Handy for applying one bug fix to another branch without merging
everything else.

```bash
git cherry-pick <hash>
```

## 5. Aliases — shortcuts for commands you type often

```bash
git config --global alias.st "status -sb"
```
Now `git st` runs `git status -sb`. Aliases live in `~/.gitconfig`.

---

## Exercise 8

### Part A — Stash

```bash
git switch -c feature-stash
echo "half-finished idea" >> notes.md
git status                              # modified
git stash push -m "wip: half-finished idea"
git status                              # clean!
git stash list

# An "urgent fix" interrupts you:
git switch main
git switch -c hotfix-typo
echo "urgent fix" > hotfix.md
git add hotfix.md && git commit -m "Add urgent hotfix"

# Back to your work:
git switch feature-stash
git stash pop                           # your idea is back
git status
git diff
git commit -am "Add finished idea"
```

Now try stashing a **new file**:
```bash
echo "new file" > scratch.md
git stash push -m "no -u"               # what does it say? is scratch.md stashed?
git stash push -u -m "with -u"          # now?
git stash list
git stash pop
ls scratch.md
rm scratch.md
```

### Part B — Rebase (compare with merge)

```bash
git switch main
git switch -c base-line
echo "base" > base.md
git add base.md && git commit -m "Add base file"

git switch main
git switch -c topic
echo "topic 1" > topic1.md
git add topic1.md && git commit -m "Add topic 1"
echo "topic 2" > topic2.md
git add topic2.md && git commit -m "Add topic 2"

git log --oneline --graph --all         # topic and base-line fork from main
git rebase base-line                    # topic is replayed on top of base-line
git log --oneline --graph --all         # now a straight line — new hashes for the topic commits
ls                                      # base.md AND topic files are present
```

### Part C — Tags

```bash
git switch main
git tag -a v0.1.0 -m "First notes" $(git rev-list --max-parents=0 HEAD)   # tag the very first commit
git tag -a v1.0.0 -m "First release"    # tag the current commit
git tag
git show v1.0.0
git log --oneline --decorate | head -5  # tags appear next to commits

git switch --detach v0.1.0              # visit the old version ("detached HEAD")
ls                                      # what's in the project back then?
git switch main                         # return

git push origin v1.0.0                  # publish the tag
```
Then on GitHub: **Code → Tags** (or **Releases**) and find `v1.0.0`. Try
**Draft a new release** using that tag.

### Part D — Cherry-pick

```bash
git switch main
git switch -c source-branch
echo "one" > cp1.md && git add cp1.md && git commit -m "Add cp1"
echo "two" > cp2.md && git add cp2.md && git commit -m "Add cp2"
git log --oneline -3                    # copy the hash of "Add cp2"

git switch main
git switch -c target-branch
git cherry-pick <hash-of-Add-cp2>
ls                                      # cp2.md yes, cp1.md no
git log --oneline -2                    # same message, different hash
```

### Part E — Aliases

```bash
git config --global alias.st "status -sb"
git config --global alias.lg "log --oneline --graph --all --decorate"
git config --global alias.unstage "restore --staged"
git config --global alias.last "log -1 --stat"

git st
git lg
git last
```
See them all with `git config --global --get-regexp alias`.

### Clean up

```bash
git switch main
git branch -D feature-stash hotfix-typo base-line topic source-branch target-branch
git branch                              # only main
git status
```
(Keep tags and aliases — they're useful.)

### On your own

1. Make a conflict during a rebase (two branches editing the same line), resolve it, and
   finish with `git rebase --continue`. Then try again and use `git rebase --abort`.
2. Create two stashes, run `git stash list`, then apply the **older** one with
   `git stash apply stash@{1}`.
3. Add an alias `git undo` for `reset --soft HEAD~1` (Lesson 3!).

### Questions

1. How is `git stash pop` different from `git stash apply`?
2. After the rebase in Part B, why do the topic commits have new hashes?
3. When is it **wrong** to rebase?
4. Why is an annotated tag better than a lightweight one for a release?
5. How does `cherry-pick` differ from `merge`?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. `pop` applies the stash and **removes** it from the shelf; `apply` applies it but
   **keeps** it, so you can use it again (e.g. on another branch).
2. A commit's hash includes its parent. Rebase gives the commits a new parent
   (`base-line`'s tip), so they become new commits with the same changes.
3. When the commits have been **pushed or shared** — rewriting them forces everyone else
   to untangle their copies. Rebase only your own local, unpushed work.
4. An annotated tag stores who made it, when, and a message, and is what GitHub uses for
   releases; a lightweight tag is just a bare pointer.
5. `cherry-pick` copies **one chosen commit** onto your branch (new hash); `merge` brings
   in **all** the commits of another branch and records how the histories joined.

</details>

---

## Optional: a prompt that shows Git's state

Do this **after** you can read `git status` without help. A prompt that shows the branch and
the state of the repository saves you from typing `git status` all the time, but it does not
replace reading its output.

Git ships a small script for this, `git-prompt.sh`. It adds the current branch to your prompt
and a few symbols for the state:

| Symbol | Meaning |
|--------|---------|
| `*` | tracked files have unstaged changes |
| `+` | there are staged changes |
| `%` | untracked files exist |
| `#` | the repository has no commits yet |
| `>` / `<` / `<>` | your branch is ahead of / behind / diverged from its upstream |

**Set it up (bash):**

```bash
# 1. Download the script into your home folder
repo=https://raw.githubusercontent.com/git/git/master
curl -o ~/.git-prompt.sh "$repo/contrib/completion/git-prompt.sh"

# 2. Add these lines to the END of ~/.bashrc (open it with: nano ~/.bashrc)
source ~/.git-prompt.sh
GIT_PS1_SHOWDIRTYSTATE=1
GIT_PS1_SHOWUNTRACKEDFILES=1
GIT_PS1_SHOWUPSTREAM=auto
PS1='\[\e[32m\]\u\[\e[0m\]:\[\e[34m\]\w\[\e[0m\]'
PS1+='\[\e[33m\]$(__git_ps1 " (%s)")\[\e[0m\] \$ '

# 3. Load it in the current terminal
source ~/.bashrc
```

Now `cd` into `~/git-practice`: the prompt ends with something like `(main *)`. Change a file, stage
it, commit it, and watch the symbol change. Outside a repository nothing extra is shown.

Notes:

- The branch and symbols are plain text, so this works in any terminal with no special fonts.
  The colors are only a bonus: always read the symbols too.
- **Git Bash on Windows** already shows the branch in its prompt; you do not need this.
- **macOS with zsh:** download the same file, then put `source ~/.git-prompt.sh`,
  `setopt PROMPT_SUBST` and
  `PROMPT='%n:%~$(__git_ps1 " (%s)") %# '` in `~/.zshrc`.
- Want a full colored bar? Tools such as [Starship](https://starship.rs) do this, but they
  need an extra font and more set-up. They are optional and not needed for the course.

---

## Where to go next

You now know the core of Git. Good next topics:

- `git rebase -i` — interactively reorder, squash, or edit your own commits
- `git bisect` — binary-search history to find which commit introduced a bug
- `git blame <file>` — who last changed each line (and `git log -S "text"` to search history)
- **GitHub Actions** — run tests automatically on every PR
- **Signed commits** — prove a commit really came from you
- `git worktree` — check out several branches in separate folders at once

See the [cheat sheet](git-cheatsheet.md) for every command from this part on one page.

**Previous:** [Lesson 7](lesson-07-pull-requests-and-collaboration.md) · 🎉 **Part complete!**
