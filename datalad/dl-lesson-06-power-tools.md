# DataLad Lesson 6 — Power Tools

<!-- flipped -->
> **Flipped class: do this lesson _before_ class** (about 50 min). *Self-study lesson: no class time; a short graded task follows.* Record the **Exercise** with
> asciinema as `<lastname>_dl_L06.cast`, check it with `python3 tools/check_cast.py <file> --expect "datalad addurls" --expect "datalad rerun" --expect "datalad run"`,
> and submit it on Canvas. Details: [FLIPPED.md](../FLIPPED.md).

**Goal:** register many public files at once, record the software environment with
containers, replay whole analyses, wrap Snakemake, and work sensibly on an HPC cluster.

**Commands:** `datalad addurls` · `datalad containers-add` · `datalad containers-run` ·
`datalad rerun --since` / `--script` · `datalad run --dry-run`

**Prerequisite:** [Lesson 5](dl-lesson-05-sharing.md)

---

## 1. `addurls` — a whole sample sheet in one command

Downloading 200 FASTQs from ENA one `download-url` at a time is tedious. `addurls` takes a
CSV/TSV/JSON table and a **filename template**:

```bash
datalad addurls samples.csv '{url}' 'raw/{sample}_{read}.fastq.gz'
```
Every column can be used in the template — and extra columns become **git-annex metadata**
(`git annex metadata`, `git annex find --metadata condition=treated`).

| Option | Effect |
|--------|--------|
| *(none)* | Download every file, checksum it, record the URL |
| `--fast` | Record URLs **without downloading** (files gettable later) — but the key is a `URL-…` key, **without a checksum** |
| `-J 8` | 8 parallel downloads |
| `--ifexists skip` | Re-run safely after adding rows |

> For reproducibility prefer full downloads (real checksums). If you used `--fast`, run
> `git annex migrate --backend MD5E <files>` after `get` to convert to checksum keys.

## 2. Containers — record *which software* made a result

A run record says `bwa mem …` — but which `bwa`? The `datalad-container` extension stores
a container image **inside the dataset** (annexed) and records it in every run:

```bash
pip install datalad-container
datalad containers-add samtools --url docker://quay.io/biocontainers/samtools:<tag>
datalad containers-run -n samtools -i in.bam -o in.bam.bai "samtools index {inputs}"
```
- With `docker://` URLs the image is converted to a Singularity/Apptainer `.sif` file
  (common on HPC); with `dhub://` it uses Docker.
- The image is an annexed file under `.datalad/environments/` → pinned by checksum and
  pushed/cloned/gotten like any data.
- The run record contains the container name; `rerun` uses the same image.

## 3. Replaying and exporting history

```bash
datalad rerun --since=<commit>          # replay every run after <commit>, in order
datalad rerun --since=                  # replay ALL run commits in the history
datalad rerun --branch=verify --since=  # replay all on a new branch, then compare:
git diff main..verify --stat
datalad rerun --script - --since=       # print all commands as a shell script (methods!)
datalad run --dry-run basic "…"         # show what run would do
```

## 4. DataLad + Snakemake / Nextflow

DataLad records *one* command; the workflow manager handles the DAG. Combine them:

```bash
datalad run -m "RNA-seq pipeline v1.2" \
    -i 'inputs/raw/*.fastq.gz' -i inputs/ref \
    -o results/ \
    "snakemake --cores 8"
```
- The whole pipeline run becomes one provenance record; `Snakefile` and `config/` are in Git.
- Snakemake reruns only what changed; `datalad rerun` replays the whole invocation.
- If the workflow overwrites existing outputs, declaring `-o results/` makes DataLad
  unlock them first.

## 5. HPC tips

| Situation | Tip |
|-----------|-----|
| Home quota small | Clone into `$SCRATCH`; `get` only what you need; `drop` intermediates (you have the recipe) |
| Shared lab storage | One RIA store in the project directory; `ria+ssh://` from laptops |
| Huge sample collections | One subdataset per sequencing run / batch, not 50 000 files in one dataset |
| Many parallel jobs | Each job: its own clone (or branch), `datalad run`, `push`; merge branches afterwards. Don't run parallel `datalad save` in the same dataset |
| Inputs already present | `datalad run --assume-ready inputs …` skips the availability check (faster) |
| Braces in commands | `{…}` is a placeholder. For `awk '{print $1}'` write `awk '{{print $1}}'` |

---

## Exercise 6

### Part A — `addurls` for public genomes

