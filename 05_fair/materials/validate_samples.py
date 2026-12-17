#!/usr/bin/env python3
"""Validate a sample sheet (TSV) against a data dictionary (TSV).

usage: validate_samples.py samples.tsv data_dictionary.tsv

The data dictionary has one row per column of the sample sheet, with these columns:

  name            column name in the sample sheet
  description     what the column means (must not be empty)
  type            string | integer | float | date | enum
  required        yes | no
  unit            unit of measurement, or empty
  allowed_values  for type=enum: allowed values separated by |
  pattern         optional regular expression the whole value must match
  standard        the vocabulary / ontology / standard the values come from, or empty

Exit status 0 = valid, 1 = problems found. Python 3.6+, standard library only.
"""
import csv
import re
import sys
from datetime import datetime

DICT_COLUMNS = ["name", "description", "type", "required", "unit",
                "allowed_values", "pattern", "standard"]
TYPES = {"string", "integer", "float", "date", "enum"}


def read_tsv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        rows = list(reader)
        return reader.fieldnames or [], rows


def check_dictionary(fields, rows):
    problems = []
    missing = [c for c in DICT_COLUMNS if c not in fields]
    if missing:
        return ["dictionary: missing columns: " + ", ".join(missing)]
    seen = set()
    for i, r in enumerate(rows, start=2):
        name = (r["name"] or "").strip()
        where = "dictionary line %d (%s)" % (i, name or "?")
        if not name:
            problems.append(where + ": empty name")
            continue
        if name in seen:
            problems.append(where + ": duplicate name")
        seen.add(name)
        if not (r["description"] or "").strip():
            problems.append(where + ": empty description")
        if r["type"] not in TYPES:
            problems.append(where + ": type must be one of " + "/".join(sorted(TYPES)))
        if r["required"] not in ("yes", "no"):
            problems.append(where + ": required must be yes or no")
        if r["type"] == "enum" and not (r["allowed_values"] or "").strip():
            problems.append(where + ": enum needs allowed_values")
        if (r["pattern"] or "").strip():
            try:
                re.compile(r["pattern"])
            except re.error as e:
                problems.append(where + ": bad pattern (%s)" % e)
    return problems


def check_value(value, spec):
    """Return an error string, or None if the value is fine."""
    t = spec["type"]
    if t == "integer":
        if not re.fullmatch(r"-?\d+", value):
            return "not an integer"
    elif t == "float":
        try:
            float(value)
        except ValueError:
            return "not a number"
    elif t == "date":
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            return "not an ISO 8601 date (YYYY-MM-DD)"
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return "not a real calendar date"
    elif t == "enum":
        allowed = [a.strip() for a in spec["allowed_values"].split("|")]
        if value not in allowed:
            return "not one of: " + ", ".join(allowed)
    pattern = (spec["pattern"] or "").strip()
    if pattern and not re.fullmatch(pattern, value):
        return "does not match pattern " + pattern
    return None


def validate(samples_path, dict_path):
    problems = []
    dfields, drows = read_tsv(dict_path)
    problems += check_dictionary(dfields, drows)
    if problems:
        return problems
    spec = {r["name"].strip(): r for r in drows}

    sfields, srows = read_tsv(samples_path)
    for col in sfields:
        if col not in spec:
            problems.append("sheet: column '%s' is not in the data dictionary" % col)
    for name, s in spec.items():
        if s["required"] == "yes" and name not in sfields:
            problems.append("sheet: required column '%s' is missing" % name)

    ids = {}
    for lineno, row in enumerate(srows, start=2):
        label = row.get("sample_id") or "line %d" % lineno
        for col in sfields:
            if col not in spec:
                continue
            raw = row[col] if row[col] is not None else ""
            if raw != raw.strip():
                problems.append("%s: %s has leading/trailing whitespace" % (label, col))
            value = raw.strip()
            if value == "":
                if spec[col]["required"] == "yes":
                    problems.append("%s: %s is required but empty" % (label, col))
                continue
            err = check_value(value, spec[col])
            if err:
                problems.append("%s: %s = %r -> %s" % (label, col, value, err))
        if "sample_id" in row:
            if row["sample_id"] in ids:
                problems.append("%s: duplicate sample_id (also line %d)" % (label, ids[row["sample_id"]]))
            ids[row["sample_id"]] = lineno
    return problems


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    problems = validate(argv[1], argv[2])
    if problems:
        print("INVALID: %d problem(s)" % len(problems))
        for p in problems:
            print("  - " + p)
        return 1
    print("OK: sample sheet is valid against the data dictionary")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
