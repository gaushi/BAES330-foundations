# Lesson 1 — FAIR and Metadata 

**Goal:** understand what FAIR means for a genomics dataset, and make your sample
information **machine-readable**: a clean sample sheet plus a data dictionary that a
program (or an AI agent) can validate.

**Keywords:** persistent identifier · controlled vocabulary · ontology · accession ·
data dictionary · reference version
**Tools:** a text editor, `python3`, `md5sum`, `curl`, `git`

**Pre-class reading (20 min):** Wilkinson *et al.* (2016), *The FAIR Guiding Principles
for scientific data management and stewardship*, Scientific Data —
<https://doi.org/10.1038/sdata.2016.18>. Also skim the one-page summary at
<https://www.go-fair.org/fair-principles/>.

**Prerequisite:** basic Git (Part 1 (Git), Lessons 1–3). DataLad and Snakemake are
*not* required; where they help, a note says so.

---

## 1. FAIR is not "open"

FAIR means data that **machines and people can find, understand and reuse** — including
you, in two years. It says nothing about making data public:

| | |
|---|---|
| **FAIR** | well-described, identified, standard formats, clear conditions of reuse |
| **Open** | anyone may download it without restriction |

Human genomes are the standard example: they can (and should) be FAIR *and* access-controlled.
The motto: **as open as possible, as closed as necessary**.

## 2. The 15 principles in one table

| | Principle (short form) | In genomics practice |
|---|---|---|
| **F1** | Globally unique, persistent identifier | Accessions (`SRR…`), DOIs, ORCID iDs, assembly accession **with version** |
| **F2** | Rich metadata | Sample sheet + data dictionary, not just file names |
| **F3** | Metadata contain the data's identifier | The sample sheet names the exact file (and checksum) for each sample |
| **F4** | Registered in a searchable resource | ENA/SRA/GEO, Zenodo, institutional repository |
| **A1** | Retrievable by identifier via a standard protocol | `https://`, `ftp`, `https://doi.org/…` |
| **A1.1** | …that is open, free, universally implementable | HTTPS — not "email me for a link" |
| **A1.2** | …with authentication/authorization where needed | EGA / dbGaP / controlled-access portals |
| **A2** | Metadata stay accessible even if the data are gone | Records remain after data are withdrawn or archived |
| **I1** | Formal, shared language for knowledge | TSV/JSON/YAML, VCF, SAM — not Word tables |
| **I2** | Vocabularies that are themselves FAIR | NCBI Taxonomy, INSDC terms, UBERON, ENVO, EFO |
| **I3** | Qualified references to other (meta)data | VCF → reference assembly; sample → BioSample |
| **R1** | Many accurate, relevant attributes | Complete, correct metadata |
| **R1.1** | Clear usage license | `LICENSE`, SPDX id in `CITATION.cff` (Lesson 2) |
| **R1.2** | Detailed provenance | Checksums, reference version, software versions, workflow |
| **R1.3** | Domain community standards | MIxS checklists, INSDC schemas, VCF/CRAM specs |

*Lesson 1 builds F2, F3, I1–I3 and R1.2. Lesson 2 builds F1, F4, R1.1 and R1.3.*

## 3. Persistent identifiers

A **persistent identifier (PID)** names a thing and keeps working after the web page, lab
or server has changed. In genomics you meet these daily:

| Identifies | Example | Notes |
|---|---|---|
| A **study** | `PRJNA…`, `PRJEB…` (BioProject) | one per project |
| A **biological sample** | `SAMN…`, `SAMEA…`, `SAMD…` (BioSample) | the *material*, not the sequencing |
| A **sequencing experiment** | `SRX…`, `ERX…`, `DRX…` | library + platform |
| A **sequencing run** (the FASTQ) | `SRR…`, `ERR…`, `DRR…` | what you actually download |
| A **genome assembly** | `GCF_000005845.2`, `GCA_…` | **always keep the `.2` version** |
| An **organism** | `NCBITaxon:511145` | CURIE: `prefix:number` |
| A **person** | ORCID iD `0000-0002-1825-0097` | |
| An **institution** | ROR id | |
| A **dataset / paper / software release** | DOI `10.5281/zenodo…` | resolves via `https://doi.org/` |

The INSDC accession hierarchy (NCBI SRA, ENA and DDBJ share it):

```
 Study  PRJEB1787
   └── Sample  SAMEA2591098          (the material: what was collected, where, when)
         └── Experiment  ERX289006   (library prep + platform)
               └── Run  ERR315859    (the FASTQ files)
```

