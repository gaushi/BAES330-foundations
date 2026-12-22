# BAES330 Foundations: reproducible workflows for genomics

Hands-on lessons for the foundation weeks of BAES330: an example **reproducibility workflow** built from
Git and GitHub, git-annex, DataLad, Snakemake and the FAIR principles. Every lesson has a short concept section,
exercises you type yourself, and hidden answers. After the lessons there is **homework** with hints.

| Part | Folder | Lessons | You will learn |
|---|---|---|---|
| 1 | [`01_git/`](01_git/README.md) | 8 | Git and GitHub: commits, history, undo, branches, conflicts, remotes, pull requests |
| 2 | [`02_git-annex/`](02_git-annex/README.md) | 4 | Managing large data files with Git: copies, `get`/`drop`, checksums, remotes |
| 3 | [`03_datalad/`](03_datalad/README.md) | 6 | Datasets with provenance: `run`/`rerun`, `clone`, nesting, sharing |
| 4 | [`04_snakemake/`](04_snakemake/README.md) | 5 | Workflows: rules, wildcards, config, environments, real projects (slides in `slides/`) |
| 5 | [`05_fair/`](05_fair/README.md) | 2 | FAIR metadata, identifiers, provenance, licensing, publication |

Also here:

- [`slides/`](slides/foundations-intro.pdf): the introduction to the course; each part also has its own `slides/` folder (LaTeX source and PDF).
- [`sessions/`](sessions/README.md): every session's slides as one PDF per class session, in one folder.
- [`book/`](book/baes330-foundations-manual.pdf): the lessons covered so far as one Tufte-style manual (generated from the Markdown).
- [`homework/`](homework/README.md): broken-on-purpose assignments for Git, git-annex, DataLad, Snakemake and FAIR, with hints (answers are posted by your instructor).
- [`06_project/`](06_project/slides/project-session12.pdf): the project briefing (Session 12), the first slides of the project part of the course.
- [`RECORDING.md`](RECORDING.md): optional guide to recording your terminal with asciinema, and `tools/check_cast.py` to check a recording.

## Getting the course

```bash
git clone git@github.com:gaushi/BAES330-foundations.git ~/BAES330-foundations
cd ~/BAES330-foundations
```
Start with `01_git/README.md`. Each part lists what to install. Do the parts **in order**: each builds on the one before.

## How to cite

GitHub's **Cite this repository** button (right-hand side of the repository page) reads [`CITATION.cff`](CITATION.cff) and gives APA and BibTeX. Releases are archived on Zenodo: version 1.0.1 is [10.5281/zenodo.25538908](https://doi.org/10.5281/zenodo.25538908). Cite the DOI of the version you used.

## License

Lessons and slides: [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Code: [MIT](LICENSES/MIT.txt). Logos are not covered. Details in [`LICENSE.md`](LICENSE.md).
