# Annex Lesson 3 — Storage & Data Integrity

**Goal:** add real storage (a "special remote") for your data, copy content to it, and
prove that annex detects and recovers from corrupted files.

**Commands:** `git annex initremote` · `git annex copy` · `git annex sync --content` ·
`git annex fsck`

**Prerequisite:** [Lesson 2](annex-lesson-02-copies-get-drop.md) — two repositories
(`~/annex-practice` and `~/annex-laptop`) and `numcopies 2`.

---

## 1. Where does the data *really* live? Special remotes

Normal Git remotes (GitHub, a bare repo) store **Git history**. A **special remote** stores
**annexed file content** — it doesn't have to be a Git repository at all:

| Special remote type | Typical bioinformatics use |
|---------------------|----------------------------|
| `directory` | A big shared folder / NAS / external drive / cluster project space |
| `rsync` | A lab server reachable over SSH |
| `S3` | AWS S3 (or any S3-compatible object store) |
| `glacier` | Cold, cheap long-term archive of raw data |
| `webdav`, `borg`, `bup`, `rclone` (via external), … | Institutional cloud, backups |
| `web` | Public URLs (built in — Lesson 4) |

Special remotes can be **encrypted**, so the storage provider can't read your data.

You create one with `git annex initremote`, then `git annex copy --to <name>`.

## 2. Commands

| Command | What it does |
|---------|--------------|
| `git annex initremote <name> type=<t> …` | Defines a new special remote (run once; shared via the repo) |
| `git annex enableremote <name>` | Enables an already-defined remote on another clone (a folder remote also needs `directory=/path`) |
| `git annex copy <path> --to <remote>` | Upload content, keep local copy |
| `git annex copy <path> --from <remote>` | Download from a specific remote |
| `git annex move <path> --to <remote>` | Upload and drop the local copy |
| `git annex sync --content` | Sync Git state **and** transfer content according to preferences |
| `git annex fsck [path]` | Verify local content against its checksum and check `numcopies` |
| `git annex fsck --from <remote>` | Verify a remote's content |

## 3. Integrity: why checksums matter

Every annexed file's name *contains* its SHA-256. Anything can then check it:

- `git annex fsck` re-reads the files and compares checksums → **detects bit rot, bad
  disks, truncated or corrupted transfers**.
- A corrupt file is moved aside to `.git/annex/bad/`, and annex tells you how many good
  copies remain. If a good copy exists elsewhere, you just `get` it again.
- Transfers are verified automatically — an interrupted `rsync` doesn't leave a silently
  truncated BAM.

Run `fsck` periodically on important repos — and **especially** after moving data between
filesystems or restoring from backup.

---

## Exercise 3

### Part A — Create a storage back-end (a directory)

We'll use a plain folder to *simulate* lab storage. In real life it would be an NFS path, an
S3 bucket, etc.

```bash
cd ~/annex-practice
git annex numcopies 2                    # Lesson 2 "On your own" set it to 1
mkdir ~/annex-backup
git annex initremote lab-backup type=directory directory=$HOME/annex-backup encryption=none
git annex info lab-backup
git annex whereis raw/sample1_R1.fastq   # does it know about lab-backup yet? (no)
```

### Part B — Copy data to it

```bash
git annex copy raw --to lab-backup
git annex whereis raw/sample2_R1.fastq           # now 3 places
git annex list
ls ~/annex-backup | head                         # content stored under hashed names
du -sh ~/annex-backup
```

### Part C — Free space safely, then bring data back

```bash
git annex drop raw/sample2_R1.fastq    # allowed now? (copies: laptop + backup)
ls -l raw/sample2_R1.fastq
git annex get raw/sample2_R1.fastq     # fetched from wherever it can
git annex whereis raw/sample2_R1.fastq
```

### Part D — Sync content in one command

```bash
git annex sync --content               # exchanges Git state AND moves content as needed
git annex list
```

### Part E — Corruption drill 🔥 (on *practice data only*)

We'll damage a file's stored content on purpose and see what annex does.

```bash
cd ~/annex-practice
git annex fsck                          # everything fine: all "ok"

f=$(readlink -f raw/sample3_R1.fastq)   # the real file inside .git/annex/objects
chmod u+w "$f" "$(dirname "$f")"        # annex protects these — unlock for the experiment
echo "CORRUPTION" >> "$f"               # damage it

git annex fsck raw/sample3_R1.fastq     # detected! read the output
ls .git/annex/bad                       # the damaged object was quarantined
git annex whereis raw/sample3_R1.fastq  # this repo no longer lists it as holding the data

git annex get raw/sample3_R1.fastq      # re-fetch a good copy from another repository
git annex fsck raw/sample3_R1.fastq     # healthy again
```

**What happens to the damaged copy?** `git annex get` doesn't touch it. It stays in
`.git/annex/bad/`, set aside in case you can salvage something from it, and it is not
deleted for you. Once `fsck` says the fresh copy is ok, you can remove it:

```bash
ls .git/annex/bad                       # check what you are about to delete
rm .git/annex/bad/SHA256E-*
```

### Part F — Verify a remote too

```bash
git annex fsck --from lab-backup        # checks the stored copies in ~/annex-backup
```

### In real life (read-only: don't run these now)

```bash
# S3, encrypted so AWS can't read your reads:
git annex initremote s3-data type=S3 encryption=hybrid keyid=YOUR_GPG_KEY \
                              bucket=my-lab-data datacenter=eu-west-1

# A lab server over SSH — add it as a regular git remote and annex-enable it:
git remote add cluster user@cluster.example.org:/projects/dnaseq
git annex sync --no-content                     # learns what the cluster holds
git annex get --from cluster raw/sample1_R1.fastq
git annex copy results --to cluster
```

### On your own

1. Pick one file and make it live on **all three** places (workstation, laptop, backup).
   Confirm with `git annex whereis`.
2. Run `git annex fsck --fast` and compare with plain `git annex fsck`. What does `--fast`
   skip? (Hint: man page, or just observe the speed on a big file.)
3. After Part E, run `git annex fsck` with `numcopies 2` on a file that exists in only two
   places and one gets corrupted. What warning appears and why?

### Questions

1. What's the difference between a normal Git remote and a special remote?
2. How does annex know a file is corrupt?
3. Why is it safe to `drop` a file after `copy --to` a backup?
4. Why should `fsck` be part of your routine, especially after restoring data?
5. Why does GitHub alone *not* back up annexed data?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. A Git remote stores **Git history** (commits, symlinks). A special remote stores
   **file content** and need not be a Git repo (S3, a folder, Glacier, …).
2. The checksum is part of the file's key; `fsck` recomputes it and compares. A mismatch
   means the bytes changed.
3. Before dropping, annex *verifies* that the required number of other copies exist (it
   even re-checks them when asked). That's the point of `numcopies`.
4. Checksums only help if you check them. Bit rot, partial copies and bad disks are silent;
   `fsck` is how you find them *before* you need the file.
5. GitHub stores the Git repository — the tiny symlinks and the `git-annex` metadata
   branch — but not the annexed content. The content must be on another remote (server,
   S3, directory…). Without one, your data has just a single copy.

</details>

**Previous:** [Lesson 2](annex-lesson-02-copies-get-drop.md) ·
**Next:** [Lesson 4 — Working with real data](annex-lesson-04-working-with-data.md)