Three habits:
1. **Version-qualified identifiers.** `GRCh38` is not enough; patches change coordinates.
   Use `GCF_000001405.40` (and say which annotation release).
2. **Store the identifier next to the data**, in a file that travels with it.
3. **Never invent your own identifier scheme** if a standard one exists — your own local
   `sample_id` is fine *in addition*.

## 4. Controlled vocabularies and ontologies

`E. coli`, `e coli`, `Escherichia coli K12` and `ecoli` are four strings for one organism.
A machine cannot know that. Three levels of discipline:

| Level | Example | Machine-friendly? |
|---|---|---|
| Free text | "heat shocked cells" | no |
| **Controlled vocabulary** — a fixed list | `control` or `heat_shock`, nothing else | yes |
| **Ontology / taxonomy** — terms with IDs and relationships | `NCBITaxon:511145` | yes, and it can be *reasoned* over |

Resources you will meet:

| Domain | Resource |
|---|---|
| Organisms | **NCBI Taxonomy** (`NCBITaxon:9606` human, `NCBITaxon:10090` mouse) |
| Sequencing terms | **INSDC** controlled lists: `library_strategy` (`WGS`, `RNA-Seq`…), `platform` (`ILLUMINA`, `OXFORD_NANOPORE`…) |
| Anatomy | UBERON |
| Environment | ENVO |
| Diseases / phenotypes | MONDO, EFO, HPO |
| Experimental methods | OBI |
| "What do I have to report?" | **MIxS** checklists from the Genomic Standards Consortium |

