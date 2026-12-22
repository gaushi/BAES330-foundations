# Homework 7 — Review a sample sheet (about 45 min)

> **Homework.** Work through it **alone** (a classmate is welcome where noted). Try each part **before** opening its hint, and open hints one at a time.
> Write your answers in a file as you go; mistakes are fine and useful. **Answers are posted after the deadline** (`ANSWERS.md`).
> If you get stuck for more than 15 minutes on one part, write down where, and move on.


Your instructor gives you a number `NN`. Open the folder `files/` here: it holds `sheet_NN.tsv` (use only **your** number), `data_dictionary.tsv` and `validate_samples.py`. Work inside `files/`.
You get one sheet. Each sheet has **exactly three problems**.

**Part 1 — machine review (10 min).**
```bash
python3 validate_samples.py sheet_NN.tsv data_dictionary.tsv
```
List what the validator found. For each message, say in your own words **what the rule is** and **which line of the data dictionary** produces it.

**Part 2 — human review (15 min).** The validator found two problems; **one more is hiding** that the validator **cannot** see
(the format is valid, but the content is wrong or impossible). Find it. Hints: read the sheet like a biologist; compare rows with each other
and with `data_dictionary.tsv`; check dates, identifiers and file names against common sense.
For *every* problem write: row, column, what is wrong, and the **fix**.

**Part 3 — feedback in writing (10 min).** Return the sheet with a short review (`review.md`):
- the three problems and your proposed fixes,
- one thing the sheet did well,
- **one new rule** you would add to the data dictionary so the validator would have caught the hidden problem (name the column, type, `pattern` or `allowed_values`).

**Part 4 — think (10 min).** Did the validator find everything? Which problem type did the validator **never** catch, and why can a program not check it?
Which would a **second, different** tool (controlled vocabulary lookup, cross-table check) catch?

---

## Hints

### Part 1
<details><summary>Hint</summary>

Each validator message names a row, a column and the rule that failed. Find that column in `data_dictionary.tsv` and read its `type`, `allowed_values` or `pattern`.
</details>

### Part 2: the hidden problem
<details><summary>Hint 1</summary>

The validator checks each cell against its rule, never one row against another. Read the sheet as a biologist: do the rows make sense **together**?
</details>
<details><summary>Hint 2</summary>

Candidates: an identifier that belongs to a different species; two samples pointing at the **same** read file; a date that is valid but impossible.
</details>

### Part 3
<details><summary>Hint</summary>

A good new rule names a column and a check the validator could run: e.g. "must be unique", "must not be after today".
</details>
