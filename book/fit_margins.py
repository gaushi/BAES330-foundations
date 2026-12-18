#!/usr/bin/env python3
"""Find margin notes that run off the bottom of their page and demote them to inline blocks.

Builds the book, reads word positions from the PDF, and appends the keys of overflowing notes to demote.txt.
Repeats until nothing overflows (max 8 rounds).  Usage: python3 fit_margins.py
"""
import json, re, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
LIMIT = 772          # points from the top of an A4 page; the main text block ends near 764
MARGIN_X = 385       # words to the right of this x are margin material


def build():
    subprocess.run(["python3", "build.py"], cwd=HERE, check=True, capture_output=True)
    for _ in range(2):
        subprocess.run(["xelatex", "-interaction=nonstopmode", "book.tex"], cwd=HERE, capture_output=True)


def overflow_words():
    subprocess.run(["pdftotext", "-bbox", "book.pdf", "build/bbox.html"], cwd=HERE, check=True, capture_output=True)
    html = (HERE / "build/bbox.html").read_text(encoding="utf-8")
    out = []
    for i, page in enumerate(html.split("<page ")[1:], 1):
        for x0, y0, x1, y1, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', page):
            if float(x0) > MARGIN_X and float(y1) > LIMIT and float(y0) > 60:
                out.append((i, w))
    return out


def toks(t):
    return re.findall(r"[a-z0-9]+", t.lower())


def main():
    demote = (HERE / "demote.txt")
    for rnd in range(1, 9):
        build()
        ow = overflow_words()
        if not ow:
            print(f"round {rnd}: no margin overflow")
            return
        notes = json.loads((HERE / "build/notes.json").read_text(encoding="utf-8"))
        hit = []
        for page in sorted(set(p for p, _ in ow)):
            seq = [t for p, w in ow if p == page for t in toks(w)]
            grams = {" ".join(seq[i:i + 3]) for i in range(max(1, len(seq) - 2))}
            for n in notes:
                joined = " ".join(toks(n["text"]))
                if any(g in joined for g in grams) and n["key"] not in hit:
                    hit.append(n["key"])
        print(f"round {rnd}: overflow on pages {sorted(set(p for p, _ in ow))}; demoting {len(hit)} note(s)")
        if not hit:
            print("overflowing words match no note (a margin figure?):", [w for _, w in ow][:12])
            return
        old = demote.read_text(encoding="utf-8").splitlines() if demote.exists() else []
        demote.write_text("\n".join(old + [k for k in hit if k not in old]) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
