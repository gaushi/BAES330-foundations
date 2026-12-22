#!/usr/bin/env python3
"""Automated FAIR checks for a small genomics dataset folder.

usage: check_fair.py [DATASET_DIR]        (default: current directory)

Each check prints PASS, WARN or FAIL with the requirement ID from the lessons'
"FAIR requirements block". Exit status is 1 if any check FAILs (WARN does not fail).
This script checks that things EXIST and are CONSISTENT. It cannot judge whether
the content is meaningful -- that is what the human audit is for.

Python 3.6+, standard library only.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_samples  # noqa: E402

RESULTS = []


def report(status, req, message):
    RESULTS.append(status)
    print("[%s] %-4s %s" % (status, req, message))


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def check_license(d):
    names = [n for n in os.listdir(d) if n.upper().startswith(("LICENSE", "LICENCE", "COPYING"))]
    if names:
        report("PASS", "R1.1", "license file present: " + ", ".join(sorted(names)))
    else:
        report("FAIL", "R1.1", "no LICENSE file in the dataset root")


def check_citation(d):
    path = os.path.join(d, "CITATION.cff")
    if not os.path.exists(path):
        report("FAIL", "R1", "CITATION.cff is missing")
        return
    text = read(path)
    missing = [k for k in ("cff-version", "message", "title", "authors") if not re.search(r"^%s:" % k, text, re.M)]
    if missing:
        report("FAIL", "R1", "CITATION.cff lacks required key(s): " + ", ".join(missing))
    elif not re.search(r"(family-names|name):\s*\S", text):
        report("FAIL", "R1", "CITATION.cff: authors has no names")
    else:
        report("PASS", "R1", "CITATION.cff has the required keys")
    m = re.search(r"^license:\s*(\S+)", text, re.M)
    known = {"CC0-1.0", "CC-BY-4.0", "CC-BY-SA-4.0", "MIT", "Apache-2.0", "BSD-3-Clause", "GPL-3.0-or-later"}
    if not m:
        report("FAIL", "R1.1", "CITATION.cff has no 'license:' (use an SPDX identifier, e.g. CC-BY-4.0)")
    elif m.group(1) not in known:
        report("WARN", "R1.1", "license %r is not in this script's list of common SPDX ids; check it" % m.group(1))
    else:
        report("PASS", "R1.1", "CITATION.cff license is an SPDX id: " + m.group(1))
    if re.search(r"10\.\d{4,9}/\S+", text):
        report("PASS", "F1", "a DOI is recorded in CITATION.cff")
    else:
        report("WARN", "F1", "no DOI yet in CITATION.cff (expected before you archive on Zenodo)")
    if re.search(r"orcid:\s*\S*\d{4}-\d{4}-\d{4}-\d{3}[\dX]", text):
        report("PASS", "F1", "an ORCID iD is recorded for an author")
    else:
        report("WARN", "F1", "no ORCID iD in CITATION.cff")


def check_readme(d):
    path = os.path.join(d, "README.md")
    if not os.path.exists(path):
        report("FAIL", "R1.3", "README.md is missing")
        return
    heads = " ".join(re.findall(r"^#+\s*(.+)$", read(path), re.M)).lower()
    wanted = {"overview/summary": ("overview", "summary", "about"),
              "data description": ("data", "files", "contents"),
              "how to reproduce/use": ("reproduc", "usage", "how to run", "how to use"),
              "access conditions": ("access",),
              "license": ("licen",),
              "how to cite": ("cite", "citation"),
              "contact": ("contact",)}
    absent = [label for label, keys in wanted.items() if not any(k in heads for k in keys)]
    if absent:
        report("FAIL", "R1.3", "README.md has no heading for: " + ", ".join(absent))
    else:
        report("PASS", "R1.3", "README.md has all standard sections")


def check_samples(d):
    sheet = os.path.join(d, "metadata", "samples.tsv")
    dic = os.path.join(d, "metadata", "data_dictionary.tsv")
    if not (os.path.exists(sheet) and os.path.exists(dic)):
        report("FAIL", "F2", "metadata/samples.tsv and/or metadata/data_dictionary.tsv missing")
        return
    problems = validate_samples.validate(sheet, dic)
    if problems:
        report("FAIL", "F2", "sample sheet invalid (%d problems; run validate_samples.py)" % len(problems))
        return
    report("PASS", "F2", "sample sheet is valid against its data dictionary")
    fields, rows = validate_samples.read_tsv(sheet)
    _, drows = validate_samples.read_tsv(dic)
    no_std = [r["name"] for r in drows if not (r["standard"] or "").strip()]
    if no_std:
        report("WARN", "I1", "data dictionary: no 'standard' stated for: " + ", ".join(no_std))
    else:
        report("PASS", "I1", "every column states the vocabulary/standard it uses")
    gone = []
    for r in rows:
        for col in ("fastq_r1", "fastq_r2"):
            if r.get(col) and not os.path.exists(os.path.join(d, r[col])):
                gone.append(r[col])
    if gone:
        report("FAIL", "F3", "files named in the sample sheet do not exist: " + ", ".join(gone[:4]))
    else:
        report("PASS", "F3", "every file named in the sample sheet exists")
    if "access" in fields and all(r.get("access") for r in rows):
        report("PASS", "A1", "access level stated for every sample")
    else:
        report("FAIL", "A1", "no 'access' value for every sample")
    if "biosample_accession" in fields and not any(r.get("biosample_accession") for r in rows):
        report("WARN", "F1", "no BioSample accessions yet (fine before submission)")


def check_checksums(d):
    manifest = os.path.join(d, "checksums.md5")
    if not os.path.exists(manifest):
        report("FAIL", "R1.2", "checksums.md5 is missing (md5 of every file in data/)")
        return
    listed = {}
    for line in read(manifest).splitlines():
        m = re.match(r"^([0-9a-f]{32})\s+\*?(.+)$", line.strip())
        if m:
            listed[m.group(2)] = m.group(1)
    on_disk = []
    data_dir = os.path.join(d, "data")
    if os.path.isdir(data_dir):
        for n in sorted(os.listdir(data_dir)):
            on_disk.append("data/" + n)
    unlisted = [p for p in on_disk if p not in listed]
    bad = [p for p, h in listed.items() if os.path.exists(os.path.join(d, p)) and md5_of(os.path.join(d, p)) != h]
    absent = [p for p in listed if not os.path.exists(os.path.join(d, p))]
    if unlisted or bad or absent:
        report("FAIL", "R1.2", "checksums.md5: %d unlisted, %d mismatching, %d missing" % (len(unlisted), len(bad), len(absent)))
    else:
        report("PASS", "R1.2", "checksums.md5 matches all %d files in data/" % len(listed))


def check_reference(d):
    path = os.path.join(d, "metadata", "reference.json")
    if not os.path.exists(path):
        report("FAIL", "R1.2", "metadata/reference.json is missing (which reference was used?)")
        return
    try:
        ref = json.loads(read(path))
    except ValueError as e:
        report("FAIL", "R1.2", "reference.json is not valid JSON: %s" % e)
        return
    need = ["assembly_name", "assembly_accession", "source_url", "fasta_path", "fasta_md5"]
    missing = [k for k in need if not ref.get(k)]
    if missing:
        report("FAIL", "R1.2", "reference.json lacks: " + ", ".join(missing))
        return
    if not re.fullmatch(r"GC[AF]_\d{9}\.\d+", ref["assembly_accession"]):
        report("FAIL", "R1.2", "assembly_accession must look like GCF_000005845.2 (with version)")
        return
    fa = os.path.join(d, ref["fasta_path"])
    if not os.path.exists(fa):
        report("FAIL", "R1.2", "reference fasta not found: " + ref["fasta_path"])
    elif md5_of(fa) != ref["fasta_md5"]:
        report("FAIL", "R1.2", "fasta_md5 in reference.json does not match the file")
    else:
        report("PASS", "R1.2", "reference.json complete; md5 matches the fasta")


def check_vcf(d):
    res = os.path.join(d, "results")
    vcfs = [os.path.join(res, n) for n in sorted(os.listdir(res))
            if n.endswith(".vcf")] if os.path.isdir(res) else []
    if not vcfs:
        report("WARN", "I3", "no .vcf files found in results/")
    for v in vcfs:
        head = [ln for ln in read(v).splitlines() if ln.startswith("##")]
        txt = "\n".join(head)
        miss = [k for k in ("##reference=", "##contig=", "##source=") if k not in txt]
        rel = os.path.relpath(v, d)
        if miss:
            report("FAIL", "I3", "%s header lacks %s" % (rel, ", ".join(miss)))
        else:
            report("PASS", "I3", "%s header records reference, contigs and source" % rel)


def check_provenance(d):
    path = os.path.join(d, "metadata", "provenance.json")
    if not os.path.exists(path):
        report("WARN", "R1.2", "metadata/provenance.json not present (Lesson 2, Part F)")
        return
    try:
        rec = json.loads(read(path))
    except ValueError as e:
        report("FAIL", "R1.2", "provenance.json is not valid JSON: %s" % e)
        return
    need = ["executed_by", "date", "command", "software", "inputs_md5", "reference_accession"]
    missing = [k for k in need if not rec.get(k)]
    if missing:
        report("FAIL", "R1.2", "provenance.json lacks: " + ", ".join(missing))
    elif not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(rec["date"])):
        report("FAIL", "R1.2", "provenance.json: date must be YYYY-MM-DD")
    else:
        report("PASS", "R1.2", "provenance.json records who/when/what/with-what")


def check_rocrate(d):
    path = os.path.join(d, "ro-crate-metadata.json")
    if not os.path.exists(path):
        report("WARN", "F4", "ro-crate-metadata.json not present (Lesson 2, Part E)")
        return
    try:
        doc = json.loads(read(path))
        graph = {e["@id"]: e for e in doc["@graph"]}
        ctx = json.dumps(doc["@context"])
    except (ValueError, KeyError, TypeError) as e:
        report("FAIL", "F4", "ro-crate-metadata.json is not a valid RO-Crate structure (%s)" % e)
        return
    problems = []
    if "w3id.org/ro/crate" not in ctx:
        problems.append("@context is not an RO-Crate context")
    if "ro-crate-metadata.json" not in graph:
        problems.append("no metadata descriptor entity")
    root = graph.get("./")
    if not root:
        problems.append("no root dataset './'")
    else:
        for k in ("name", "description", "license", "datePublished"):
            if not root.get(k):
                problems.append("root dataset lacks " + k)
        for part in root.get("hasPart", []):
            pid = part.get("@id", "")
            if pid not in graph:
                problems.append("hasPart %s has no entity" % pid)
            elif not os.path.exists(os.path.join(d, pid)):
                problems.append("hasPart file missing on disk: " + pid)
    if problems:
        report("FAIL", "F4", "RO-Crate: " + "; ".join(problems[:3]))
    else:
        report("PASS", "F4", "RO-Crate metadata is structurally valid and lists existing files")


def main(argv):
    d = os.path.abspath(argv[1] if len(argv) > 1 else ".")
    print("FAIR check of", d, "\n")
    check_samples(d)
    check_citation(d)
    check_license(d)
    check_readme(d)
    check_checksums(d)
    check_reference(d)
    check_vcf(d)
    check_provenance(d)
    check_rocrate(d)
    print("\n%d PASS, %d WARN, %d FAIL" % (RESULTS.count("PASS"), RESULTS.count("WARN"), RESULTS.count("FAIL")))
    return 1 if "FAIL" in RESULTS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
