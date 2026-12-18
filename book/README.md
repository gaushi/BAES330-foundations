# The manual (Tufte-style PDF)

`baes330-foundations-manual.pdf` collects the lessons covered so far as one book, set in the Tufte
style (wide margin with short notes and side footnotes, serif text, ruled code blocks).

**Contents:** Getting started · Git Lessons 1–8 · the git-annex introduction · the Git cheat sheet (appendix).

It is **generated from the course Markdown** (`../01_git/*.md` and `../02_git-annex/README.md`), so the lessons stay the single source:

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
