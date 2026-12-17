# FAIR audit checklist for a genomics dataset

Dataset audited: ______________________  Identifier (DOI/accession): ______________________
Auditor: __________  Date: __________

Score each item **2** = fully met, **1** = partly, **0** = not met, **n/a** = does not apply.
Write the **evidence** (a URL, a file name, a command and its output) — a score without
evidence does not count.

| ID | Question | Score | Evidence |
|----|----------|:----:|----------|
| **F1** | Does the dataset have a persistent identifier (DOI/accession) that resolves? Do samples have BioSample accessions? Are authors identified by ORCID? | | |
| **F2** | Is there a sample sheet / metadata with the organism (taxon ID), collection date, condition, platform, library strategy? | | |
| **F3** | Does the metadata name the exact files (run accessions or file names + checksums) it describes? | | |
| **F4** | Is it registered in a searchable resource (ENA/SRA/GEO, Zenodo, institutional catalogue)? | | |
| **A1** | Can you retrieve the data from the identifier using HTTPS/FTP, without asking a person? | | |
| **A1.2** | If access is restricted, is the procedure (who, how, conditions) written down and are metadata still public? | | |
| **A2** | Would the metadata remain available if the data files were removed (e.g. separate record)? | | |
| **I1** | Are metadata in a machine-readable format (TSV/JSON/XML), not PDF/Word/images of tables? | | |
| **I2** | Do value columns use controlled vocabularies / ontologies (IDs, not free text)? Is a data dictionary provided? | | |
| **I3** | Do files reference each other formally (VCF `##reference`/`##contig`; BAM `@SQ` assembly; sample → run accessions)? | | |
| **R1** | Is the metadata complete enough to repeat the analysis (no "tbd", placeholder IDs or unexplained sentinel values like 99999)? | | |
| **R1.1** | Is there a clear, machine-readable license for data (and code)? | | |
| **R1.2** | Is provenance recorded: reference version (accession + md5), software versions, workflow/commit, parameters, checksums? | | |
| **R1.3** | Does it follow community standards (INSDC/MIxS checklists, standard file formats, README)? | | |

**Total:** ___ / (2 × number of applicable items)

## Top three gaps to fix first
1.
2.
3.

## Notes on judgement
- Prefer *evidence you can paste* over impressions.
- A restricted-access dataset can still score 2 on A1.2 — FAIR is not "open".
- If something is unclear, record the question for the data owner; do not guess.