Look terms up at the **Ontology Lookup Service** (<https://www.ebi.ac.uk/ols4/>) or in the
FAIRsharing registry (<https://fairsharing.org>).

Rule of thumb: **store the ID *and* the human-readable label** (two columns), so people and
programs are both happy.

## 5. Genomics specifics

### Sample metadata
Minimum for almost any experiment: what organism (with taxon ID), where it came from
(strain, tissue, host, location), **when** (ISO 8601), how it was treated (condition),
how it was sequenced (strategy, platform, instrument), and which files belong to it.
Domain checklists (MIxS, the INSDC sample checklists) tell you what the community expects.

### Reference versions
A BAM or VCF is only meaningful relative to a reference. Record, **in a file in the dataset**:

- assembly name and **accession with version**,
- where you downloaded it (URL) and **its md5**,
- annotation source and release (Ensembl 112? GENCODE 46?),
- any alt-contig / decoy / masking choices.

### File formats and the metadata they carry

| Format | Carries its own provenance? | What you must add |
|---|---|---|
| **FASTQ** | **No.** Only read names and qualities | Sidecar: sample sheet with run, platform, md5 |
| **BAM / CRAM** | Header: `@SQ` (contigs, with `M5` md5 and `AS` assembly), `@RG` (read groups), `@PG` (program history) | Reference accession; **CRAM cannot be decoded without the exact reference** |
| **VCF** | Header: `##fileformat`, `##contig`, `##reference`, `##source`, `##INFO`/`##FORMAT` definitions | Make sure `##reference` and `##contig` are present — many tools forget |
| **Tables (TSV/CSV)** | No | A data dictionary |

### Controlled-access data
Human genomes, clinical phenotypes and some pathogen data may not be public. FAIR still applies:
- **Metadata stay findable and describe how to apply** (A1.2): who the data access committee
  is, the conditions, the repository (EGA, dbGaP, a national portal).
- The data are retrieved through an authenticated protocol — not by email attachment.
- **Never put identifiable human data in a public repository**, in a Git remote, or in a
  data dictionary example. When unsure, ask your data steward / ethics board. (This lesson
  is not legal advice.)
- Record the **access level per file** in the sample sheet (we use an `access` column).

## 6. Machine-readable tables: the rules

1. One **row per sample**, one **column per variable**, a single header row.
2. TSV or CSV, UTF-8. **Not** `.xlsx`, **not** merged cells, **not** colors as data.
3. Dates as `YYYY-MM-DD`. `05/03/2024` is 5 March in Europe and 3 May in the US.
4. One value per cell; the units go in the **data dictionary** (or the column name).
5. Empty cell = unknown. Pick **one** convention (not `NA`, `n/a`, `-`, `?` mixed).
6. No trailing spaces, no spaces in identifiers (`S 03` breaks pipelines).
7. Free-text comments go in a `notes` column, never mixed into data columns.
8. **Beware spreadsheets:** Excel has silently turned gene names like `SEPT1` and `MARCH1`
   into dates. Edit in a text editor or LibreOffice with columns forced to *text*.

> **The data dictionary** is a second table that describes the first: for each column, the
> meaning, type, unit, allowed values, and which standard the values come from. It is what
> turns a spreadsheet into *interpretable* data — and it lets a script validate your table.

---

## Exercise 1

You are given six *E. coli* K-12 MG1655 samples from a heat-shock experiment, with a
sample sheet that was typed by hand and **will not survive contact with a pipeline**.
Your job: make it FAIR-ready.

The course materials live in the repo (here assumed at `~/BAES330-foundations/05_fair`; adjust if you
cloned it elsewhere).

### Part A — Set up the practice dataset

```bash
mkdir ~/fair-practice && cd ~/fair-practice
git init -b main
python3 ~/BAES330-foundations/05_fair/materials/make_fake_data.py      # fake FASTQ, a reference, a VCF
mkdir metadata
cp ~/BAES330-foundations/05_fair/materials/messy_samples.tsv metadata/samples.tsv
ls -R | head -30
git add . && git commit -m "Add raw data and the messy sample sheet"
```
*(With DataLad you would use `datalad create` and `datalad save`; everything below works the same.)*

### Part B — Audit by eye

```bash
column -t -s$'\t' metadata/samples.tsv
```
Write down **every** problem you can spot, one line each. Aim for at least eight.
Then open the answers (below) and compare.

### Part C — Write the data dictionary

You can start in one of two ways.

**Quick path (used in class).** Start from a partial dictionary that already describes 11 of the 13
columns, and write the two rows that teach something: a `date` and an `enum`.
```bash
cp ~/BAES330-foundations/05_fair/materials/data_dictionary_partial.tsv metadata/data_dictionary.tsv
cat metadata/data_dictionary.tsv
```
Add one row each for `collection_date` and `condition` (hints below).

**Full path (more practice).** Start from the template, which describes only three columns, and
write the other ten yourself:
```bash
cp ~/BAES330-foundations/05_fair/materials/data_dictionary_template.tsv metadata/data_dictionary.tsv
```
The target columns of the **cleaned** sheet, in order, are:

`sample_id` · `biosample_accession` · `organism` · `organism_taxid` · `strain` ·
`collection_date` · `growth_medium` · `condition` · `library_strategy` · `platform` ·
`fastq_r1` · `fastq_r2` · `access`

Dictionary columns: `name  description  type  required  unit  allowed_values  pattern  standard`
(tab-separated; `type` is `string`, `integer`, `float`, `date` or `enum`; `allowed_values`
separated by `|`; `pattern` is a regular expression the *whole* value must match).

Hints: `collection_date` → type `date` (ISO 8601); `growth_medium` has two values (`LB`, `M9`);
`condition` has `control` and `heat_shock`; take `library_strategy` and `platform` values
from the INSDC lists (Section 4); `biosample_accession` is **not** required (no samples
are registered yet) but must match `SAM[NEA][0-9]+` when present; `access` is
`open` or `controlled`.

> Edit with a plain text editor and **real tab characters**. `cat -A file` shows tabs as `^I`.

### Part D — Run the validator and see what it finds

```bash
python3 ~/BAES330-foundations/05_fair/materials/validate_samples.py metadata/samples.tsv metadata/data_dictionary.tsv
```
**Predict first:** what will it complain about? The messy sheet says `Sample ID`, `Collected`…,
so the first run reports 23 problems, all about the *header row* (11 column names not in the
dictionary, 12 required columns missing). The validator only checks values in columns it
recognises, so header problems hide everything else.

Now see the value problems. This copy of the sheet has only its headers repaired:
```bash
python3 ~/BAES330-foundations/05_fair/materials/validate_samples.py \
  ~/BAES330-foundations/05_fair/materials/samples_headers_fixed.tsv metadata/data_dictionary.tsv
```
It reports 24 problems (dates, `Control`, `S 03`, `NovaSeq`, the file paths, the empty `S04` R2).
Which did you find by eye in Part B, and which did you miss?

**In class we pretend we fixed them** (fixing 24 problems by hand takes about half an hour):
```bash
cp ~/BAES330-foundations/05_fair/materials/solutions/samples.tsv metadata/samples.tsv
python3 ~/BAES330-foundations/05_fair/materials/validate_samples.py metadata/samples.tsv metadata/data_dictionary.tsv
```
You should see `OK: sample sheet is valid against the data dictionary`. Commit:
```bash
git add metadata && git commit -m "Machine-readable sample sheet and data dictionary"
```

**At home: fix it by hand.** Start again from the messy sheet
(`cp ~/BAES330-foundations/05_fair/materials/messy_samples.tsv metadata/samples.tsv`).
Rename the header row and add the missing columns (`organism_taxid` = `NCBITaxon:511145`,
`access` = `open`; `biosample_accession` may stay empty). Delete the `Notes` column *after*
copying anything important into your lab notes — metadata should not hide in free text.
Re-run the validator and fix **values** one problem at a time: dates, organism names,
condition spellings, platform names, the missing R2 file for `S04`.

Hints:
- `S 03` → `S03`; file names on disk are `data/S03_R1.fastq.gz`, so `fastq_r1` is the full relative path.
- `05/03/2024` — the note beside it says *5 March*. Convert, don't guess.
- `S06` has `NA` for the date and a note pointing to a lab book. You cannot guess a missing
  value. Pretend you asked the experimenter: *"S06 was harvested on 6 March 2024."* Record
  `2024-03-06` — and note how the answer would have been lost had nobody asked.
- `S04` has no `R2` listed, but `data/S04_R2.fastq.gz` exists on disk. Check with `ls data`
  before deciding that data are missing.

Repeat until you see `OK: sample sheet is valid against the data dictionary`.
*(Stuck? A reference solution is in `~/BAES330-foundations/05_fair/materials/solutions/`. Try first.)*

### Part E — Record the reference and checksums (F3, R1.2)

Every file must be identifiable, and the reference must be named exactly.

```bash
md5sum data/* > checksums.md5
head -3 checksums.md5
md5sum -c checksums.md5 | tail -2                # verifies every file
md5sum ref/ecoli_fake.fa                         # note this value
```
Create `metadata/reference.json` (replace `PUT_MD5_HERE`):
```json
{
  "assembly_name": "ASM584v2",
  "assembly_accession": "GCF_000005845.2",
  "organism": "Escherichia coli str. K-12 substr. MG1655",
  "source_url": "https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/005/845/GCF_000005845.2_ASM584v2/",
  "fasta_path": "ref/ecoli_fake.fa",
  "fasta_md5": "PUT_MD5_HERE",
  "note": "ref/ecoli_fake.fa is a 5 kb random stand-in for the real genome, used for teaching"
}
```
In a real project `fasta_path` would be the downloaded genome and the note would go away.
Check it parses: `python3 -m json.tool metadata/reference.json`.

### Part F — The VCF header (I3)

```bash
grep '^##' results/variants.vcf
```
This VCF says nothing about *which reference* its coordinates refer to, which contigs exist,
or which program made it. Insert these three lines after the `##INFO` line:
```
##source=teaching-example-caller 0.1
##reference=file:ref/ecoli_fake.fa
##contig=<ID=chrFake,length=5000,assembly=GCF_000005845.2>
```
(Any text editor; on Linux: `sed -i '2a ##source=teaching-example-caller 0.1\n##reference=file:ref/ecoli_fake.fa\n##contig=<ID=chrFake,length=5000,assembly=GCF_000005845.2>' results/variants.vcf`.)
Verify the three lines are before the `#CHROM` line, and that `ref/ecoli_fake.fa` really
has one sequence called `chrFake` of length 5000:
```bash
grep -c '>' ref/ecoli_fake.fa ; grep -v '>' ref/ecoli_fake.fa | tr -d '\n' | wc -c
```

### Part G — See how FAIR you are, then commit

```bash
python3 ~/BAES330-foundations/05_fair/materials/check_fair.py .
git add -A && git commit -m "Reference record, checksums and VCF header"
```
You should see `PASS` for F2, I1, F3, A1, I3 and both R1.2 checks, and `FAIL` for the
license, README and citation: those are **Lesson 2**. `WARN` lines are fine for now.

### Part H — Controlled access: sort the data

For each item decide: **A** public in the repository · **B** public metadata, data behind
an access procedure · **C** never leaves the institution. (Answers below.)

1. FASTQ files of 200 human whole genomes from consented patients.
2. The sample sheet for those genomes, with a de-identified `sample_id`, tissue, sequencing platform.
3. The same sheet with the patients' birth dates and postcodes.
4. The *E. coli* FASTQ files from this lesson.
5. A VCF of population allele frequencies aggregated over 10 000 people (no individual genotypes).
6. The data dictionary describing the columns of item 2.

### On your own

1. **Trace an accession.** Pick any ENA study (or use `PRJEB1787`) and list the hierarchy:
   ```bash
   curl -s "https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJEB1787&result=read_run&fields=study_accession,sample_accession,experiment_accession,run_accession,fastq_md5&limit=3"
   ```
   Which column is the *material*? Which is the *file*? Where is the checksum?
2. **Add a column** `od600` (optical density at harvest) as a `float` with unit
   `dimensionless (OD600)`, put values in the sheet (invent plausible ones), and validate.
   Then enter `abc` in one cell and read the error.
3. **Break it on purpose:** change `S05`'s condition to `Heat Shock`; what does the validator say?
   Why is a *list of allowed values* better than documentation in a README?
4. **Snakemake link:** read `metadata/samples.tsv` in a Snakefile with
   `pandas.read_csv(..., sep="\t")` and build the list of samples from it instead of
   `glob_wildcards` (see Snakemake Lesson 2). Why is a sample sheet a better source of truth than file names?

### Questions

1. Is FAIR data always open data? Give an example of each combination.
2. Why is `GRCh38` alone not an acceptable record of the reference you used?
3. What does a FASTQ file tell you about its sample? What must you add?
4. Why must a CRAM file be archived together with (or with a pointer to) its reference?
5. Give two reasons to store both `organism` and `organism_taxid`.
6. What is the difference between a controlled vocabulary and an ontology?
7. Why store dates as `YYYY-MM-DD` only?

---

<details>
<summary><strong>Answers</strong> (try first!)</summary>

**Part B — problems in the messy sheet.** Column names with spaces and inconsistent case
(`Sample ID`); `S 03` has a space in the identifier; organism written four ways
(`E. coli`, `e coli`, `Escherichia coli`) with no taxon ID; strain case differs (`mg1655`);
dates in four formats (`2024-03-05`, `05/03/2024` — ambiguous!, `March 5 2024`, `2024-3-6`) and one
`NA`; condition spelled `control`/`Control`, `heat shock`/`heat_shock`; library `WGS`/`wgs`/`whole genome`;
platform `Illumina`/`illumina HiSeq`/`ILLUMINA`/`NovaSeq` (a platform *and* a model mixed);
`S04` has an empty R2 cell and a note that doesn't say whether it exists; free-text
`Notes` mixing comments into the table; no BioSample accession, no access level, no units
or definitions anywhere.

**Part C** — a reference is in `materials/solutions/data_dictionary.tsv`. Your wording will
differ; what matters is that every row passes the validator and every `enum` lists its values.

**Part D** — expected output: 23 problems on the messy sheet (all about the header row), 24 on `samples_headers_fixed.tsv` (all values), then `OK` with `solutions/samples.tsv`. If you fix it by hand: final `S06` row: `collection_date` `2024-03-06`. The `S04` read-2 path is
`data/S04_R2.fastq.gz` (it exists; the cell was just empty). Platform `NovaSeq` is a
*model*, the INSDC platform is `ILLUMINA`; the model would go in a separate `instrument_model` column.

**Part H.** 1 → **B**: metadata public, data through an access committee (EGA/dbGaP-style).
2 → **A or B**: a de-identified sheet is usually fine to publish, but check re-identification
risk (rare disease + small town). 3 → **C**: direct identifiers. 4 → **A**. 5 → **A** if the
repository/ethics approval permits aggregate release (often yes, with minimum counts) —
confirm with your data steward. 6 → **A**: a dictionary describes columns, not people; it is
exactly the metadata that must stay findable.

**Questions.**
1. No. Open and FAIR (E. coli reads in ENA). Closed and FAIR (human genomes with metadata
   public and an access procedure). Open and not FAIR (a ZIP of unlabeled files on a website).
   Closed and not FAIR (a hard drive in a drawer).
2. GRCh38 has many patch releases (`GCF_000001405.26` vs `.40`); coordinates and contigs
   differ. The accession *with version*, plus the FASTA md5 and the annotation release,
   pin it down.
3. Nothing beyond read names/qualities (and sometimes a flowcell id in the header). You must add
   the sample, run, platform, library and a checksum in a sidecar sheet.
4. CRAM stores differences against the reference; without the same reference bytes it
   cannot be decoded. The header records the reference md5s (`M5`) so you can check you have the right one.
5. The ID is unambiguous for machines and survives renamings; the label is what a human
   reads and lets you spot a wrong ID.
6. A vocabulary is a flat list of allowed terms. An ontology adds identifiers, definitions
   and relationships (e.g. liver *is part of* digestive system), enabling queries such as "all samples from any digestive organ".
7. It is unambiguous, sorts correctly as text, and is the ISO 8601 standard that every tool parses.

</details>

**Next:** [Lesson 2 — Provenance, licensing & publication](02-provenance-licensing-publication.md) ·
**Back to:** [README](../README.md)
