# FAIR for Genomics — Cheat Sheet

## The 15 principles
| | |
|---|---|
| **F1** persistent ID · **F2** rich metadata · **F3** metadata name the data's ID · **F4** registered/searchable |
| **A1** retrievable by ID, standard protocol (**A1.1** open, **A1.2** authentication if needed) · **A2** metadata outlive data |
| **I1** formal shared language · **I2** FAIR vocabularies · **I3** qualified references to other data |
| **R1** rich accurate attributes · **R1.1** license · **R1.2** provenance · **R1.3** community standards |

**FAIR ≠ open.** As open as possible, as closed as necessary.

## Identifiers
| Thing | Pattern | Example |
|---|---|---|
| Study | `PRJNA…` `PRJEB…` | PRJEB1787 |
| Sample | `SAMN…` `SAMEA…` `SAMD…` | SAMEA2591098 |
| Experiment / Run | `SRX…` `ERX…` / `SRR…` `ERR…` | ERX289006 / ERR315859 |
| Assembly | `GCF_#########.v` `GCA_…` | GCF_000005845.2 (keep the version!) |
| Organism | `NCBITaxon:n` | NCBITaxon:511145 |
| Person / Institution | ORCID / ROR | 0000-0002-1825-0097 |
| Dataset / software release | DOI | 10.5281/zenodo.… |

Hierarchy: **Study → Sample → Experiment → Run (FASTQ)**.

## Tidy sample-sheet rules
One row per sample · one header · TSV/CSV, UTF-8 · dates `YYYY-MM-DD` · no spaces in IDs ·
one value per cell · empty = unknown · units in the dictionary · no free text in data columns ·
never edit in a spreadsheet that guesses types (`SEPT1`!).

## Data dictionary columns
`name  description  type  required  unit  allowed_values  pattern  standard`

## Format metadata
| Format | Must also record |
|---|---|
| FASTQ | sample, run, platform, md5 (sidecar sheet) |
| BAM/CRAM | `@SQ` (with `AS`, `M5`), `@RG`, `@PG`; CRAM needs the exact reference |
| VCF | `##reference`, `##contig`, `##source`, INFO/FORMAT definitions |

## Licenses (SPDX)
`CC0-1.0` data, no conditions · `CC-BY-4.0` data/text, cite me · `MIT` / `Apache-2.0` code ·
`GPL-3.0-or-later` copyleft. Avoid `-NC` / `-ND`. **No license = all rights reserved.**

## `CITATION.cff` minimum
```yaml
cff-version: 1.2.0
message: "If you use this dataset, please cite it as below."
type: dataset
title: "…"
authors: [{family-names: …, given-names: …, orcid: "https://orcid.org/…"}]
version: 1.0.0
date-released: YYYY-MM-DD
license: CC-BY-4.0
identifiers: [{type: doi, value: 10.5281/zenodo.…}]   # after archiving
```

## README headings
Overview · Data · How to reproduce · Access · License · How to cite · Contact

## Zenodo in four steps
Enable the repo in Zenodo → GitHub · tag `vX.Y.Z` · publish a GitHub release · copy the **version DOI** into `CITATION.cff`.
Concept DOI = all versions; version DOI = exactly this one. Practice at `sandbox.zenodo.org`.

## Course tools
```bash
python3 materials/make_fake_data.py                          # fake FASTQ/reference/VCF
python3 materials/validate_samples.py samples.tsv dictionary.tsv
python3 materials/check_fair.py .                            # PASS / WARN / FAIL, exit 1 on FAIL
python3 materials/make_rocrate.py . --name … --description … --license … --author …
md5sum data/* > checksums.md5 ; md5sum -c checksums.md5
curl -s "https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJEB1787&result=read_run&fields=run_accession,sample_accession,fastq_md5&limit=3"
```

## The FAIR requirements block (deliverable)
**MUST PRODUCE** metadata + dictionary, reference record, checksums, README, LICENSE, CITATION.cff, VCF/BAM headers, RO-Crate ·
**MUST RECORD** who/what ran it, date, command, commit, software versions, input checksums, reference, seeds ·
**MUST NOT** invent identifiers, guess metadata, overwrite raw data, publish controlled data, pick a license alone ·
**DONE** = `check_fair.py` exits 0, WARNs explained, MISSING items listed.
