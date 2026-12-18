# Homework 2 — Pull-request pair work (about 60 min, with a partner)

> **Homework.** Work through it **alone** (a classmate is welcome where noted). Try each part **before** opening its hint, and open hints one at a time.
> Write your answers in a file as you go; mistakes are fine and useful. **Your instructor posts the answers after the deadline.**
> If you get stuck for more than 15 minutes on one part, write down where, and move on.


Roles: **Owner** (creates the repo) and **Partner** (collaborator). Swap roles in Round 2.

## Round 1 (30 min): a deliberate conflict
1. **Owner:** `bash setup.sh ~/pair`, create an empty repo on GitHub, `git remote add origin …`, `git push -u origin main`,
   turn on **branch protection** for `main` (Lesson 7 Part D), invite the Partner as collaborator.
2. **Partner:** clone it.
3. Both of you now edit the **same line** in `methods.md`, on your **own branch** (`owner-trim`, `partner-trim`):
   replace `TOOL_A` and `Q_VALUE` with **different** real choices (e.g. `fastp`/`Q20` vs `Trimmomatic`/`Q30`).
4. Both push the branch and open a pull request into `main`.
5. Owner **reviews the Partner's PR** (leave at least two line comments: one question, one suggestion) and merges it.
6. Partner: your PR now conflicts. **Resolve it** (update your branch from `main`, fix the markers) and push.
   Owner reviews and merges.

## Round 2 (20 min): swap roles
Fill the remaining placeholders (`ALIGNER`, `CALLER`, `MIN_DEPTH`) the same way, but this time **the other person**
starts. Add an issue for one thing you want to improve and **close it with the PR** (`Closes #1` in the PR text).

## Show (10 min)
Open **Network graph** (Insights → Network) or `git log --graph --oneline --all` and explain in a few sentences who changed
which line and why a conflict happened.

**Done when:** `methods.md` has no placeholders and no markers, `main` has two or three merged PRs, and neither of you pushed directly to `main`.

## What to submit (on Canvas)

Upload **one file**, `homework.md` (both partners submit their own, written in their own words). Copy this template:

```markdown
# Homework 2: Pull-request pair (<netid>)

- **My role in Round 1 / Round 2:** Owner or Partner
- **My partner:**
- **Repository URL:** (if it is private, add the instructor as a collaborator first)
- **Pull-request links:** (all of them)

## The conflict
- **Which line conflicted, and why did Git stop?**
- **Who resolved it, and how (commands)?**

## Review
- **Two line comments I left (a question, a suggestion):**
- **One comment I received, and what I did about it:**

## Round 2
- **Issue I opened, and the PR that closed it (`Closes #1`):**

## Show
- **Output of `git log --graph --oneline --all` (paste):**
- **Who changed which line, and why a conflict happened (a few sentences):**
- **Did anyone push directly to `main`? What stopped you?**

## What I learned
```

There is no zip for this homework: the work lives on GitHub, and the links let your instructor check it.

---

## Hints

**No partner?** Do it alone: after step 2, make a second clone (`git clone <url> ~/pair-partner`) and play both roles, one clone per role.
You lose the real review conversation, so also write the comments you *would* leave.

### Round 1
<details><summary>Hint: setting up the remote</summary>

On GitHub create an **empty** repository (no README). In `~/pair`: `git remote add origin git@github.com:<you>/<repo>.git` then `git push -u origin main`.
</details>
<details><summary>Hint: making the conflict</summary>

Each of you: `git switch -c owner-trim` (or `partner-trim`), edit the **same line** of `methods.md` differently, `git commit -am "..."`, `git push -u origin <branch>`, then open the PR on GitHub.
If Git merges without complaint, you edited different lines.
</details>
<details><summary>Hint: resolving your PR</summary>

After the first PR is merged: `git switch <your-branch>`, `git fetch origin`, `git merge origin/main`. Git stops with a conflict: fix the markers in `methods.md`, `git add`, `git commit`, `git push`.
</details>
<details><summary>Hint: review comments</summary>

On the PR, **Files changed**, click the `+` next to a line for a line comment. Ask one real question ("why Q20?") and make one suggestion.
</details>

### Round 2
<details><summary>Hint</summary>

Write `Closes #1` in the PR description; the issue closes when the PR is merged.
</details>
