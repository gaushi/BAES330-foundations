# Lesson 3 — Undoing Things

**Goal:** fix mistakes at every stage — unsaved edits, staged files, bad commits, and even
a leaked credential.

**Commands:** `git restore` · `git restore --staged` · `git commit --amend` ·
`git revert` · `git reset` · `git reflog`

**Prerequisite:** [Lesson 2](lesson-02-history-and-gitignore.md) — your repo has a
`.gitignore` that ignores `.env` and `*.log`.

---

## 1. The undo toolbox

| Situation | Command | Safe? |
|-----------|---------|-------|
| Throw away **unstaged** edits to a file | `git restore <file>` | ⚠️ edits are lost |
| Unstage a file but **keep** the edits | `git restore --staged <file>` | ✅ |
| Fix the **last commit's** message or contents | `git commit --amend` | ✅ if not pushed |
| Undo a commit by adding a **new, opposite** commit | `git revert <hash>` | ✅ always — history is kept |
| Move the branch back, **erasing** commits from history | `git reset <hash>` | ⚠️ rewrites history |

## 2. The three flavors of `git reset`

`git reset <hash>` moves your branch back to `<hash>`. The changes from the commits you
"removed" end up in one of three places:

| Mode | The changes end up… | Typical use |
|------|---------------------|-------------|
| `--soft` | **Staged** — ready to re-commit | Redo the last commit(s) differently |
| `--mixed` *(default)* | In your files, **unstaged** | Re-pick what to stage |
| `--hard` | **Deleted** ⚠️ | Throw away work completely |

```
                      Repository       Staging area       Working directory
  --soft   (HEAD~1)   moved back       changes STAGED     changes in your files
  --mixed  (HEAD~1)   moved back       emptied            changes in your files
  --hard   (HEAD~1)   moved back       emptied            changes DELETED from disk
```

In every mode the branch label moves back. The "removed" commit is **not erased**: it stays
in `.git`, just not on any branch, and `git reflog` still lists it.

Handy shorthand: `HEAD~1` = "one commit before where I am", `HEAD~2` = two before, etc.

## 3. The golden rule

- **`reset` and `--amend` rewrite history.** Only use them on commits you have **not
  pushed** to a shared repository.
- For commits others may already have, use **`revert`** — it adds a new commit and leaves
  existing history untouched.

## 4. Safety net — `git reflog`

Git keeps a private log of everywhere `HEAD` has pointed recently, including commits you
"deleted" with `reset`. If you lose something, `git reflog` usually lets you get it back.

---

## Exercise 3

```bash
cd ~/git-practice
```

### Part A — Rescue a leaked credential (with `reset --soft`)

We'll simulate the classic accident: committing a credential, then fixing it **before
pushing**.

```bash
# The accident: a new credentials file that ISN'T covered by .gitignore
echo "api_key=abc123" > credentials.txt
echo "Remember to rotate keys" >> notes.md
git add .                          # stages everything — including the credential!
git commit -m "Update notes"
git show --stat HEAD               # oh no: credentials.txt is in the commit

# The fix
git reset --soft HEAD~1            # undo the commit, keep its changes staged
git status                         # notes.md and credentials.txt are staged
git restore --staged credentials.txt   # take the credential out of staging
echo "credentials.txt" >> .gitignore   # ignore it from now on (>> appends!)
git add .gitignore
git diff --staged                  # verify: no credentials in here
git commit -m "Add key rotation reminder and ignore credentials"

# Verify
git ls-files                       # credentials.txt must NOT be listed
git log --oneline --all -- credentials.txt   # no output = no commit contains it
```

> 📝 `credentials.txt` stays on your disk: it is untracked and now ignored, which is what we
> want. The abandoned commit that contained it is still in `git reflog` for a while. That is
> harmless on your own machine, but it is one more reason a credential that was **pushed**
> must be treated as compromised.

> 💡 If a credential was already **pushed**, treat it as compromised: **change the password
> or key first**, then clean up the repository. ("Rotating" a key means creating a new one and
> cancelling the old one, so a leaked copy no longer works.)

