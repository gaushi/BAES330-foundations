# Lesson 6 — GitHub & Remotes

**Goal:** connect your local repository to GitHub, send your commits there, and receive
other people's commits.

**Commands:** `git remote` · `git push` · `git pull` · `git fetch` · `git clone` ·
`ssh-keygen`

**Prerequisite:** [Lesson 5](lesson-05-merge-conflicts.md) and a free
[GitHub](https://github.com) account.

---

## 1. Remotes

So far everything lived on your computer. A **remote** is a copy of your repository on
another machine — usually GitHub. A remote has a short name; by convention the main one is
called **`origin`**.

```
  Your computer                                   GitHub
 ┌──────────────────┐   git push ─────────────▶ ┌──────────────────┐
 │  local repo      │                            │  remote (origin) │
 │  main            │   ◀──────────── git pull   │  main            │
 └──────────────────┘                            └──────────────────┘
```

| Command | What it does |
|---------|--------------|
| `git remote add origin <url>` | Registers a remote named `origin` |
| `git remote -v` | Lists your remotes and their URLs |
| `git push -u origin main` | Uploads `main` to `origin`; `-u` remembers the link for next time |
| `git push` | Uploads the current branch (after `-u` was set) |
| `git fetch` | **Downloads** new commits from the remote but does **not** change your files |
| `git pull` | `fetch` + merge: downloads **and** merges into your current branch |
| `git clone <url>` | Copies a whole remote repository to your computer |

### `fetch` vs `pull`

- `git fetch` is the safe look: "what's new out there?" Your branch and files stay untouched.
  Afterwards you can inspect `origin/main` — a local read-only marker of where the remote
  was the last time you checked.
- `git pull` = `git fetch` followed by `git merge origin/main`.

## 2. How do you prove who you are? SSH keys

GitHub no longer accepts account passwords for Git. You authenticate with an **SSH key
pair**:

- **Private key** — stays on your computer. **Never share it, never paste it anywhere.**
- **Public key** (`.pub`) — safe to share. You give it to GitHub.

GitHub checks that you hold the private key matching the public key on your account.

> 💡 You can have many keys. Use a **separate key for GitHub** so you can revoke it
> independently.

### Other Git hosts

GitHub is not the only place to keep a remote. **GitLab**, **Bitbucket**, **Codeberg** (which runs the
open-source Forgejo software), self-hosted **Gitea/Forgejo**, and **SourceHut** all work the same way. Even any
machine you can reach over SSH works if you create a bare repository on it (`git init --bare`).

- **Everything in this lesson works on any host:** `remote add`, `push`, `pull`, `fetch`, `clone`.
  Only two things change: the **URL** you give to `git remote add origin`, and the **page where you upload
  your public SSH key** (every host has one under its account settings).
- The names differ a little: GitLab calls a pull request a **merge request**.
- **Codeberg** is run by a non-profit, but its terms of use are stricter (for example on licenses and on
  AI-generated code), so we do not use it in this course. Read its terms before you put a project there.
- We use **GitHub** in this course because it is what most bioinformatics projects, preprint and data-archive
  links, and workflow collections use, and Lesson 7 uses its pull-request pages.

---

## Exercise 6

### Part A — Create an SSH key and give it to GitHub

```bash
# 1. Generate a key pair (when asked for a passphrase, choose one — it protects the key)
ssh-keygen -t ed25519 -C "github-key" -f ~/.ssh/github_ed25519

# 2. Tell SSH to use this key for github.com
cat >> ~/.ssh/config <<'EOF'

Host github.com
  HostName github.com
  User git
  IdentityFile ~/.ssh/github_ed25519
  IdentitiesOnly yes
EOF

# 3. Show the PUBLIC key (the one ending in .pub) and copy the whole line
cat ~/.ssh/github_ed25519.pub
```

4. In your browser: GitHub → your avatar → **Settings → SSH and GPG keys → New SSH key**.
   Give it a title (e.g. "My laptop"), paste the line from step 3, and save.
5. Test the connection:
   ```bash
   ssh -T git@github.com
   ```
   The first time, answer `yes` to the fingerprint question. Success looks like:
   `Hi <username>! You've successfully authenticated, but GitHub does not provide shell access.`

> 💡 **Asked for your passphrase on every push and pull?** That is normal without an SSH agent.
> Start one for this terminal session with `eval "$(ssh-agent -s)"` and `ssh-add ~/.ssh/github_ed25519`
> (enter the passphrase once). Or, for this class only, you may create the key with an empty passphrase.

> ⚠️ **Never `cat` the file without `.pub`** — that's your private key. And don't type a
> passphrase while recording a screencast you plan to share.

### Part B — Create the repository on GitHub

In the browser: **+ (top right) → New repository**.

- Name: `git-practice`
- Visibility: **Private** is a fine choice while learning
- **Do NOT** tick "Add a README", ".gitignore", or "license" — your local repo already
  has history, and an empty GitHub repo avoids a conflict on the first push.

GitHub then shows you the repository's SSH address, like
`git@github.com:<your-username>/git-practice.git`.

### Part C — Push your repository

First, a **security audit** — once something is pushed it's hard to take back:

```bash
cd ~/git-practice
git ls-files                                   # only files you intend to share?
git log --all -p | grep -n -i "password\|api_key\|secret\|credential"   # nothing sensitive?
```

A hit that is only a *word* (for example a commit message that says "ignore credentials") is harmless. Look for
actual values such as a real key or password.

Then connect and push:

```bash
git remote add origin git@github.com:<your-username>/git-practice.git
git remote -v                                  # origin listed for fetch and push
git push -u origin main
git status                                     # "Your branch is up to date with 'origin/main'"
```

Refresh the GitHub page: your files, history, and commit messages are all there. Click
**"N commits"** to browse them.

### Part D — Pretend to be a collaborator

We'll simulate a second person by cloning the repo into another folder.

```bash
cd ~
git clone git@github.com:<your-username>/git-practice.git git-practice-friend
cd git-practice-friend
git log --oneline | head -3                    # same history as the original

# Act as "Friend": set an identity just for this clone (no --global)
git config user.name "Friend"
git config user.email "friend@example.com"

echo "Friend was here" >> notes.md
git commit -am "Friend adds a note"
git push                                       # no -u needed: clone set it up
```

Now go back to the **original** repo:

```bash
cd ~/git-practice
git status                                     # does it know about the new commit yet?
git fetch
git status                                     # "Your branch is behind 'origin/main' by 1 commit"
git log --oneline main..origin/main            # what's new there?
git diff main origin/main                      # ...and the actual changes
git pull                                       # fast-forwards to include it
cat notes.md
```

### Part E — A rejected push (the most common beginner scare)

```bash
# Friend commits and pushes first
cd ~/git-practice-friend
echo "Friend line 2" >> todo.md
git commit -am "Friend edits todo"
git push

# You commit, without having pulled
cd ~/git-practice
echo "My line" >> notes.md
git commit -am "I edit notes"
git push                                       # REJECTED!  read the message
```

Git refuses because the remote has commits you don't have. Fix: bring them in, then push.

```bash
git config --global pull.rebase false          # use merge when pulling (explicit & beginner-friendly)
git pull                                       # merge commit (vim: :wq)
git log --oneline --graph --all
git push                                       # now it works
```

> Rule of thumb: **pull before you start work and before you push.** Never "force push"
> (`git push --force`) on a shared branch — it overwrites other people's work.

### Part F — Push a branch

```bash
git switch -c feature-readme
echo "# git-practice" > README.md
git add README.md && git commit -m "Add README"
git push -u origin feature-readme
```

In the browser, look for GitHub's yellow banner **"Compare & pull request"** — that's
Lesson 7. Don't click it yet.

### Cleanup

```bash
rm -rf ~/git-practice-friend                   # the simulated collaborator is no longer needed
```

### On your own

1. On GitHub, open `notes.md` and click **History**. Find the commit "Friend adds a note"
   and see who GitHub says made it.
2. Run `git branch -a`. What do the `remotes/origin/...` entries mean?
3. Edit a file **on GitHub** (pencil icon → commit), then bring it to your computer with
   `git fetch`, `git status`, `git pull`.

### Questions

1. What's the difference between `git fetch` and `git pull`?
2. What does `-u` do in `git push -u origin main`?
3. Why was the push rejected in Part E, and why is `--force` the wrong fix?
4. Which key file must you never share, and what's its safe counterpart?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. `fetch` only downloads new commits and updates `origin/main`; your branch and files do
   not change. `pull` is `fetch` plus a merge into your current branch.
2. `-u` (set upstream) links your local `main` to `origin/main`, so later a plain
   `git push` / `git pull` knows where to go, and `git status` can tell you whether you're
   ahead or behind.
3. Your friend's commit was on the remote but not in your history, so accepting your push
   would have discarded it. `--force` makes the remote accept your version anyway —
   *deleting your friend's work*. Pull (merge) first instead.
4. Never share the **private key** (`github_ed25519`). Its safe counterpart is the public
   key (`github_ed25519.pub`), which you gave to GitHub.

</details>

**Previous:** [Lesson 5](lesson-05-merge-conflicts.md) ·
**Next:** [Lesson 7 — Collaboration & pull requests](lesson-07-pull-requests-and-collaboration.md)
