<!-- FAIR requirements block.
     Paste this section into the instructions of whoever or whatever produces your
     dataset: your project README, a lab SOP, or the instruction file of an AI agent
     (e.g. AGENTS.md / CLAUDE.md / the task prompt).
     Replace everything in <angle brackets>. -->

## FAIR requirements — the work is NOT done until every item below is satisfied

**Project defaults** (do not choose these yourself; ask if a value is missing)
- Data license: `<CC-BY-4.0>`  ·  Code license: `<MIT>`
- Reference: `<GCF_000005845.2 (ASM584v2)>`
- Access level of raw reads: `<open | controlled>`
- Corresponding author and ORCID iD: `<Family, Given — https://orcid.org/0000-0000-0000-0000>`

### 1. MUST PRODUCE (in the dataset root)
| File | Requirement | How it is verified |
|------|-------------|--------------------|
| `metadata/samples.tsv` + `metadata/data_dictionary.tsv` | One row per sample; ISO dates; controlled values; every column documented | `validate_samples.py` exits 0 |
| `metadata/reference.json` | Assembly name, accession **with version**, source URL, FASTA path and md5 | `check_fair.py` |
| `checksums.md5` | md5 of every file in `data/` | `md5sum -c checksums.md5` |
| `README.md` | Overview, data, how to reproduce, access, license, how to cite, contact | `check_fair.py` |
| `LICENSE` | Full license text matching the project default | file present; SPDX id equals `CITATION.cff` |
| `CITATION.cff` | Title, authors (with ORCID), version, date-released, license (SPDX) | `check_fair.py`; `cffconvert --validate` if installed |
| VCF/BAM headers | `##reference`, `##contig`, `##source` (VCF); `@SQ` with assembly, `@PG` (BAM) | `check_fair.py` |
| `ro-crate-metadata.json` | Describes the dataset and lists its files | `check_fair.py` |

### 2. MUST RECORD (every time results are produced) → `metadata/provenance.json`
`executed_by` (person **or** agent name and model) · `date` (YYYY-MM-DD) · `command` (exact) ·
`workflow_commit` (git hash) · `software` (name → version for every tool) ·
`inputs_md5` (checksum file) · `reference_accession` · random seeds (if any) · parameters
(or the config file path and its checksum).

### 3. MUST NOT
- **Invent** identifiers — accessions, DOIs, ORCID iDs, taxon IDs, ontology terms. Look them up; if you cannot, leave the field empty and list it under `MISSING:` in your report.
- **Guess** missing metadata (dates, conditions, sample mix-ups). Ask, or leave empty and report.
- **Overwrite or edit raw data** in `data/`. Derived files go elsewhere.
- **Upload, publish or copy** controlled-access data, or change an access level.
- Put personal data (names of donors, dates of birth, postcodes) into any file.
- Choose or change a license without the project owner's decision.

### 4. DONE means
1. `python3 check_fair.py .` exits with status 0; **every WARN is explained** in the report.
2. Everything is committed; the commit message names what changed and why.
3. The final report lists: what was produced, what was recorded, what is **MISSING** and needs a human.
