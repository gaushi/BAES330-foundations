# Lesson 7 — Collaboration: Issues, Pull Requests & Forks

**Goal:** learn the workflow almost every team uses: branch → push → pull request →
review → merge → clean up.

**Commands:** `git push -u origin <branch>` · `git fetch --prune` ·
`git remote add upstream` · plus GitHub's web interface

**Prerequisite:** [Lesson 6](lesson-06-github-and-remotes.md) — your repo is on GitHub and
you have a pushed branch `feature-readme`.

---

## 1. What is a pull request (PR)?

A **pull request** is a *proposal* on GitHub: "please merge my branch into yours."
It's a page where people can:

- see exactly what changed (the diff)
- discuss and comment line by line
- run automated checks (tests)
- approve, request changes, or merge

Nothing is merged until someone clicks **Merge**. That's what makes PRs a safe gate in
front of `main`.

## 2. The feature-branch workflow

```
1. git switch main && git pull           ← start from the latest main
2. git switch -c feature-x               ← branch for ONE piece of work
3. ...edit, commit...
4. git push -u origin feature-x          ← publish the branch
5. Open a Pull Request on GitHub         ← discuss / review
6. Merge the PR (on GitHub)
7. git switch main && git pull           ← bring the merged result home
8. git branch -d feature-x               ← clean up
```

**Never commit directly to `main`** on a team project — always go through a PR.

## 3. Three ways GitHub can merge a PR

| Button | What happens to history |
|--------|--------------------------|
| **Create a merge commit** | Keeps all branch commits plus a merge commit (what you did in Lesson 4) |
| **Squash and merge** | Combines all the branch's commits into **one** commit on `main` — tidy history |
| **Rebase and merge** | Replays the branch's commits onto `main` in a straight line |

Beginners are well served by *merge commit* or *squash*.

## 4. Issues

An **issue** is a task, bug report, or question tracked on GitHub. In a PR description,
writing **`Closes #3`** links the PR to issue #3 and **closes the issue automatically**
when the PR is merged.

## 5. Forks (contributing to projects you don't own)

You can't push to someone else's repo. Instead you:

1. **Fork** it — GitHub makes your own copy under your account.
2. **Clone** your fork, create a branch, commit, push to your fork.
3. Open a **PR from your fork** to the original ("upstream") repo.
4. Keep your fork up to date by adding the original as a second remote named `upstream`.

```
   upstream (original project)  ◀──── Pull Request ────  your fork (on GitHub)
            │                                                  ▲  git push
            │ git fetch upstream                               │
            └──────────────▶  your computer  ──────────────────┘
                              (clone of your fork)
```

## 6. Protecting `main`

Good habits are easier when GitHub enforces them. **Branch protection** (GitHub calls the
modern version **rulesets**) is a set of rules on a branch such as `main`:

| Rule | Effect |
|------|--------|
| **Require a pull request before merging** | A direct `git push` to `main` is rejected — every change must go through a PR |
| **Require approvals** | One or more teammates must approve the PR first |
| **Require status checks** | Automated tests must pass before the merge button works |
| **Block force pushes** | `git push --force` on `main` is refused, so history can't be erased |
| **Restrict deletions** | `main` cannot be deleted |

> **Plan limits:** on a *free* plan these rules are only **enforced** for **public**
> repositories. On a private repo you can usually create the rule but GitHub won't enforce it.
> Working alone? Don't require approvals — you can't approve your own PR and would lock
> yourself out.

---

## Exercise 7

### Part A — Issue → branch → pull request → merge

1. **Create an issue.** In your repo on GitHub: **Issues → New issue**.
   Title: `Add a README`. Body: one sentence. Submit. Note its number (e.g. `#1`).
2. **Open a PR.** Push your branch (already done in Lesson 6), then on GitHub click
   **Compare & pull request** for `feature-readme`.
   - Base: `main` ← Compare: `feature-readme`
   - Title: `Add README`
   - Description: `Adds a project README. Closes #1`
   - Click **Create pull request**.