> 🧹 **Optional: remove the abandoned commit from your machine too.** The commit that
> contained `credentials.txt` is never sent by `git push`, so on its own it is only a local
> leftover. But anyone who copies your whole project folder, including `.git`, would copy
> it too. To delete it for good:
>
> ```bash
> git reflog expire --expire=now --all   # forget the old reflog entries
> git gc --prune=now                     # delete commits that no branch can reach
> ```
>
> ⚠️ This also removes your safety net: after it, `git reflog` can no longer rescue those
> commits. Use it only when you are sure you don't need them, and never as a substitute
> for changing a credential that was already pushed.

### Part B — Throw away an unstaged edit

```bash
echo "oops, garbage line" >> notes.md
git diff                           # see the garbage
git restore notes.md
git status                         # clean again
```

### Part C — Fix a typo in the last commit

```bash
echo "Learn undo" >> todo.md
git add todo.md
git commit -m "Add undo taks"      # typo on purpose
git log --oneline                  # note the hash
git commit --amend -m "Add undo task to todo"
git log --oneline                  # still one commit, fixed message — and a NEW hash
```

### Part D — Undo a "pushed" mistake safely (with `revert`)

```bash
echo "This line breaks everything" >> notes.md
git commit -am "Add broken line"   # -a = automatically stage all tracked, modified files
git revert HEAD                    # an editor opens with a message — save and quit
                                   # (vim: type :wq · nano: Ctrl+O, Enter, Ctrl+X · or use: git revert --no-edit HEAD)
git log --oneline                  # both commits remain; the revert cancels the first
cat notes.md                       # the broken line is gone
```

### Part E — Feel the danger of `--hard` (safely)

```bash
echo "temporary experiment" > temp.md
git add temp.md && git commit -m "Temporary experiment"
git reset --hard HEAD~1
ls                                 # temp.md is gone from disk too!
git reflog                         # ...or is it? Note the hash next to "Temporary experiment"
git reset --hard <that-hash>       # temp.md is back
```

`temp.md` is not gone: `--hard` moved the branch label and rewrote your files, but the
commit itself is still stored in `.git`. The reflog remembers its hash (for about 30
days by default). Only **committed** work can be recovered this way.

### On your own

1. **Unstage without losing work:** edit `todo.md`, stage it with `git add`, then change
   your mind. Unstage it **without losing the edit**, and confirm with `git status` and
   `cat todo.md`. Then commit it or discard it — your choice.
2. **Time travel:** using the hash shown in `git reflog`, bring back the "Temporary
   experiment" commit from Part E. *(Hint: `git reset --hard <hash>`.)* Then remove it
   again.

> ### ⚠️ Common mistakes
> - **`git restore <file>` is not "unstage".** Without `--staged` it copies the staged
>   version over your file — any *unstaged* edits are thrown away. To unstage, use
>   `git restore --staged <file>`.
> - **`git reset --soft HEAD~1` is not "unstage" either.** It undoes your last *commit*.
>   If you just wanted to unstage a file, you've now undone a commit by accident
>   (fix: `git reflog`, then `git reset --soft <hash-before>`).
> - **`git reset --hard` destroys uncommitted work permanently.** Reflog can only rescue
>   things that were committed. Commit often!

### Questions

1. In Part A we used `reset`, but in Part D we used `revert`. Why is each the right choice?
2. In Part C, why did the commit's hash change after `--amend`?
3. In Part A, what would `--hard` have done instead of `--soft`? What would you have lost?
4. What does `git reflog` show, and how does it make `--hard` less scary?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. In Part A the commit was **local and unpushed**, and it contained a credential that must
   disappear from history entirely — rewriting history with `reset` is exactly right. In
   Part D we pretend the commit was **already shared**; rewriting shared history breaks
   everyone else's copy, so `revert` adds a new commit that undoes it while keeping
   history intact.
2. A commit's hash is computed from its contents, message, author, time, and parent.
   Changing the message makes it a **brand-new commit** — `--amend` replaces the old one
   rather than editing it. (That's also why amending a pushed commit causes trouble.)
3. `--hard` would have deleted the changes entirely — the `notes.md` edit and
   `credentials.txt` would be wiped from disk instead of left staged for you to re-commit.
4. `git reflog` lists every position `HEAD` has recently pointed to, including commits no
   longer on any branch. As long as you committed something, you can usually recover it
   with `git reset --hard <hash-from-reflog>`. (Uncommitted changes destroyed by `--hard`
   or `git restore`, however, are truly gone.)

</details>

**Previous:** [Lesson 2](lesson-02-history-and-gitignore.md) ·
**Next:** [Lesson 4 — Branches](lesson-04-branches.md)