```bash
cd ~/datalad-course
datalad create -c text2git genomes
cd genomes
cat > genomes.csv <<'EOF'
name,taxon,url
ecoli_K12,bacteria,https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/005/845/GCF_000005845.2_ASM584v2/GCF_000005845.2_ASM584v2_genomic.fna.gz
phiX174,phage,https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/819/615/GCF_000819615.1_ViralProj14015/GCF_000819615.1_ViralProj14015_genomic.fna.gz
EOF
datalad save -m "Genome table" genomes.csv

datalad addurls genomes.csv '{url}' 'fasta/{name}.fa.gz'
ls -l fasta
git annex whereis fasta/phiX174.fa.gz        # here + web
git annex metadata fasta/phiX174.fa.gz       # name and taxon became metadata
git annex find --metadata taxon=phage
git log --oneline -2
```
Try the `--fast` variant into another folder and compare the keys in `ls -l`:
```bash
datalad addurls --fast genomes.csv '{url}' 'fast/{name}.fa.gz'
ls -l fast                                    # URL-… keys: no checksum!
```

### Part B — Replay and export the whole analysis

```bash
cd ~/datalad-course/ecoli-analysis
git log --oneline --grep "DATALAD RUNCMD"
datalad rerun --script - --since=            # every command, as a script
datalad rerun --report --since= | head       # what a full replay would run

datalad rerun --branch=verify --since=       # replay everything on branch "verify"
git log --oneline -5
git diff master..verify --stat               # empty → everything reproduced exactly
git switch master && git branch -D verify
```
> DataLad's default branch is called `master` unless your Git config sets
> `init.defaultBranch` — check with `git branch`.

### Part C — Containers *(needs Apptainer/Singularity or Docker)*

```bash
cd ~/datalad-course/ecoli-analysis
datalad containers-add seqkit \
    --url docker://quay.io/biocontainers/seqkit:2.8.2--h9ee0642_0
datalad containers-list
cat .datalad/config                          # how the image is called
datalad containers-run -n seqkit -m "Genome statistics (seqkit)" \
    -i inputs/ref/genome.fa.gz -o results/genome_stats.tsv \
    "seqkit stats -T {inputs} > {outputs}"
cat results/genome_stats.tsv
git log -1                                   # the record names the container
```
> Pick a current tag from <https://quay.io/repository/biocontainers/seqkit?tab=tags> if
> this one is gone. The image (~50 MB) is annexed — `datalad push` it to your store.

### Part D — A Snakemake pipeline under `datalad run` *(optional, needs Snakemake)*

```bash
cd ~/datalad-course/ecoli-analysis
cat > code/Snakefile <<'EOF'
rule all:
    input: "results/stats/ecoli_length.txt"

rule genome_length:
    input: "inputs/ref/genome.fa.gz"
    output: "results/stats/ecoli_length.txt"
    shell: "zcat {input} | grep -v '>' | tr -d '\\n' | wc -c > {output}"
EOF
datalad save -m "Add Snakefile" code/
mkdir -p results/stats
datalad run -m "Run Snakemake pipeline" \
    -i inputs/ref/genome.fa.gz -o results/stats \
    "snakemake -s code/Snakefile --cores 1"
git log -1
```
*(A one-rule toy pipeline — put your real Snakefile here.)*

### Clean up when you're completely done

Annexed content is read-only, so restore write permission first:

```bash
chmod -R u+w ~/datalad-course
rm -rf ~/datalad-course
```

### On your own

1. Write a CSV of 3–4 ENA FASTQ URLs for a small public run (e.g. from the ENA browser's
   "Download report" → `fastq_ftp`) with `sample` and `read` columns, and `addurls` them with
   the template `raw/{sample}_R{read}.fastq.gz`. Add `-J 4`.
2. Use `datalad rerun --script analysis.sh --since=` and read the result. What is missing
   that a methods section would still need?
3. Sketch the dataset layout for a real cohort project: raw runs, references, indices,
   per-sample alignments, joint calling. Where are subdatasets, where's the RIA store?

### Questions

1. Why is `addurls --fast` convenient but weaker for reproducibility?
2. What does `containers-run` add to the provenance record compared to `run`?
3. How can you check that an *entire* analysis is reproducible with one command?
4. What is the division of labour between Snakemake and DataLad?
5. Why should parallel cluster jobs not all `datalad save` into the same dataset folder?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

1. It records URLs without downloading, so the keys are `URL-…` keys with no checksum:
   git-annex can't verify that what you download later is what the table pointed to. A
   full download (or migrating after `get`) gives a real checksum.
2. The name of the container whose image — an annexed, checksummed file in the dataset —
   ran the command. The exact software version is pinned and travels with the dataset.
3. `datalad rerun --branch=verify --since=` replays every run commit; then
   `git diff master..verify` — an empty diff means every output was reproduced bit-for-bit.
4. Snakemake decides *what* to compute and in which order (the DAG, parallelism, resuming).
   DataLad versions inputs/outputs, records *that* the pipeline ran with which inputs, and
   moves data between machines.
5. `datalad save` writes to the same Git index and annex; concurrent saves race and can
   fail or corrupt the commit. Use one clone or branch per job, then merge.

</details>

**Previous:** [Lesson 5](dl-lesson-05-sharing.md) · 🎉 **Course complete!**
See the [cheat sheet](datalad-cheatsheet.md).