3. **Review it yourself.** Open the **Files changed** tab. Hover a line and click the blue
   `+` to leave a comment on a specific line. Then use **Review changes → Comment**.
4. **Merge it.** Click **Squash and merge → Confirm**. Then click **Delete branch**.
5. Check the issue — it should now be **closed** automatically.

Now sync your computer:

```bash
cd ~/git-practice
git switch main
git pull                                  # README.md arrives
git log --oneline -3
git branch -d feature-readme              # delete the local branch
git fetch --prune                         # forget remote branches deleted on GitHub
git branch -a                             # feature-readme is gone everywhere
```

> **Why `git branch -a` still lists a branch you deleted on GitHub:** `remotes/origin/<branch>` is your
> computer's own *copy* of what the remote looked like at the last fetch. Deleting the branch on GitHub does
> not touch it. `git fetch --prune` removes copies of branches that no longer exist on GitHub. A *local*
> branch of the same name is separate; delete it with `git branch -d`.

> **Why `-d` might fail after a squash merge:** Git sees the branch's original commits as
> "not merged" because the squash made a *new* commit. If you're sure it's merged on
> GitHub, use `git branch -D feature-readme`.

### Part B — A PR conflict

> ⚠️ **Check first:** `ls README.md` must work on `main` — that means the Part A PR was
> really merged and you ran `git pull`. If `README.md` doesn't exist yet, `echo >>`
> silently *creates* it as an **untracked** file, and `git commit -am` **ignores untracked
> files** ("nothing added to commit"). Your pushed branches would then be empty and the
> PRs would show "no differences". Always read `git status` before committing.

When two PRs touch the same lines, the second one conflicts. You fix it **locally** by
merging `main` into your branch.

```bash
# Two branches that edit the same line of README.md
git switch -c feature-a
echo "Written by branch A" >> README.md
git status                                 # must say "modified: README.md" — not "untracked"!
git commit -am "README: branch A line"
git push -u origin feature-a

git switch main
git switch -c feature-b
echo "Written by branch B" >> README.md
git status                                 # again: "modified", not "untracked"
git commit -am "README: branch B line"
git push -u origin feature-b
```

On GitHub:
1. Open a PR for `feature-a` → **Merge** it.
2. Open a PR for `feature-b`. GitHub says **"This branch has conflicts that must be
   resolved."** Don't merge yet.

> ⏱️ **Order matters!** You must **merge PR A on GitHub *before* the commands below.**
> `git pull` can only download what is *already* on GitHub. If you pull first, Git says
> `Already up to date`, `git merge main` does nothing, and no conflict appears. Not sure?
> Run `git fetch && git status` — it should say your `main` is **behind** `origin/main`.

Fix it on your computer (Lesson 5 skills!):

```bash
git switch main
git pull                                  # now includes branch A's merge
git switch feature-b
git merge main                            # CONFLICT in README.md
git status
```
Edit `README.md`: keep both lines, delete the markers.
```bash
grep -n "<<<<<<<" README.md               # nothing should print
git add README.md
git commit                                # accept message, :wq
git push                                  # updates the PR automatically
```
Refresh the PR page — the conflict warning is gone. Merge it, delete the branch, then:

```bash
git switch main
git pull
git branch -D feature-a feature-b
git fetch --prune
```

### Part C — Fork workflow (look, don't touch)

We'll use GitHub's official practice repo, `octocat/Spoon-Knife`. **Don't open a pull request to it** — it's a real public repo and doesn't want your practice PRs. Just explore the mechanics.

1. In your browser, open `https://github.com/octocat/Spoon-Knife` and click **Fork** → Create fork.
2. Clone **your fork** and add the original as `upstream`:

```bash
cd ~
git clone git@github.com:<your-username>/Spoon-Knife.git
cd Spoon-Knife
git remote -v                             # only 'origin' (your fork)
git remote add upstream https://github.com/octocat/Spoon-Knife.git
git remote -v                             # origin = your fork, upstream = the original
git fetch upstream
git branch -a                             # see remotes/upstream/...
git log --oneline --graph --all | head
```

