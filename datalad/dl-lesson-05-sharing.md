# DataLad Lesson 5 — Sharing & Collaboration

<!-- flipped -->
> **Flipped class: do this lesson _before_ class** (about 50 min). *Self-study lesson: no class time; a short graded task follows.* Record the **Exercise** with
> asciinema as `<lastname>_dl_L05.cast`, check it with `python3 tools/check_cast.py <file> --expect "datalad push" --expect "datalad siblings" --expect "datalad create-sibling-ria"`,
> and submit it on Canvas. Details: [FLIPPED.md](../FLIPPED.md).

**Goal:** publish a dataset (and its subdatasets) to lab storage, let a collaborator clone
and contribute, and understand how GitHub fits in.

**Commands:** `datalad create-sibling-ria` · `datalad push` · `datalad siblings` ·
`datalad update` · `datalad clone ria+…`

**Prerequisite:** [Lesson 4](dl-lesson-04-nesting-and-yoda.md)

---

## 1. Two things must travel: Git *and* annex content

From the git-annex course you know that `git push` moves only Git, and annexed content
must go to storage separately. `datalad push` does **both** in one step, for every
sibling, and with `-r` through all subdatasets.

```
                   datalad push --to labstore -r
 your dataset  ───────────────────────────────────▶  sibling "labstore"         (Git)
 (+ subdatasets)                                   └▶ sibling "labstore-storage" (annex content)
```

## 2. RIA stores — lab storage made of plain folders

A **RIA store** (Remote Indexed Archive) is a directory — on a lab server, the HPC
project space, a NAS, an external drive — that holds many datasets, each as a bare Git
repo + annex object store, filed under its **dataset ID**:

```
ria-store/
├── ria-layout-version
├── alias/ecoli-analysis → ../e27/d3902-…     ← human-friendly name
├── e27/d3902-7153-…/                          ← ecoli-analysis  (by dataset ID)
├── b3f/daa42-e399-…/                          ← its subdataset ecoli-ref
└── cd1/e3946-ce3f-…/                          ← its subdataset rnaseq
```

- Needs **no server software** — just a filesystem, locally (`ria+file://`) or over SSH
  (`ria+ssh://user@host/path`). Ideal for HPC.
- Subdatasets are found by ID → a clone from the store can install them automatically.

| Command | What it does |
|---------|--------------|
| `datalad create-sibling-ria -s NAME [-r] [--alias A] [--new-store-ok] ria+file:///path` | Create the dataset's place in the store + two siblings: `NAME` (Git) and `NAME-storage` (annex) |
| `datalad push --to NAME [-r]` | Push Git + annex content |
| `datalad clone 'ria+file:///path#~alias'` | Clone by alias (or `#<dataset-id>`) |
| `datalad update --how merge` | `git pull` for datasets (fetch + merge, Git + annex info) |
| `datalad siblings` | List siblings; `(+)` = holds annex content |

## 3. And GitHub?

GitHub/GitLab can host the **Git side** (code, history, run records, file names) — great
for visibility and review — but **not annexed content**. The pattern:

```bash
datalad create-sibling-github -s github --publish-depends labstore-storage my-analysis
datalad push --to github        # pushes Git to GitHub, content to the RIA store first
```
`--publish-depends` = "before pushing to GitHub, push content to `labstore-storage`".
Collaborators clone from GitHub; `datalad get` fetches content from the RIA store (if they
can access it). Requires a GitHub token — see `datalad create-sibling-github --help`.

> **Sensitive data (human genomes, patient samples):** the RIA store's location and the
> annex keys appear in Git. Keep such datasets' Git side off public hosting, and follow
> your institution's data-protection rules.

---

## Exercise 5

### Part A — Create a lab RIA store and push

