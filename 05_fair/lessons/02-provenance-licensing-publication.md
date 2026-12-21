# Lesson 2 — Provenance, Licensing & Publication 

**Goal:** make a dataset **reusable by strangers**: say who may do what with it
(license), how to cite it, where it is archived (DOI), what produced it (provenance) —
then audit a public dataset, fix the gaps in your own, and write the **FAIR requirements
block** that tells a person or an AI agent exactly what to produce and record.

**Keywords:** license · SPDX · `CITATION.cff` · README · Zenodo · DOI · RO-Crate · workflow registry
**Tools:** `python3`, `curl`, `git`; optional: a free Zenodo account, `cffconvert`

**Prerequisite:** [Lesson 1](01-fair-and-metadata.md) — you need the `~/fair-practice`
dataset from its Exercise.

---

## 1. Provenance: what produced this file?

**Provenance** = the answer to *"how did this result come to be?"*. For a genomics result
it has five parts:

| Part | Record it as | Tool that helps |
|------|--------------|-----------------|
| **Inputs** — exact bytes | checksums (`md5`/`sha256`), accessions with versions | git-annex, DataLad |
| **Reference** — exact version | assembly accession + md5 (Lesson 1) | `reference.json` |
| **Code** — exact version | git commit hash (and tag) | Git |
| **Software** — exact versions | `conda list --export`, container digest | conda, containers, Snakemake |
| **Execution** — what was run, by whom, when | the command, parameters, date, person/agent | `datalad run`, Snakemake, `provenance.json` |

If you completed the earlier courses, you already *have* most of this: `datalad run`
commits the command and inputs; Snakemake records parameters and environments per output.
The rest of this lesson is about **packaging** that knowledge so others can find and
trust it.

## 2. Licenses: "who may do what?"

> **No license ≠ free to use.** Without a license, default copyright applies: nobody may
> legally copy, modify or redistribute your work. If you want reuse, say so explicitly.

Pick **one license per kind of thing**, and name it with its **SPDX identifier**:

| What | Typical choices | SPDX id | Notes |
|------|-----------------|---------|-------|
| **Data and metadata** | Public domain dedication | `CC0-1.0` | no conditions; maximal reuse; easiest to combine |
| | Attribution required | `CC-BY-4.0` | reuse freely, **cite the authors** |
| **Code** (scripts, Snakefiles) | Permissive | `MIT`, `Apache-2.0`, `BSD-3-Clause` | do what you like, keep the notice (Apache adds a patent grant) |
| | Copyleft | `GPL-3.0-or-later` | derivative works must stay open |
| **Text, figures, docs** | Attribution | `CC-BY-4.0` | |

Cautions:
- **Avoid `-NC` (non-commercial) and `-ND` (no-derivatives)** unless required: they conflict
  with most other licenses, and "non-commercial" is vague (is a university spin-off commercial?).
- **Facts vs databases.** Raw facts are often not copyrightable, but some jurisdictions have
  *database rights*. An explicit `CC0`/`CC-BY` removes the doubt.
- **A license is not consent.** Licensing never overrides the consent terms or the data-use
  agreement for human data. Controlled-access data keep their *access conditions*; the
  license (if any) applies to the **metadata** you publish.
- **Third-party material** (a reference genome, a public database) keeps its *own* license/terms:
  cite and link them; do not relicense them.
- Mixed repositories: put the *data* license in `LICENSE` (or `LICENSE-data`) and the *code*
  license in `LICENSE-code`, and say which is which in the README.

Help choosing: <https://choosealicense.com> (code) and <https://creativecommons.org/chooser/> (data).
Full license texts: <https://spdx.org/licenses/>.

## 3. README standards

The README is the **human front door** — and what an agent reads first. Minimum headings
(the automated check in this lesson looks for them):

