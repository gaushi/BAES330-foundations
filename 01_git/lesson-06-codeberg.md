# Lesson 6 (Codeberg version) — Codeberg & Remotes

> **This is the Codeberg version of [Lesson 6](lesson-06-github-and-remotes.md).** Do **either** this one **or**
> the GitHub one, not both. The Git commands are identical; only the website steps differ.

**Why Codeberg?** [Codeberg](https://codeberg.org) is run by **Codeberg e.V., a non-profit association based in
Berlin, Germany**, and is built on the open-source **Forgejo** software. It has no corporate owner. If you prefer
not to put your work on a corporate platform, this is a good choice. It is also a good chance to learn that
**Git does not depend on one website**.

**Goal:** connect your local repository to Codeberg, send your commits there, and receive other people's
commits.

**Commands:** `git remote` · `git push` · `git pull` · `git fetch` · `git clone` · `ssh-keygen`

**Prerequisite:** [Lesson 5](lesson-05-merge-conflicts.md) and a free [Codeberg](https://codeberg.org) account
(register on the site, and confirm your email address if it asks).

> ⚠️ **Read Codeberg's Terms of Use before you create anything:**
> <https://codeberg.org/codeberg/org/src/branch/main/TermsOfUse.md>. Codeberg is for free and open-source work.
> Public repositories must carry a free/open-source license, and private repositories are meant for small,
> personal things. Our practice repository is tiny; if you are unsure, ask your instructor.

---

## 1. Remotes

So far everything lived on your computer. A **remote** is a copy of your repository on another machine, here
Codeberg. A remote has a short name; by convention the main one is called **`origin`**.

```
  Your computer                                   Codeberg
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
| `git fetch` | **Downloads** new commits but does **not** change your files |
| `git pull` | `fetch` + merge: downloads **and** merges into your current branch |
| `git clone <url>` | Copies a whole remote repository to your computer |

### `fetch` vs `pull`

- `git fetch` is the safe look: "what's new out there?" Your branch and files stay untouched. Afterwards you can
  inspect `origin/main`, a local read-only marker of where the remote was the last time you checked.
- `git pull` = `git fetch` followed by `git merge origin/main`.

## 2. How do you prove who you are? SSH keys

You authenticate with an **SSH key pair**:

- **Private key**: stays on your computer. **Never share it, never paste it anywhere.**
- **Public key** (`.pub`): safe to share. You give it to Codeberg.

Codeberg checks that you hold the private key matching the public key on your account.

> 💡 You can have many keys. Use a **separate key for Codeberg** so you can revoke it independently. Codeberg's
> own advice is one key per computer.

---

## Exercise 6 (Codeberg)

### Part A — Create an SSH key and give it to Codeberg

```bash
# 1. Generate a key pair (when asked for a passphrase, choose one: it protects the key)
ssh-keygen -t ed25519 -C "codeberg-key" -f ~/.ssh/codeberg_ed25519

# 2. Tell SSH to use this key for codeberg.org
cat >> ~/.ssh/config <<'CFG'

Host codeberg.org
  HostName codeberg.org
  User git
  IdentityFile ~/.ssh/codeberg_ed25519
  IdentitiesOnly yes
CFG

# 3. Show the PUBLIC key (the one ending in .pub) and copy the whole line
cat ~/.ssh/codeberg_ed25519.pub
```

4. In your browser, log in to Codeberg and open your **user settings** (the menu under your avatar, top right).
   Choose **SSH / GPG Keys** and click **Add key**. Give it a name (for example "My laptop"), paste the line from
   step 3 into the **Content** box, and click **Add key**.
5. Test the connection:
   ```bash
   ssh -T git@codeberg.org
   ```
   The first time, SSH shows a **fingerprint** and asks whether to trust the server. **Compare it** with the
   fingerprints Codeberg publishes at <https://docs.codeberg.org/security/ssh-fingerprint/>. If they match, answer
   `yes`; if they do not, stop. Success looks like:
   `Hi there, <username>! You've successfully authenticated with the key named <key name>, but Forgejo does not provide shell access.`

> 💡 **Asked for your passphrase on every push and pull?** That is normal without an SSH agent. Start one for this
> terminal session with `eval "$(ssh-agent -s)"` and `ssh-add ~/.ssh/codeberg_ed25519` (enter the passphrase once).

> ⚠️ **Never `cat` the file without `.pub`**: that's your private key. And don't type a passphrase while
> recording a screencast you plan to share.

### Part B — Create the repository on Codeberg

In the browser, create a **new repository** (look for the **+** menu in the top bar, or the button on your
dashboard). In the form:

- **Repository name:** `git-practice`
- **Visibility:** see the Terms note above; for this tiny practice repository, **Private** is fine
- **Leave "Initialize repository" unticked.** That option adds a `.gitignore`, a `LICENSE` and a `README`, but
  your local repository already has its own history, and two separate histories will not sync.
- Click the green **Create Repository** button at the bottom.

Codeberg then shows the repository's SSH address, like `git@codeberg.org:<your-username>/git-practice.git`.

### Part C — Push your repository

First, a **security audit**: once something is pushed it's hard to take back.

```bash
cd ~/git-practice
git ls-files                                   # only files you intend to share?
git log --all -p | grep -n -i "password\|api_key\|secret\|credential"   # nothing sensitive?
```

A hit that is only a *word* (for example a commit message that says "ignore credentials") is harmless. Look for
actual values such as a real key or password.

Then connect and push:

```bash
git remote add origin git@codeberg.org:<your-username>/git-practice.git
git remote -v                                  # origin listed for fetch and push
git push -u origin main
git status                                     # "Your branch is up to date with 'origin/main'"
```

Refresh the Codeberg page: your files, history, and commit messages are all there. Click the commit count to
browse them.

### Part D — Pretend to be a collaborator

We'll simulate a second person by cloning the repo into another folder.

```bash
cd ~
git clone git@codeberg.org:<your-username>/git-practice.git git-practice-friend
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
git pull                                       # merge commit (vim: :wq · nano: Ctrl+O, Enter, Ctrl+X)
git log --oneline --graph --all
git push                                       # now it works
```

> Rule of thumb: **pull before you start work and before you push.** Never "force push"
> (`git push --force`) on a shared branch: it overwrites other people's work.

### Part F — Push a branch

```bash
git switch -c feature-readme
echo "# git-practice" > README.md
git add README.md && git commit -m "Add README"
git push -u origin feature-readme
```

On Codeberg, look at your repository page: the new branch is listed, and the site may offer to open a pull
request for it. That is Lesson 7. Don't open one yet.

### Cleanup

```bash
rm -rf ~/git-practice-friend                   # the simulated collaborator is no longer needed
```

### On your own

1. On Codeberg, open `notes.md` and find its **History**. Find the commit "Friend adds a note" and see who
   Codeberg says made it.
2. Run `git branch -a`. What do the `remotes/origin/...` entries mean?
3. Edit a file **on Codeberg** in the browser (use the edit button, then commit), then bring it to your computer
   with `git fetch`, `git status`, `git pull`.
4. Find where Codeberg shows the **SSH keys** you added, and remove a key you no longer use.

### Questions

1. What's the difference between `git fetch` and `git pull`?
2. What does `-u` do in `git push -u origin main`?
3. Why was the push rejected in Part E, and why is `--force` the wrong fix?
4. Which key file must you never share, and what's its safe counterpart?
5. What changed between this lesson and the GitHub version, and what stayed the same?

---

## GitHub and Codeberg side by side

| | GitHub | Codeberg |
|---|---|---|
| Run by | Microsoft (a company) | Codeberg e.V. (non-profit, Germany) |
| Software | proprietary | Forgejo (open source) |
| SSH address | `git@github.com:<user>/<repo>.git` | `git@codeberg.org:<user>/<repo>.git` |
| Where you add your public key | Settings → SSH and GPG keys | User settings → SSH / GPG Keys |
| Success message of `ssh -T` | "…successfully authenticated, but GitHub does not provide shell access" | "…successfully authenticated…, but Forgejo does not provide shell access" |
| Git commands (`push`, `pull`, `clone`, `fetch`) | same | same |

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. `fetch` only downloads new commits and updates `origin/main`; your branch and files do not change. `pull` is
   `fetch` plus a merge into your current branch.
2. `-u` (set upstream) links your local `main` to `origin/main`, so later a plain `git push` / `git pull` knows
   where to go, and `git status` can tell you whether you're ahead or behind.
3. Your friend's commit was on the remote but not in your history, so accepting your push would have discarded
   it. `--force` makes the remote accept your version anyway: *deleting your friend's work*. Pull (merge) first.
4. Never share the **private key** (`codeberg_ed25519`). Its safe counterpart is the public key
   (`codeberg_ed25519.pub`), which you gave to Codeberg.
5. Only the website steps (account, adding the SSH key, creating the repository) and the remote URL changed.
   Every Git command is the same, because a remote is just a URL.

</details>

**Previous:** [Lesson 5](lesson-05-merge-conflicts.md) ·
**Next:** [Lesson 7: Collaboration and pull requests](lesson-07-pull-requests-and-collaboration.md) (written for GitHub)
