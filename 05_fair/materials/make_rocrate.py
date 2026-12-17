#!/usr/bin/env python3
"""Write a minimal RO-Crate (ro-crate-metadata.json) for a dataset folder.

usage: make_rocrate.py DATASET_DIR --name "..." --description "..." \
           --license https://creativecommons.org/licenses/by/4.0/ \
           --author "Family, Given" [--orcid https://orcid.org/0000-0000-0000-0000]

Lists every file under data/, metadata/, ref/ and results/ as a part of the crate,
with its encoding format and size. This is the *minimum* of RO-Crate 1.1; real
crates add more (see https://www.researchobject.org/ro-crate/). The `rocrate`
Python package can do this too. Python 3.6+, standard library only.
"""
import argparse
import datetime
import json
import os

FORMATS = {".fastq.gz": "application/gzip", ".fa": "text/x-fasta", ".vcf": "text/x-vcf",
           ".tsv": "text/tab-separated-values", ".json": "application/json", ".md5": "text/plain"}


def fmt(name):
    for ext, mime in FORMATS.items():
        if name.endswith(ext):
            return mime
    return "application/octet-stream"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("--name", required=True)
    ap.add_argument("--description", required=True)
    ap.add_argument("--license", required=True)
    ap.add_argument("--author", required=True)
    ap.add_argument("--orcid")
    a = ap.parse_args()

    parts = []
    for sub in ("data", "metadata", "ref", "results"):
        top = os.path.join(a.dataset, sub)
        for root, _, files in os.walk(top):
            for f in sorted(files):
                rel = os.path.relpath(os.path.join(root, f), a.dataset)
                parts.append({"@id": rel, "@type": "File", "name": f, "encodingFormat": fmt(f),
                              "contentSize": str(os.path.getsize(os.path.join(a.dataset, rel)))})
    author_id = a.orcid or "#author"
    graph = [
        {"@id": "ro-crate-metadata.json", "@type": "CreativeWork",
         "conformsTo": {"@id": "https://w3id.org/ro/crate/1.1"}, "about": {"@id": "./"}},
        {"@id": "./", "@type": "Dataset", "name": a.name, "description": a.description,
         "datePublished": datetime.date.today().isoformat(), "license": {"@id": a.license},
         "author": {"@id": author_id}, "hasPart": [{"@id": p["@id"]} for p in parts]},
        {"@id": author_id, "@type": "Person", "name": a.author},
        {"@id": a.license, "@type": "CreativeWork", "name": "License"},
    ] + parts
    doc = {"@context": "https://w3id.org/ro/crate/1.1/context", "@graph": graph}
    out = os.path.join(a.dataset, "ro-crate-metadata.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2)
        fh.write("\n")
    print("wrote %s (%d files described)" % (out, len(parts)))


if __name__ == "__main__":
    main()
