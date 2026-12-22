#!/usr/bin/env python3
"""Make the per-deck timing files that put "block n/N - label - until H:MM" in the footer.

Class runs 2:30-3:45 (agenda minutes are kept for reference; the footer shows block n/N and its label). For each deck CONFIG lists the agenda blocks of its 'Today' slide:
(minutes, short label, title of the first slide of the block). Start pages are found from the
current PDF, so after changing slides run:  python3 timing.py   (then rebuild the decks: bash timing.sh).
"""
import re, subprocess, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
START = 14 * 60 + 30     # 2:30 pm

CONFIG = {
 "01_git/slides/git-session1": [
   (10, "Welcome", None), (12, "Introductions", "Introductions"), (8, "Expectations", "Expectations"),
   (5, "Set-up check", "Why start with Git?"), (8, "Why Git?", "A short history of Git"),
   (20, "Activity: first repository", "Activity 1a"), (5, "Credentials demo", "Activity 2c"),
   (5, "Questions, at home", "At home")],
 "01_git/slides/git-session2": [
   (10, "Lesson 2 questions", None), (20, "Undoing things", "Why learn to undo?"),
   (20, "Branches and merging", "Branches: movable labels"), (10, "Your turn", "Your turn: Lesson 4"),
   (10, "Homework 1, questions", "Homework 1")],
 "01_git/slides/git-session3": [
   (5, "Questions", None), (20, "Merge conflicts", "What is a merge conflict?"),
   (30, "GitHub and remotes", "Remotes: a copy"), (10, "Your turn", "Your turn: Lesson 6"),
   (5, "At home", "At home")],
 "01_git/slides/git-session4": [
   (5, "Questions", None), (35, "Pull requests", "What is a pull request?"),
   (5, "Homework 2", "Homework 2: who does what"), (15, "git-annex, the idea", "Part 2: git-annex"),
   (5, "Questions", "At home, and next session")],
 "02_git-annex/slides/annex-session5": [
   (5, "Recap", None), (20, "Annex Lesson 1", "Activity 1a"), (25, "Annex Lesson 2", "Duplicates are free"),
   (25, "Questions, catch up", "Check yourself")],
 "03_datalad/slides/datalad-session6": [
   (5, "Recap", None), (20, "Annex Lesson 3", "init or initremote?"), (20, "Annex Lesson 4", "Activity 4a"),
   (18, "DataLad Lesson 1", "git-annex: the whole picture"), (12, "Questions", "At home")],
 "03_datalad/slides/datalad-session7": [
   (5, "Recap", None), (22, "DataLad Lesson 2", "The problem with an ordinary commit"),
   (20, "DataLad Lesson 3", "Clone is cheap"), (17, "Snakemake Lesson 1", "Two tools, two jobs"),
   (6, "Questions", "At home")],
 "04_snakemake/slides/snakemake-session8": [
   (5, "Recap", None), (20, "Snakemake Lesson 2", "One rule, many samples"),
   (22, "Snakemake Lesson 3", "Settings in a file"), (10, "Demo: DataLad run", "Now: the same workflow"),
   (13, "Questions", "At home")],
 "04_snakemake/slides/snakemake-session9": [
   (5, "Recap, conda check", None), (8, "Why pin, the linter", "The same code can give"),
   (15, "Lesson 4: conda env", "Activity 11b: a rule"), (7, "Containers, evidence", "Containers: pin"),
   (15, "Reports, paper trail", "Activity 11d"), (20, "Questions, mini-task", "Homework 5b")],
 "04_snakemake/slides/snakemake-session10": [
   (5, "Recap", None), (12, "Lesson 5: layout", "A project, not a folder"),
   (10, "Run recorded, replay", "Activity 12b"), (12, "Reproduce from a clone", "What does a clone bring?"),
   (10, "When a job fails", "Activity 12e: when a job fails"), (6, "On a cluster", "The same Snakefile on a cluster"),
   (15, "Questions", "At home")],
 "05_fair/slides/fair-session11": [
   (5, "Recap, what is FAIR", None), (8, "Principles, identifiers", "The 15 principles"),
   (14, "Lesson 1: sheet, dictionary", "Activity 13a"), (8, "Checksums, reference", "Checksums"),
   (3, "Controlled access", "Activity 13d"), (20, "Lesson 2 core", "Provenance: what"),
   (12, "Questions", "At home")],
 "06_project/slides/project-session12": [
   (5, "Recap, due dates", None), (10, "The project", "The project in one picture"),
   (10, "Timeline", "Weeks 7 to 15"), (10, "Teams", "Teams: one species each"),
   (15, "Authorship, credit", "Grades and authorship are separate"), (8, "AI, confidentiality", "AI in the project"),
   (5, "Grading", "Grading"), (7, "Questions", "Your questions")],
}

def clock(m):
    t = START + m
    return f"{t // 60 - 12}:{t % 60:02d}"

def titles(pdf):
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.check_output(["pdfinfo", str(pdf)], text=True)).group(1))
    out = []
    for i in range(1, n + 1):
        t = subprocess.check_output(["pdftotext", "-f", str(i), "-l", str(i), str(pdf), "-"], text=True)
        out.append(t.strip().split("\n")[0].strip() if t.strip() else "")
    return out

def main():
    for deck, blocks in CONFIG.items():
        pdf = ROOT / (deck + ".pdf")
        ts = titles(pdf)
        starts, prev = [], 0
        for _, label, first in blocks:
            if first is None:
                starts.append(0); continue
            idx = next((i for i in range(prev, len(ts)) if ts[i].startswith(first)), None)
            if idx is None:
                sys.exit(f"{deck}: no slide titled '{first}' after page {prev + 1}")
            starts.append(idx); prev = idx
        lines = []
        N, cum = len(blocks), 0
        ends = []
        for m, _, _ in blocks:
            cum += m; ends.append(cum)
        for pg in range(len(ts)):
            b = max(i for i, s in enumerate(starts) if s <= pg)
            lines.append(f"\\labblock{{{pg + 1}}}{{{b + 1}/{N} $\\cdot$ {blocks[b][1]} $\\cdot$ \\labclock{{{blocks[b][0]}}}}}")
        (ROOT / (deck + "-timing.tex")).write_text("% generated by sessions/timing.py\n" + "\n".join(lines) + "\n")
        print(deck, "ends", clock(ends[-1]), "| block start pages:", [s + 1 for s in starts])

main()
