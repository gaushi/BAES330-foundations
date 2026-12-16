# Lesson 5 — Merge Conflicts

<!-- flipped -->
> **Flipped class: do this lesson _before_ class** (about 50 min). Record the **Exercise** with
> asciinema as `<lastname>_git_L05.cast`, check it with `python3 tools/check_cast.py <file> --expect "CONFLICT" --expect "git merge" --expect "git add"`,
> and submit it on Canvas. Details: [FLIPPED.md](FLIPPED.md).

**Goal:** understand why conflicts happen, read conflict markers, and resolve them calmly.

**Commands:** `git merge` · `git merge --abort` · `git status` · `git diff` ·
`git checkout --ours/--theirs`

**Prerequisite:** [Lesson 4](lesson-04-branches.md) — you're on `main` with a clean
working tree and a `greeting.md` file.

---

## 1. What is a merge conflict?

Git merges automatically whenever the two branches changed **different parts** of a file.
A **conflict** happens when **both branches changed the same lines** (or one branch edited
lines the other deleted). Git can't know which version you want, so it stops and asks you.

> A conflict is **not an error** and nothing is broken. It's Git saying: "a human needs to
> decide." Every team hits conflicts regularly.

```
        ┌── feature:  "Hi, Git!"      ┐
A ── B ─┤                              ├──▶  CONFLICT: same line, different text
        └── main:     "Hello, World!" ┘
```

## 2. Reading conflict markers

When a merge conflicts, Git edits the file to show both versions:

```
<<<<<<< HEAD
Hello, World!            ← your current branch's version ("ours")
=======
Hi, Git!                 ← the branch being merged in ("theirs")
>>>>>>> feature-hi
```

| Marker | Meaning |
|--------|---------|
| `<<<<<<< HEAD` | Start of **your** version (the branch you're on) |
| `=======` | Divider |
| `>>>>>>> branch-name` | End of the **incoming** version |

## 3. The resolution recipe

1. `git merge <branch>` → Git reports `CONFLICT` and pauses.
2. `git status` → files listed under **"Unmerged paths"** need your attention.
3. **Open each file** and edit it into exactly what you want: keep one side, the other,
   or a blend — and **delete all three marker lines**.
4. `git add <file>` → tells Git "this one is resolved".
5. `git commit` (or `git merge --continue`) → finishes the merge.

**Want out?** `git merge --abort` returns everything to how it was before the merge.

> ⚠️ **Don't use `git add .` in the middle of a merge.** It stages *every* file — including
> ones you haven't resolved yet — and Git happily commits the conflict markers. Add each
> file by name, only after you've fixed it. (This is a very common mistake.)

> ⚠️ Search for leftover `<<<<<<<` before committing. Committing markers into your code is
> a classic mistake.

## 4. Handy shortcuts

| Command | Effect |
|---------|--------|
| `git checkout --ours <file>` | Resolve by taking **your** whole version |
| `git checkout --theirs <file>` | Resolve by taking the **incoming** whole version |
| `git diff` | During a conflict, shows what's still unresolved |
| `git log --merge --oneline` | The commits from both sides that touch conflicted files |

(Remember to `git add` the file after using `--ours`/`--theirs`.)

## 5. Preventing conflicts

- Keep branches **short-lived** and merge often.
- **Pull** the latest `main` into your branch regularly (Lesson 6).
- Avoid two people reformatting or editing the same lines at once — talk to each other.

---

## Exercise 5

```bash
cd ~/git-practice
git switch main
git status                          # must be clean before you start
cat greeting.md
```

### Part A — Create and resolve a conflict

```bash
# Branch edits line 1
git switch -c feature-hi
echo "Hi, Git!" > greeting.md       # overwrites the file
git commit -am "Change greeting to Hi"

# main edits the SAME line differently
git switch main
echo "Hello, World!" > greeting.md
git commit -am "Change greeting to Hello World"

# Collide them
git merge feature-hi                # CONFLICT!
git status                          # "both modified: greeting.md"
cat greeting.md                     # see the markers
```

Now resolve it:

1. Open `greeting.md` in your editor (`vim greeting.md`).
2. Replace the whole conflict block — markers included — with one line:
   `Hello, World! Hi, Git!`
3. Save and quit, then:

```bash
cat greeting.md                     # no markers left?
git add greeting.md
git status                          # "All conflicts fixed"
git commit                          # accept the merge message — :wq
git log --oneline --graph --all
git branch -d feature-hi
```

### Part B — Abort a merge

```bash
git switch -c feature-bye
echo "Goodbye, Git!" > greeting.md
git commit -am "Change greeting to Goodbye"
git switch main
echo "Welcome, Git!" > greeting.md
git commit -am "Change greeting to Welcome"

git merge feature-bye               # CONFLICT again
git merge --abort                   # changed your mind
git status                          # clean — as if nothing happened
cat greeting.md                     # "Welcome, Git!"
```

### Part C — Two files, resolved with shortcuts

```bash
# Make the branch edit two files
git switch feature-bye
echo "Branch version" > notes2.md
echo "Branch todo" > todo2.md
git add . && git commit -m "Add notes2 and todo2 on branch"

# Make main create the same two files differently
git switch main
echo "Main version" > notes2.md
echo "Main todo" > todo2.md
git add . && git commit -m "Add notes2 and todo2 on main"

git merge feature-bye               # conflicts in 3 files this time
git status

git checkout --ours greeting.md     # keep main's version
git checkout --theirs notes2.md     # take the branch's version
echo "Main and branch todo" > todo2.md   # hand-written blend
git add greeting.md notes2.md todo2.md   # name each resolved file
git commit -m "Merge feature-bye, resolving conflicts"
git log --oneline --graph --all
cat greeting.md notes2.md todo2.md
git branch -d feature-bye
```

### On your own

1. During a conflict, run `git diff`. What does it show that's different from a normal
   `git diff`?
2. Create a conflict where one branch **deletes** a file and the other **edits** it.
   (`git rm`, commit; edit, commit; merge.) How does `git status` describe it?
3. Resolve a conflict, then run `grep -rn "<<<<<<<" .` to check for leftover markers.

### Questions

1. Why didn't Git resolve Part A automatically?
2. In a merge, what does `HEAD` (the top half of a conflict block) refer to?
3. After editing a conflicted file, why must you `git add` it?
4. When is `git merge --abort` the right move?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. Both branches changed the **same line** differently. Git can merge changes to different
   lines, but it can't decide which text *you* meant.
2. `HEAD` is the branch you're currently on — the one you're merging **into**. The lower
   half is the incoming branch.
3. `git add` is how you tell Git "I've resolved this file." Until then it stays in the
   "Unmerged paths" list and the merge can't be completed.
4. When you realise you merged the wrong branch, the conflict is bigger than expected, or
   you'd like to talk to a teammate first. Abort is free — nothing is lost.

</details>

**Previous:** [Lesson 4](lesson-04-branches.md) ·
**Next:** [Lesson 6 — GitHub & remotes](lesson-06-github-and-remotes.md)
