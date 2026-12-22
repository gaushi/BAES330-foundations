#!/usr/bin/env bash
# Copy the built session decks into this folder, under one consistent name each.
# Build the decks first (pdflatex in each slides/ folder); add a line here for each new session.
set -euo pipefail
cd "$(dirname "$0")"
cp ../01_git/slides/git-session1.pdf         session1-git-basics.pdf
cp ../01_git/slides/git-session2.pdf         session2-undo-and-branches.pdf
cp ../01_git/slides/git-session3.pdf         session3-conflicts-and-remotes.pdf
cp ../01_git/slides/git-session4.pdf         session4-pull-requests.pdf
cp ../02_git-annex/slides/annex-session5.pdf session5-git-annex-first-repository.pdf
cp ../03_datalad/slides/datalad-session6.pdf session6-keeping-data-safe.pdf
cp ../03_datalad/slides/datalad-session7.pdf session7-recording-how-results-are-made.pdf
cp ../04_snakemake/slides/snakemake-session8.pdf session8-one-workflow-many-samples.pdf
cp ../04_snakemake/slides/snakemake-session9.pdf session9-which-software-made-this.pdf
cp ../04_snakemake/slides/snakemake-session10.pdf session10-from-practice-to-project.pdf
cp ../05_fair/slides/fair-session11.pdf session11-fair-and-metadata.pdf
cp ../06_project/slides/project-session12.pdf session12-project-briefing.pdf
echo "copied $(ls session*.pdf | wc -l) decks"
