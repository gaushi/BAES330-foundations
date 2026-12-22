# Homework 8 — Audit a dataset (about 60 min)

> **Homework.** Work through it **alone** (a classmate is welcome where noted). Try each part **before** opening its hint, and open hints one at a time.
> Write your answers in a file as you go; mistakes are fine and useful. **Answers are posted after the deadline** (`ANSWERS.md`).
> If you get stuck for more than 15 minutes on one part, write down where, and move on.


Your instructor tells you which dataset is yours, `dataset_A` or `dataset_B`. Work in this folder: it also holds `check_fair.py`, `validate_samples.py` and `fair-checklist.md`. Audit **only** your dataset.
You audit it as if it were a classmate's. Do **not** look for a `KEY` file: you are not given one.

**Part 1 — human audit first (20 min).** Without running any script, go through `fair-checklist.md` item by item on your dataset.
For every item write PASS / FAIL / UNSURE **and the evidence** (file name and line). Allowed tools: `ls`, `cat`, `less`, `md5sum`, `grep`.

**Part 2 — machine audit (10 min).**
```bash
python3 check_fair.py dataset_X
```
Compare with Part 1: what did the script find that you missed? What did **you** find that the script did not (and could not)?

**Part 3 — write the findings (15 min).** A table: *ID · what is wrong · evidence · severity (blocks publication / should fix / nice to have) · fix*.
Is every severity decision one the machine could make? Mark the findings that need a **person** to decide.

**Part 4 — requirement blocks (15 min).** Open `FAIR-REQUIREMENTS.md` from the course (`templates/`). For each finding your dataset had,
**which sentence of a requirement block would have prevented it?** If none, write the missing sentence. If you can, swap blocks with a classmate and check theirs against *your* findings.

**Done when:** your findings table has a fix for each item, and your block has at least two new or rewritten sentences.

---

## Hints

### Part 1: the human audit
<details><summary>Hint 1</summary>

Work through `fair-checklist.md` in order. For each item, write down the **file** where you looked, not just "ok".
</details>
<details><summary>Hint 2: useful commands</summary>

`ls -R`, `cat README.md`, `cat CITATION.cff`, `md5sum -c checksums.md5` (inside the dataset), `head results/*.vcf`, `cat metadata/provenance.json`.
</details>
<details><summary>Hint 3: things a script cannot judge</summary>

Do the license statements agree everywhere they appear? Are the software versions real versions? Are there personal details in any metadata field?
</details>

### Part 4
<details><summary>Hint</summary>

A good requirement sentence can be **checked** by someone else with a command. "Metadata is complete" is not checkable; "every column in `samples.tsv` appears in the data dictionary" is.
</details>
