# The manual (Tufte-style PDF)

`baes330-foundations-manual.pdf` collects the lessons covered so far as one book, set in the Tufte
style (wide margin with short notes and side footnotes, serif text, ruled code blocks).

**Contents:** Getting started · Git Lessons 1–8 · the git-annex introduction and Lessons 1–4 · DataLad Lessons 1–6 · Snakemake Lessons 1–5 · FAIR Lessons 1–2 · the Git, git-annex, DataLad, Snakemake and FAIR cheat sheets (appendices).

It is **generated from the course Markdown** (`../01_git/*.md`, `../02_git-annex/*.md` and `../03_datalad/dl-lesson-0[1-6]*.md`, `../04_snakemake/lessons/0[1-5]-*.md` and `../05_fair/lessons/0[1-2]-*.md`), so the lessons stay the single source:

```bash
./build.sh        # needs pandoc, xelatex and the tufte-latex package
```

How it works (`build.py`):

- lesson headings become chapters (chapter number = lesson number);
- short `>` callouts (Tip, Caution, notes) become **margin notes**; longer ones stay as indented blocks;
- external links become side footnotes; links to other lessons become plain text;
- `<details>` answer blocks become an "Answers to the questions" section;
- emoji are replaced by words (the book fonts do not include them).

Fonts: Linux Libertine, Linux Biolinum and DejaVu Sans Mono. Tufte's own `\maketitle` is replaced by a hand-set title page
because it fails on current LaTeX kernels.

## Figures and margin notes

- `figures.tex` holds the diagrams (adapted from the slides, sharing `../slides/tikz-styles.tex`). `build.py` inserts them after chosen headings (the `FIGURES` table).
- Long callouts become margin notes. `python3 fit_margins.py` rebuilds, finds notes that run off the bottom of a page, and lists them in `demote.txt`; those are then set inline instead. Run it after changing the text.

## Index

`indexing.py` adds `\index` entries to the generated chapter LaTeX at build time: commands are filed under their tool
(`git`, `git annex`, `datalad`, `snakemake`) with the subcommand or flag as a sub-entry, and a list of concepts is indexed in
running text. Each term is indexed once per chapter, at its first use. To add a term, edit the `GIT`/`ANNEX`/`DATALAD` lists or
`CONCEPTS` in `indexing.py`. `build.sh` runs `makeindex` between the two XeLaTeX passes.