```markdown
# Title — one line
## Overview        what/why; organism, experiment, time frame
## Data            files and folders; formats; sample sheet and data dictionary
## How to reproduce   exact commands; software versions; reference
## Access          open or controlled; how to request access; embargo
## License         SPDX id(s) and which license covers what
## How to cite     point at CITATION.cff and the DOI
## Contact         a person or a group address that will still work
```
Good READMEs also give **file sizes**, **expected checksums**, **runtime/hardware**, and
a **changelog**. Community guidance, e.g. the Turing Way and "Make a README"
(<https://www.makeareadme.com/>), agrees on this shape.

## 4. `CITATION.cff` — make your dataset citable by machines

`CITATION.cff` (Citation File Format) is a small YAML file. GitHub shows a **"Cite this
repository"** button for it, Zenodo reads it, and reference managers can import it.

```yaml
cff-version: 1.2.0
message: "If you use this dataset, please cite it as below."
type: dataset                         # or: software
title: "E. coli heat-shock teaching dataset"
authors:
  - family-names: Student
    given-names: Sam
    orcid: "https://orcid.org/0000-0002-1825-0097"   # ORCID's documentation example
    affiliation: "Example University"
version: 1.0.0
date-released: 2026-01-15
license: CC-BY-4.0                    # SPDX identifier
repository-code: "https://github.com/<you>/<repo>"
identifiers:                          # add AFTER you have a DOI (Part G)
  - type: doi
    value: 10.5281/zenodo.0000000
    description: "Archived release on Zenodo"
```
The specification and a validator: <https://citation-file-format.github.io/>. If you can
install `cffconvert`, `cffconvert --validate` checks the file and `cffconvert -f bibtex`
turns it into a BibTeX entry.

> **Never invent an ORCID iD or a DOI.** Placeholders look real and end up in papers.
> Use the documentation example above only in exercises, and empty/commented fields otherwise.

## 5. Archiving with Zenodo and DOIs

A GitHub repository is **not an archive**: it can be renamed, rewritten or deleted.
A **DOI** (Digital Object Identifier) from an archive such as **Zenodo** (<https://zenodo.org>,
run by CERN) gives a **permanent, citable snapshot**.

How it works:

1. Create a free Zenodo account (log in with GitHub or ORCID).
2. In Zenodo → *GitHub* settings, switch on the repository.
3. On GitHub, create a **release** (`v1.0.0`, from a tag).
4. Zenodo archives that exact snapshot and mints a **DOI**.

Two DOIs per project — know the difference:

| | Meaning | Cite it when… |
|---|---|---|
| **Version DOI** | this exact release `v1.0.0` | reproducing a specific result |
| **Concept DOI** | always resolves to the *latest* version | "the dataset in general" |

Details to know:
- Archives are **immutable**: published files cannot be altered; fix mistakes in a new version.
- Zenodo has size limits per record (check the current limits; large raw reads belong in ENA/SRA, with Zenodo holding *metadata + derived files*).
- If both `CITATION.cff` and `.zenodo.json` exist, Zenodo may prefer one; check the current Zenodo docs.
- Practice on the **Zenodo sandbox** (<https://sandbox.zenodo.org>): a separate site with test DOIs (prefix `10.5072`) that real services ignore.
- With DataLad: `datalad export-archive` makes a tarball you can upload; for *raw reads*, deposit in **ENA/SRA/GEO** instead of Zenodo.

After publishing: **put the DOI in `CITATION.cff` and the README**, tag a new release, repeat.

## 6. Workflow registries and RO-Crate (overview)

Data are only half the story; the **workflow** that processes them should be findable too.

| Resource | What it is |
|---|---|
| **WorkflowHub** (<https://workflowhub.eu>) | registry for workflows (Snakemake, Nextflow, CWL, Galaxy…) with DOIs and metadata |
| **Dockstore** (<https://dockstore.org>) | registry for tools and workflows, container-centered |
| **nf-core** / **Snakemake workflow catalog** | curated, standardized pipelines |

**RO-Crate** (Research Object Crate, <https://www.researchobject.org/ro-crate/>) is a
lightweight packaging standard: **one JSON-LD file, `ro-crate-metadata.json`**, placed next to
your files that describes *what the files are, who made them, under which license, and how they
relate*. It is what registries and archives increasingly exchange. A minimal crate:

```json
{
  "@context": "https://w3id.org/ro/crate/1.1/context",
  "@graph": [
    { "@id": "ro-crate-metadata.json", "@type": "CreativeWork",
      "conformsTo": {"@id": "https://w3id.org/ro/crate/1.1"}, "about": {"@id": "./"} },
    { "@id": "./", "@type": "Dataset", "name": "…", "description": "…",
      "datePublished": "2026-01-15", "license": {"@id": "https://creativecommons.org/licenses/by/4.0/"},
      "author": {"@id": "https://orcid.org/…"},
      "hasPart": [ {"@id": "data/S01_R1.fastq.gz"} ] },
    { "@id": "data/S01_R1.fastq.gz", "@type": "File", "encodingFormat": "application/gzip" }
  ]
}
```
The `rocrate` Python package and *Workflow Run Crate* profiles add much more (workflow,
inputs/outputs, run provenance). We write the minimum by hand-assisted script.

## 7. Auditing against a FAIR checklist

Auditing = going through the 15 principles with **evidence**. Two kinds of check:

| | Strength | Weakness |
|---|---|---|
| **Automated** (`check_fair.py`) | fast, repeatable; catches missing/inconsistent files | cannot judge whether content is *meaningful* |
| **Human** (the checklist) | judges quality ("is `tbd` acceptable?") | slow; subjective — so always **write the evidence** |

Use both: the script first, then a person.

---

## Exercise 2

### Part A — Audit a public dataset

Use the checklist `~/BAES330-foundations/05_fair/templates/fair-checklist.md` (copy it to
`~/fair-practice/audit-public.md`). Worked example: ENA study **PRJEB1787**.

```bash
# F1/F4: the study record
curl -s "https://www.ebi.ac.uk/ena/portal/api/search?result=study&query=study_accession=%22PRJEB1787%22&fields=study_accession,study_title,center_name,first_public"

# F3/I2: run-level metadata and checksums
curl -s "https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJEB1787&result=read_run&fields=run_accession,sample_accession,instrument_platform,library_strategy,fastq_md5,fastq_ftp&limit=3"

# I2/R1: one sample's record (BioSample)
curl -s "https://www.ebi.ac.uk/ena/browser/api/xml/SAMEA2591098" | head -80
```
Fill in the checklist for it. Things worth noticing — an automated agent would have to cope with them:
the sample's `ENVO:xxxxxxxx` terms are *placeholders*, not real identifiers; some
sensor columns hold `99999` (probably a missing-value code — the record doesn't say), and
a `Further Details` field says `tbd`. Also find: where is the license/data-use policy
stated for ENA records? (Hint: the ENA "terms of use"/data-policy pages.)

Now choose **your own** public dataset — one from your field (an ENA/SRA study, a GEO
series, a Zenodo record) — and complete a second copy of the checklist. Write down its top three gaps.

### Part B — Audit your own dataset

```bash
cd ~/fair-practice
python3 ~/BAES330-foundations/05_fair/materials/check_fair.py .
```
You should still see `FAIL` for: `R1.1` (no license), `R1` (no `CITATION.cff`), `R1.3` (no
README) — plus `WARN` for BioSample, provenance and RO-Crate (the DOI warning appears after Part D,
once a `CITATION.cff` exists). Copy the
checklist to `audit-own.md` and fill it in **by hand** too, including what the script cannot see
(is the data dictionary actually clear? are the allowed values sensible?).

### Part C — License

```bash
cd ~/fair-practice
curl -sL https://raw.githubusercontent.com/spdx/license-list-data/main/text/CC-BY-4.0.txt -o LICENSE
head -3 LICENSE ; wc -l LICENSE
```
(or download from <https://creativecommons.org/licenses/by/4.0/legalcode.txt>).
Your dataset is metadata + data, so `CC-BY-4.0` it is; if you add scripts later, add
`LICENSE-code` with MIT (`https://raw.githubusercontent.com/spdx/license-list-data/main/text/MIT.txt`).

### Part D — README and `CITATION.cff`

Write `README.md` with the seven headings of Section 3 (fill them in properly — even for a teaching
dataset: where the data came from, how to verify checksums, access: `open`, license, citation, contact).

Write `CITATION.cff` from the example in Section 4. For the ORCID iD use **your real iD**
(free at <https://orcid.org/register>), or — for the exercise only — the documentation iD shown above.
Leave out `identifiers` until Part G.

```bash
python3 ~/BAES330-foundations/05_fair/materials/check_fair.py .
git add -A && git commit -m "Add license, README and CITATION.cff"
```
`R1`, `R1.1` and `R1.3` should now `PASS`.

### Part E — RO-Crate

```bash
python3 ~/BAES330-foundations/05_fair/materials/make_rocrate.py . \
    --name "E. coli heat-shock teaching dataset" \
    --description "Six paired-end WGS samples of E. coli K-12 MG1655 (control vs heat shock), with sample sheet, data dictionary and reference record." \
    --license https://creativecommons.org/licenses/by/4.0/ \
    --author "Student, Sam" --orcid https://orcid.org/0000-0002-1825-0097
python3 -m json.tool ro-crate-metadata.json | head -50
python3 ~/BAES330-foundations/05_fair/materials/check_fair.py . | grep F4
```
Open the JSON and find: the root dataset, the license, one `File` entity. Then **add**, by hand,
a `keywords` array and a `"creator"`/`"publisher"` of your choice to the root dataset. Re-validate with `python3 -m json.tool`.

> The crate lists files *as they are now*. If you add or rename files, **regenerate it** (it is
> cheap). In a real project, a Snakemake rule or a CI job should do this.

### Part F — Provenance record

Create `metadata/provenance.json`. Fill in **real values** from your system
(`git rev-parse --short HEAD`, `python3 --version`, today's date):
```json
{
  "executed_by": "Sam Student",
  "date": "2026-01-15",
  "command": "python3 ~/BAES330-foundations/05_fair/materials/make_fake_data.py",
  "workflow_commit": "<git hash>",
  "software": {"python": "<version>", "make_fake_data.py": "course materials"},
  "inputs_md5": "checksums.md5",
  "reference_accession": "GCF_000005845.2"
}
```
```bash
python3 ~/BAES330-foundations/05_fair/materials/check_fair.py . | grep provenance
```
In a real project this file is **generated by the pipeline** (Snakemake's `--report`, `datalad run`
records, `conda list --export`), not typed by a human. What would you need to add to a
Snakemake workflow to emit it? *(On your own #2.)*

### Part G — Archive: Zenodo walkthrough *(needs a Zenodo account; optional but recommended)*

1. Push the repository to a **public** GitHub repository (Zenodo archives what it can read; check that no restricted data are in it first!).
2. Go to <https://sandbox.zenodo.org> → log in with GitHub → *GitHub* → switch the repository **on**.
3. Tag and release:
   ```bash
   git tag -a v1.0.0 -m "First archived release"
   git push origin v1.0.0
   ```
   then on GitHub: *Releases → Draft a new release → choose `v1.0.0` → Publish*.
4. On Zenodo the record appears with a **DOI**. Open it: check title, authors, license, files.
5. Put the DOI into `CITATION.cff` (`identifiers:`) and the README, commit, and run `check_fair.py`:
   the `F1` DOI warning disappears. (For a *sandbox* DOI it begins `10.5072`; never cite
   those in a paper.)

If you don't have an account, read the Zenodo "GitHub integration" help page and write
down, in your own words, what would happen at each step and which file would change.

### Part H — Deliverable: the FAIR requirements block

You will now write the block that says **what an agent (or a new lab member) must produce
and record**. Start from `~/BAES330-foundations/05_fair/templates/FAIR-REQUIREMENTS.md`:

```bash
cp ~/BAES330-foundations/05_fair/templates/FAIR-REQUIREMENTS.md ~/fair-practice/FAIR-REQUIREMENTS.md
```
1. Replace the `<…>` defaults with your project's real choices (license, reference, access, corresponding author).
2. Check each row in "MUST PRODUCE" against `check_fair.py`: which items does the script verify? Which are *not* verified (judgment)? Add a line saying how each of those will be checked (a human review, `cffconvert`, …).
3. Check "MUST RECORD" against your `provenance.json`: is anything required in the block that your file lacks? Add it to both.
4. Add **two project-specific rules** to "MUST NOT" (for example: "never rename sample IDs", "never use a genome build other than the one in `reference.json`").
5. **Dry-run the block as the agent would:** delete `LICENSE`, run `check_fair.py` (it must `FAIL`), restore the file (`git checkout LICENSE`), run again (must exit 0). A requirement that no check can detect is not yet a requirement.

Finish:
```bash
python3 ~/BAES330-foundations/05_fair/materials/check_fair.py . ; echo "exit status: $?"
git add -A && git commit -m "FAIR requirements block, RO-Crate and provenance record"
```
Target: exit status **0**, no `FAIL`, and every `WARN` understood (typically: no BioSample accessions yet).

### On your own

1. **Cite it.** Install `cffconvert` (`pip install cffconvert`) and run
   `cffconvert -f bibtex -i CITATION.cff`. Paste the result into a `.bib` file. Does it look like something a journal would accept?
   (Look at the citation key and the `url`: the placeholder `<you>/<repo>` passes validation, but should not reach a paper.
   If `pip` warns that `conda` wants a newer `packaging`, that is the harmless warning from Snakemake Lesson 4.)
2. **Provenance by machine.** Write a Snakemake rule `provenance` that creates `metadata/provenance.json`
   from `shell`: `git rev-parse --short HEAD`, `date +%F`, and `snakemake --version`. Hint: use `shell:` with a heredoc, and `{{ }}` for literal braces (Snakemake Lesson 1).
3. **Add a failure mode.** Extend `check_fair.py` with a check you care about — for example, "no file in `data/` is larger than 1 GB" or "`samples.tsv` has no `NA` strings". Add the matching row to your requirements block.
4. **Controlled access.** Rewrite the README's "Access" section for a *hypothetical human* dataset: where metadata live, who the data access committee is, what an applicant must supply, and which files are never in the repository.

### Questions

1. What happens legally if a repository has no license?
2. Why prefer `CC0`/`CC-BY` over `CC-BY-NC` for data?
3. What is the difference between a version DOI and a concept DOI? Which do you cite in a methods section?
4. Why is a GitHub repository not an archive?
5. What does `check_fair.py` verify, and what can it **not** verify? Why do you need both it and the human checklist?
6. List four things an agent must *record* for a result to be reproducible.
7. Why must an agent never invent a DOI or an accession number, even as a placeholder?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

**Part A.** ENA has a data-use policy under which INSDC data are made freely available; the point
of the exercise is to find where it is stated (and notice it is a *policy page*, not a per-record machine-readable license — a gap
for F/R1.1 in the strict sense). The sample record's `ENVO:xxxxxxxx` is an invalid ontology ID, `99999` is
an undocumented sentinel, `tbd` is an unfinished field — all reduce **R1** and **I2**.

**Part B.** Expected failures: license, CITATION.cff, README. Things only a human sees: whether the
dictionary descriptions are precise, whether `access: open` is *true*, whether the strain name is spelled as the repository expects.

**Part H, step 5.** Removing `LICENSE` produces `[FAIL] R1.1 no LICENSE file`. If a rule has no failing test, add one.

**On your own #2.** Example:
```python
rule provenance:
    output: "metadata/provenance.json"
    shell:
        """
        cat > {output} <<EOF
{{
  "executed_by": "$USER",
  "date": "$(date +%F)",
  "command": "snakemake --cores 2",
  "workflow_commit": "$(git rev-parse --short HEAD)",
  "software": {{"snakemake": "$(snakemake --version)"}},
  "inputs_md5": "checksums.md5",
  "reference_accession": "GCF_000005845.2"
}}
EOF
        """
```
(Note the unindented `EOF` and the doubled braces.)

**Questions.**
1. Default copyright applies: nobody may legally copy, modify or redistribute it; "public on GitHub" is not permission (GitHub's terms allow viewing and forking within GitHub only).
2. NC and ND conflict with many other licenses, block combination into larger datasets and commercial/clinical reuse, and "non-commercial" is ambiguous.
3. A version DOI points to one exact release; the concept DOI always resolves to the latest. Cite the **version DOI** for reproducibility, so readers see what you used.
4. It can be edited, force-pushed, renamed, made private or deleted; there is no guarantee of long-term preservation and no immutable snapshot with a persistent identifier.
5. It verifies that required files exist, parse, validate and are mutually consistent (checksums, reference md5, VCF headers). It cannot judge whether descriptions are accurate, vocabularies appropriate, consent adequate or the dataset useful. Humans catch meaning; scripts catch drift and omission.
6. Any four of: exact command; git commit of the workflow; software versions; input checksums; reference accession and md5; parameters/config; random seeds; date; who/what ran it.
7. A plausible-looking fake identifier is worse than an empty field: it passes format checks, resolves to the wrong thing or nothing, and propagates into citations. Empty fields can be detected and reported; fabricated ones cannot.

</details>

**Previous:** [Lesson 1](01-fair-and-metadata.md) · **Back to:** [README](../README.md) · See the [cheat sheet](../cheatsheet.md).
