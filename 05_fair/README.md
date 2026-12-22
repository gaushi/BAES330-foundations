# Part 5 — FAIR Principles in Genomics: Hands-On Lessons

Make a genomics dataset **Findable, Accessible, Interoperable and Reusable** — by people
*and* by machines, including AI agents. Two sessions, each a short concept section
followed by exercises you type yourself, in the same style as the other parts of the course:

1. **Git & GitHub** — version your *code*
2. **git-annex** — version and distribute your *data*
3. **DataLad** — datasets that record *how every result was made*
4. **Snakemake** — automate the *analysis*
5. **FAIR** (this part) — make the *whole package* findable and reusable by others

> **Prerequisites:** basic Git and a Unix shell. The other parts are **not required** —
> they make the practical parts easier, and notes say where. **No bioinformatics software
> is needed**: all exercises use `python3` (standard library only), `md5sum`, `curl` and
> small fake files, and run in seconds.

## Sessions

| # | Session | You will learn | Lab |
|---|---------|----------------|-----|
| 7 (Tue) | [FAIR and metadata](lessons/01-fair-and-metadata.md) | the 15 principles, persistent identifiers, ontologies, INSDC accessions, reference versions, FASTQ/BAM/CRAM/VCF metadata, controlled access | write a machine-readable **sample sheet** and **data dictionary** |
| 8 (Thu) | [Provenance, licensing & publication](lessons/02-provenance-licensing-publication.md) | licenses, `CITATION.cff`, README standards, Zenodo/DOI, workflow registries, RO-Crate | **audit** a public dataset, then fix your own; write the **FAIR requirements block** |
| ⭐ | [Cheat sheet](cheatsheet.md) | principles, identifiers, files and commands on one page | |

**Pre-class reading :** Wilkinson *et al.* 2016, *The FAIR Guiding Principles
for scientific data management and stewardship* — <https://doi.org/10.1038/sdata.2016.18>.

**Deliverable :** the *FAIR requirements block* — a section, with checks, saying
what a person or an AI agent **must produce and record** for a dataset to count as done
([template](templates/FAIR-REQUIREMENTS.md)).

---

# Introduction: why FAIR for genomics?

## Data outlive projects — and people

A typical story: a postdoc leaves; two years later a reviewer asks *"which reference build,
and were samples 3 and 7 really treated alike?"* The answer is in a spreadsheet nobody can
open, a folder called `final_v3_REAL`, and one person's memory. The data exist; the
**knowledge needed to use them** is gone.

## What FAIR is

| | Means | In one line |
|---|---|---|
| **F** | Findable | has a persistent identifier and is described richly enough to be discovered |
| **A** | Accessible | retrievable by that identifier via a standard protocol — *with* authentication where needed |
| **I** | Interoperable | uses shared formats, vocabularies and references to other data |
| **R** | Reusable | has a clear license, provenance and community-standard documentation |

Two ideas matter most:

- **FAIR ≠ open.** Human genomes can be FAIR *and* access-controlled. *"As open as possible,
  as closed as necessary."*
- **FAIR is for machines first.** The 2016 paper stresses *machine-actionability*: software
  should be able to find, parse and combine data **without a human**. That includes
  pipelines, search services — and AI agents helping you analyze data.

## Why genomics is a hard case

| Challenge | Why it bites |
|---|---|
| Huge files, many formats | FASTQ, BAM/CRAM and VCF each carry *different* amounts of their own metadata (FASTQ: almost none) |
| Everything depends on a **reference** | A VCF without its assembly accession (with version) is a list of numbers |
| Sample metadata is messy | Hand-typed spreadsheets with `E. coli`, `e coli` and `ecoli` |
| Sensitive data | Human data need access control *and* findable metadata |
| Software changes results | Same reads, different aligner version → different variants |
| Long pipelines | "Which step produced this file?" is expensive to reconstruct afterwards |

## What this gives you

| Need | What you will have after this part |
|---|---|
| "Which samples are these?" | a validated **sample sheet** with a **data dictionary** |
| "Which reference?" | `reference.json` (accession **with version**, md5) |
| "Are these the right bytes?" | `checksums.md5` |
| "May I reuse this?" | `LICENSE` + SPDX id in `CITATION.cff` |
| "How do I cite it?" | `CITATION.cff` + a **DOI** from an archive |
| "What produced it?" | `provenance.json`, VCF/BAM headers, workflow record |
| "Can software read all this?" | `ro-crate-metadata.json` |
| "Is it all there?" | `check_fair.py` (automated) + a checklist (human) |

## How it fits with the other parts

| Question | Tool |
|---|---|
| Which version of the code? | Git |
| Which exact bytes, where are copies? | git-annex |
| What command made this commit's results? | DataLad |
| How do inputs become outputs? | Snakemake |
| **Can a stranger find, understand, cite and reuse the result?** | **FAIR practices (this part)** |

The earlier tools do much of the *recording*; FAIR adds the **description, identifiers,
license and publication** that make the record useful to others.

## Honest limits

- **FAIR is a spectrum, not a certificate.** Scores in this part are *evidence-based
  judgments*, not a seal of approval.
- **Scripts can check presence and consistency, not meaning.** `check_fair.py` can tell you
  a license exists; only a person can tell you it is the *right* one.
- **Ontologies and standards keep changing**; always record the **version** of what you used.
- **Not legal or ethics advice.** Licensing, consent and data-protection rules for human
  data are institutional and national — ask your data steward.
- **Effort is front-loaded.** Describing data *while you generate it* is cheap; reconstructing
  it later is not.

---

## Before you start

1. **Get the course files:**
   ```bash
   git clone <url-of-this-repo> ~/BAES330-foundations       # or download and unzip
   ```
   The exercises assume the folder is `~/BAES330-foundations/05_fair`; adjust paths if you put it elsewhere.
2. **Check your tools:**
   ```bash
   python3 --version       # 3.6 or newer
   md5sum --version | head -1      # on macOS use: md5 -r  (or install coreutils)
   curl --version | head -1
   git --version
   ```
3. **Optional extras:** `pip install cffconvert` (validate `CITATION.cff`), `pip install rocrate`
   (build RO-Crates), a free [Zenodo](https://zenodo.org) account and an [ORCID iD](https://orcid.org/register).
4. **Git identity configured** (`user.name`, `user.email`) — see Part 1 (Git).

## How to work through the lessons

- Type the commands yourself and **read the output**; the scripts' messages are written to teach.
- Lessons share **one practice folder, `~/fair-practice`**: Lesson 1 builds the metadata,
  Lesson 2 adds license, citation, provenance and packaging.
- Parts B–D of Lesson 1 involve editing **tab-separated** files: use a plain text editor and
  check tabs with `cat -A file`.
- Two parts of Lesson 2 need internet (`curl` to ENA) and one needs a Zenodo account (optional).
- Each lesson ends with *On your own* and *Questions*; answers are hidden at the bottom.
- The `materials/` folder holds the scripts and the fake data generator; `templates/` holds the
  audit checklist and the requirements-block template; `materials/solutions/` holds reference answers — **try first**.

## What is in this repository

```
05_fair/
├── README.md
├── cheatsheet.md
├── lessons/        01-fair-and-metadata.md · 02-provenance-licensing-publication.md
├── materials/      make_fake_data.py · messy_samples.tsv · data_dictionary_template.tsv · data_dictionary_partial.tsv · samples_headers_fixed.tsv
│                   validate_samples.py · check_fair.py · make_rocrate.py · solutions/
└── templates/      fair-checklist.md · FAIR-REQUIREMENTS.md
```