```bash
cd ~/datalad-course/ecoli-analysis
datalad status -r                   # clean?

datalad create-sibling-ria -s labstore -r --new-store-ok \
    --alias ecoli-analysis "ria+file://$HOME/datalad-course/ria-store"
datalad siblings                    # labstore (Git) + labstore-storage (annex, "ora")

datalad push --to labstore -r       # Git + content, all three datasets
ls ~/datalad-course/ria-store
ls ~/datalad-course/ria-store/alias
git annex whereis results/ecoli_gc.txt     # here + labstore-storage
```

### Part B — Now drop is allowed

```bash
datalad drop results/ecoli_gc.txt   # OK — a verified copy is in the store
datalad get results/ecoli_gc.txt    # and back
```

### Part C — A collaborator clones from the store

```bash
cd ~/datalad-course
datalad clone "ria+file://$HOME/datalad-course/ria-store#~ecoli-analysis" collab
cd collab
datalad siblings                       # origin = the store
datalad get results/ecoli_gc.txt       # from labstore-storage
cat results/ecoli_gc.txt
datalad get inputs/ref/genome.fa.gz    # installs the subdataset FROM THE STORE, gets content
git -C inputs/ref remote -v            # where did the subdataset come from?
```

### Part D — Collaborate: change, push, update

The collaborator adds a result:

```bash
cd ~/datalad-course/collab
datalad run -m "Genome length" \
    -i inputs/ref/genome.fa.gz -o results/ecoli_length.txt \
    "zcat {inputs} | grep -v '>' | tr -d '\n' | wc -c > {outputs}"
cat results/ecoli_length.txt           # ≈ 4641652
datalad push --to origin
```
The owner picks it up:

```bash
cd ~/datalad-course/ecoli-analysis
datalad update --how merge --sibling labstore
git log --oneline -2                   # the collaborator's run commit
datalad get results/ecoli_length.txt   # content from the store
cat results/ecoli_length.txt
```

### Part E — (Read, or run if you have a GitHub token)

```bash
datalad create-sibling-github -s github --publish-depends labstore-storage ecoli-analysis
datalad push --to github
```
Look at the repository on GitHub: you'll see `code/`, the README, the run commits — and
broken-looking symlinks for annexed files. That's expected.

### On your own

1. Push from `collab` again *without* `--to`. Which sibling does DataLad choose, and why?
2. In `collab`, `datalad drop results/ecoli_gc.txt` — then `git annex whereis` it.
3. If your HPC has a project directory, create a real store:
   `datalad create-sibling-ria -s hpc --new-store-ok "ria+ssh://you@cluster/project/ria-store"`.
4. Both the owner and the collaborator edit `README.md` and push. What happens on the
   second push? Fix it with `datalad update --how merge` and resolve like any Git conflict.

### Questions

1. What does `datalad push` do that `git push` doesn't?
2. Why does a RIA store file datasets under their **ID** rather than their name?
3. What are the two siblings `create-sibling-ria` creates, and why two?
4. Can GitHub hold your FASTQ content? How do collaborators get it?
5. What does `--publish-depends` do?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. It also transfers **annexed content** to siblings that can store it, works recursively
   through subdatasets with `-r`, and handles publication dependencies (storage first).
2. IDs never change and are unique, even if two datasets have the same name or one is
   renamed. That's how a clone finds subdatasets in the store automatically. `alias/`
   adds human-readable names on top.
3. `NAME` is the Git remote (a bare repo); `NAME-storage` is a git-annex *special remote*
   of type `ora` that stores content in the same place. Git and annex are separate layers.
4. No — GitHub only gets Git: file names, symlinks, history, run records. Content lives
   in the RIA store (or a URL, S3, …), which collaborators need access to.
5. Before pushing to the sibling (GitHub), DataLad pushes annexed content to the named
   storage sibling — so the published Git history never refers to content that exists
   nowhere reachable.
6. *(On your own #1)* The tracking remote of the current branch (`origin`, since you cloned
   from the store) — just like `git push`.

</details>

**Previous:** [Lesson 4](dl-lesson-04-nesting-and-yoda.md) · **Next:** [Lesson 6 — Power tools](dl-lesson-06-power-tools.md)
