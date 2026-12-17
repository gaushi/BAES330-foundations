# Git Cheat Sheet

One page covering every command from the course.

## Setup
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global pull.rebase false
```

## Daily loop (Lessons 1–2)
```bash
git status                  # what's the state? (run constantly)
git add <file>              # stage a file (git add . = everything)
git diff                    # unstaged changes
git diff --staged           # what the next commit will contain
git commit -m "Message"     # save the snapshot
git log --oneline --graph --all
git show <hash>
```
`.gitignore` → list files Git should never track (credentials, logs, build output).

## Undo (Lesson 3)
| I want to… | Command |
|------------|---------|
| Discard unstaged edits to a file | `git restore <file>` ⚠️ |
| Unstage a file, keep the edits | `git restore --staged <file>` |
| Fix the last commit (unpushed) | `git commit --amend` |
| Undo a commit safely (shared history) | `git revert <hash>` |
| Undo commits, keep changes staged | `git reset --soft HEAD~1` |
| Undo commits, keep changes unstaged | `git reset HEAD~1` |
| Undo commits **and** delete changes | `git reset --hard HEAD~1` ⚠️ |
| Find "lost" commits | `git reflog` |

## Branches & merging (Lessons 4–5)
```bash
git branch                  # list
git switch -c <name>        # create + switch
git switch <name>           # switch
git merge <name>            # merge into the current branch
git branch -d <name>        # delete (merged)   |   -D to force
git merge --abort           # give up on a conflicted merge
```
Conflict recipe: edit file → remove `<<<<<<<` `=======` `>>>>>>>` → `git add <file>` → `git commit`.

## Remotes & GitHub (Lessons 6–7)
```bash
git remote add origin <url>
git push -u origin <branch>     # first push of a branch
git push / git pull
git fetch                       # download only
git clone <url>
git fetch --prune               # forget deleted remote branches
git remote add upstream <url>   # for forks
```
Workflow: `pull main → branch → commit → push → PR → review → merge on GitHub → pull main → delete branch`.

## Extras (Lesson 8)
```bash
git stash push -m "msg"  /  git stash list  /  git stash pop
git rebase <branch>             # only on private, unpushed commits!
git tag -a v1.0.0 -m "msg"  /  git push origin v1.0.0
git cherry-pick <hash>
git config --global alias.lg "log --oneline --graph --all --decorate"
```

## Golden rules
1. **Read `git status` before every commit.**
2. **Never commit credentials.** If you do, rewrite history *before* pushing — after pushing, change the credential.
3. **Never rewrite pushed history** (`reset`, `--amend`, `rebase`, `--force`). Use `revert`.
4. **Commit small and often** — committed work can almost always be recovered.
5. **Pull before you push.** On GitHub: merge first, *then* pull.
6. **Don't `git add .` blindly** — especially during a merge.