3. This is how you'd pull in the original project's new commits later:
   ```bash
   git fetch upstream
   git merge upstream/main     # (the branch might be called master in some repos)
   git push origin main
   ```

Clean up when finished:
```bash
rm -rf ~/Spoon-Knife
```
(You may also delete the fork on GitHub: Settings → Danger Zone → Delete this repository.)

### Part D — Protect `main` and test it

1. On GitHub open your repo → **Settings → Rules → Rulesets → New ruleset → New branch
   ruleset**. (Older layout: **Settings → Branches → Add branch protection rule**.)
2. Fill in:
   - **Ruleset name:** `protect-main`
   - **Enforcement status:** **Active**
   - **Target branches → Add target → Include default branch**
   - Tick **Require a pull request before merging** (leave *required approvals* at **0**
     when working alone)
   - Leave **Block force pushes** ticked (GitHub ticks it by default; tick it if it is not)
3. Click **Create**.
4. Now try to break the rule from your terminal:

```bash
git switch main
git pull
echo "direct push test" >> notes.md
git status                                 # modified, not untracked
git commit -am "Try to push straight to main"
git push
```

**Expected result (rule is enforced):**
```
remote: error: GH013: Repository rule violations found for refs/heads/main.
remote: - Changes must be made through a pull request.
 ! [remote rejected] main -> main (push declined due to repository rule violations)
```

**If the push succeeds instead**, your plan doesn't enforce rules on this repo (typical for
private repos on free plans). The rule exists but isn't active — that's a GitHub plan limit,
not a mistake of yours. Stop and treat the commit as a real one (don't reset what's pushed).

5. If it was **rejected**, your commit exists only on your computer. Undo it, then do the
   change the proper way — through a branch and PR:

```bash
git reset --hard origin/main               # drop the rejected local commit (not pushed!)
git switch -c feature-direct-test
echo "direct push test" >> notes.md
git commit -am "Add direct push test note"
git push -u origin feature-direct-test     # allowed: it's not main
```
   Open a PR, merge it, then `git switch main && git pull`, delete the branch, and run
   `git fetch --prune`.

6. *(Optional)* Turn the rule off again: **Settings → Rules → Rulesets → protect-main →
   Enforcement: Disabled** (or delete it).

> ⚠️ `git reset --hard origin/main` throws away local work. Only use it when you're sure
> the commits you're discarding were rejected or are unwanted (Lesson 3).

### On your own

1. Open a PR and click **Create a merge commit** instead of squash. Compare
   `git log --oneline --graph` afterwards with the squash result.
2. On a PR page, use **Files changed → Review changes → Request changes** (on your own PR
   you can only comment, but look at what the options mean).
3. Write the PR description for a change of yours as if for a colleague: *what* changed,
   *why*, and *how to test*.

### Questions

1. Why do teams use pull requests instead of pushing straight to `main`?
2. What does `Closes #1` in a PR description do?
3. In Part B, why do you fix the conflict on your **branch** instead of on `main`?
4. What is `upstream`, and how does it differ from `origin` in a fork?
5. With `main` protected, what happens to a direct `git push origin main`, and how do you get
   your change in instead?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. PRs give a checkpoint for review, discussion, and automated tests before code reaches
   `main`, and they leave a readable record of why each change was made.
2. When the PR is merged, GitHub automatically **closes issue #1** and links the two.
3. Fixing it on your branch keeps `main` clean and untouched until the conflict is
   resolved; pushing the fix updates the PR so it can be merged without conflicts.
4. `origin` is **your fork** (where you can push). `upstream` is the **original project**
   (usually read-only for you) — you fetch from it to stay up to date.
5. GitHub rejects it (`GH013: Repository rule violations`). Put the change on a feature
   branch, push the branch, open a PR, and merge it there.

</details>

**Previous:** [Lesson 6](lesson-06-github-and-remotes.md) ·
**Next:** [Lesson 8 — Power tools](lesson-08-extras.md)
