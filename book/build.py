#!/usr/bin/env python3
"""Build the Tufte-style manual from the course Markdown lessons.

Usage: python3 build.py          (needs pandoc, xelatex, the tufte-latex package)
Reads  ../01_git/*.md, ../02_git-annex/*.md and ../03_datalad/dl-lesson-0[1-6]*.md and ../04_snakemake/lessons/0[1-5]-*.md and ../05_fair/lessons/0[1-2]-*.md; writes build/*.tex and the PDF.
"""
import re, subprocess, sys, pathlib
from indexing import add_index

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = HERE / "build"
BUILD.mkdir(exist_ok=True)

EMOJI = {  # not in the book fonts: replace with words
    "⚠️ ": "CAUTIONSYMBOL ", "⚠️": "CAUTIONSYMBOL", "⚠ ": "CAUTIONSYMBOL ", "⚠": "CAUTIONSYMBOL",  # -> \cautionmark (a drawn triangle)
    "✅": "Yes:", "❌": "No:", "💡": "Tip:", "📝": "Note:", "🧹": "Clean up:",
    "🛑": "Stop:", "🎉": "", "🏆": "", "⭐": "", "⏱️": "Timing:", "⏱": "Timing:", "🔥": "", "\ufe0f": "",
}
MARGIN_MAX = 330
DEMOTE_FILE = HERE / "demote.txt"      # keys of margin notes that did not fit on their page (written by fit_margins.py)
NOTES = []                             # registry of margin notes (written to build/notes.json)
# figures inserted right after a heading: (chapter file stem, heading text) -> figure macro
FIGURES = {
    ("lesson-01", "The three areas"): ["figAreas"],
    ("lesson-03", "The three flavors"): ["figResetGrid"],
    ("lesson-03", "Safety net"): ["figReflog"],
    ("lesson-04", "What is a branch"): ["figBranches"],
    ("lesson-04", "Two kinds of merge"): ["figFF", "figThreeWay"],
    ("lesson-05", "What is a merge conflict"): ["figConflict"],
    ("lesson-06", "Remotes"): ["figRemotes"],
    ("lesson-06", "How do you prove who you are"): ["figSSH"],
    ("lesson-07", "The feature-branch workflow"): ["figWorkflow"],
    ("lesson-07", "Three ways GitHub can merge"): ["figMergeButtons"],
    ("lesson-07", "Forks (contributing"): ["figFork"],
    ("lesson-07", "Part D"): ["figRule"],
    ("lesson-07", "Part A"): ["figSquash"],
    ("annex-intro", "The problem: Git was built"): ["figSizes"],
    ("annex-intro", "The idea: track"): ["figSymlink"],
    ("annex-intro", "What this gives"): ["figRouting"],
    ("annex-intro", "How it compares"): ["figKey"],
    ("annex-intro", "A real example"): ["figTeasdale"],
    ("annex-lesson-02", "Why `sync`"): ["figGetSync"],
    ("annex-lesson-03", "Where does the data"): ["figSpecial"],
    ("annex-lesson-04", "Versioning data"): ["figVersions"],
    ("dl-lesson-01", "A dataset is a Git repo"): ["figLayers"],
    ("dl-lesson-01", "`datalad save`"): ["figDLFlow"],
    ("dl-lesson-02", "^`datalad run`"): ["figRunSteps"],
    ("dl-lesson-03", "Cloning is cheap"): ["figCloneGet"],
    ("dl-lesson-03", "Data *or* recipe"): ["figDataRecipe"],
    ("sm-lesson-01", "When does Snakemake re-run"): ["figAskFile"],
    ("sm-lesson-02", "Wildcards: one rule"): ["figWildcard"],
    ("sm-lesson-02", "The DAG"): ["figDAG"],
    ("sm-lesson-03", "`threads` and `resources`"): ["figThreads"],
    ("sm-lesson-04", "Which version of the tool"): ["figEnvRecipe"],
    ("sm-lesson-05", "Scaling to a cluster"): ["figCluster"],
}   # blockquotes shorter than this become margin notes


def pandoc(md, fmt="markdown", extra=()):
    r = subprocess.run(["pandoc", "-f", fmt, "-t", "latex", "--wrap=preserve",
                        "--top-level-division=chapter", "--listings", *extra],
                       input=md, capture_output=True, text=True)
    if r.returncode:
        sys.exit("pandoc failed:\n" + r.stderr)
    return r.stdout


def clean(md):
    md = re.sub(r"[ ]*(?:⚠️|⚠)(?=\s*(?:\||$))", " CAUTIONSYMBOL", md, flags=re.M)
    for k, v in EMOJI.items():
        md = md.replace(k, v)
    # details/answers -> a normal heading
    md = re.sub(r"<details>\s*<summary>.*?</summary>", "\n### Answers to the questions\n", md, flags=re.S)
    md = md.replace("</details>", "")
    # navigation footers, horizontal rules
    md = re.sub(r"^\*\*Previous:\*\*.*?(\n\n|\Z)", "", md, flags=re.S | re.M)
    md = re.sub(r"^\*\*Next:\*\*.*$", "", md, flags=re.M)
    md = re.sub(r"^---+\s*$", "", md, flags=re.M)
    # relative links -> plain text (keep external links)
    md = re.sub(r"\[([^\]]+)\]\((?!https?://|#)[^)]*\)", r"\1", md)
    return md


def demoted():
    return set(DEMOTE_FILE.read_text(encoding="utf-8").splitlines()) if DEMOTE_FILE.exists() else set()


def margin_notes(md):
    """Short top-level blockquotes (no code) become Tufte margin notes."""
    out, lines, i, fence = [], md.split("\n"), 0, False
    while i < len(lines):
        ln = lines[i]
        if ln.lstrip().startswith("```"):
            fence = not fence
        if not fence and re.match(r">", ln):
            j = i
            while j < len(lines) and lines[j].startswith(">"):
                j += 1
            block = "\n".join(re.sub(r"^> ?", "", l) for l in lines[i:j])
            key = re.sub(r"\s+", " ", block).strip()[:60]
            if "```" not in block and len(block) <= MARGIN_MAX and key not in demoted():
                NOTES.append({"key": key, "text": block})
                tex = fix_code(pandoc(block)).strip()
                out.append("```{=latex}\n\\marginnote{" + tex + "}\n```")
            else:
                out.extend(lines[i:j])      # stays inline, as one whole callout (never split it)
            i = j
            continue
        out.append(ln)
        i += 1
    return "\n".join(out)


TEX_SPECIAL = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "_": r"\_", "%": r"\%", "&": r"\&",
               "#": r"\#", "$": r"\$", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}


def tex_escape(t):
    return "".join(TEX_SPECIAL.get(c, c) for c in t)


def rich(q):
    """Epigraph text: a newline becomes a line break; Cyrillic is set in a font that has it."""
    t = re.sub(r"[\u0400-\u04ff][\u0400-\u04ff ,.]*", lambda m: "\\leavevmode{\\cyrfont " + m.group(0) + "}", tex_escape(q))
    return t.replace("\n", "\\\\\n")


def fix_code(tex):
    """pandoc --listings output -> plain \\texttt (inline) and fvextra Verbatim (blocks): both handle Unicode."""
    tex = re.sub(r"\\passthrough\{\\lstinline(.)(.*?)\1\}", lambda m: "\\texttt{" + tex_escape(re.sub(r"\\([_#%&{}^~\\])", r"\1", m.group(2))) + "}", tex, flags=re.S)
    tex = re.sub(r"\\begin\{lstlisting\}(\[[^\]]*\])?", r"\\begin{Verbatim}[breaklines,breakanywhere,fontsize=\\footnotesize,xleftmargin=0.8em,frame=leftline,framerule=0.8pt,rulecolor=\\color{black!25}]", tex)
    tex = tex.replace("\\end{lstlisting}", "\\end{Verbatim}")
    tex = tex.replace("\\begin{longtable}", "{\\small\\begin{longtable}").replace("\\end{longtable}", "\\end{longtable}}")
    return tex


def link_footnotes(md):
    """External links become Tufte side notes (not inside tables, headings, quotes or raw LaTeX)."""
    out, raw = [], False
    for ln in md.split("\n"):
        if ln.startswith("```{=latex}"):
            raw = True
        if raw or ln.lstrip().startswith(("|", "#", ">")):
            out.append(ln)
        else:
            out.append(re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1^[<\2>]", ln))
        if raw and ln.startswith("```") and not ln.startswith("```{=latex}"):
            raw = False
    return "\n".join(out)


def add_figures(md, stem):
    """Insert figure macros (raw LaTeX) after the first block that follows the matching heading.

    A float placed straight after a heading can leave the heading stranded at a page bottom, so the figure
    goes after the first paragraph, list or table instead.
    """
    lines = md.split("\n")
    out, pending, i = [], [], 0
    while i < len(lines):
        ln = lines[i]
        out.append(ln)
        m = re.match(r"#{2,4} (.*)", ln)
        if m:
            for (st, text), figs in FIGURES.items():
                if st == stem and (m.group(1).startswith(text[1:]) if text.startswith("^") else text in m.group(1)):
                    pending = list(figs)
        elif pending and ln.strip() == "":
            # blank line: if the next non-blank line starts a block, copy that block, then emit the figures
            k = i + 1
            while k < len(lines) and lines[k].strip() == "":
                k += 1
            if k < len(lines) and not lines[k].startswith("#") and not lines[k].startswith("```"):
                end = k
                while end < len(lines) and lines[end].strip() != "":
                    end += 1
                out.extend(lines[i + 1:end])
                out += [""]
                for f in pending:
                    out += ["```{=latex}", "\\" + f, "```", ""]
                pending = []
                i = end
                continue
        i += 1
    return "\n".join(out)


def chapter(md, title=None, stem=None):
    md = clean(md)
    if title:
        md = re.sub(r"^# .*$", "# " + title, md, count=1, flags=re.M)
    else:
        md = re.sub(r"^# Lesson \d+ — ", "# ", md, count=1, flags=re.M)
    md = re.sub(r"^(#{2,4}) \d+\. ", r"\1 ", md, flags=re.M)   # drop hand-numbered headings
    if stem:
        md = add_figures(md, stem)
    md = link_footnotes(margin_notes(md))
    tex = fix_code(pandoc(md))
    # one drawn warning triangle everywhere (heading text gets a plain-text fallback for the PDF bookmarks)
    tex = re.sub(r"(\\(?:sub)*section\{[^\n]*?)CAUTIONSYMBOL", r"\1\\texorpdfstring{\\cautionmark{}}{}", tex)
    # inside code listings a drawn triangle cannot be typeset: use a plain marker there
    tex = re.sub(r"\\begin\{Verbatim\}.*?\\end\{Verbatim\}",
                 lambda m: m.group(0).replace("CAUTIONSYMBOL", "(!)"), tex, flags=re.S)
    return tex.replace("CAUTIONSYMBOL", "\\cautionmark{}")


def section(md, start, end=None):
    i = md.index(start)
    j = md.index(end, i) if end else len(md)
    return md[i:j]


def main():
    git = ROOT / "01_git"
    chapters = []

    # Getting started (from the Part 1 README)
    readme = (git / "README.md").read_text(encoding="utf-8")
    start = section(readme, "## Before you start", "## Related course")
    start = "# Getting Started\n\n" + start
    chapters.append(("getting-started", chapter(start, "Getting Started")))

    for f in sorted(git.glob("lesson-0*.md")):
        n = f.name[7:9]
        chapters.append((f"lesson-{n}", chapter(f.read_text(encoding="utf-8"), stem=f"lesson-{n}")))

    # git-annex introduction (from the Part 2 README)
    annex = (ROOT / "02_git-annex" / "README.md").read_text(encoding="utf-8")
    body = section(annex, "# Introduction: why git-annex", "## Before you start")
    body = re.sub(r"## How it works in one picture.*", "", body, flags=re.S)
    chapters.append(("annex-intro", chapter(body, "git-annex: Git for the Data", stem="annex-intro")))

    titles = {1: "Your First Annex Repository", 2: "Copies: get, drop and sync",
              3: "Storage and Data Integrity", 4: "Working with Real Data"}
    for f in sorted((ROOT / "02_git-annex").glob("annex-lesson-0*.md")):
        n = int(f.name[13:15])
        stem = f"annex-lesson-0{n}"
        chapters.append((stem, chapter(f.read_text(encoding="utf-8"), f"git-annex Lesson {n}: {titles[n]}", stem=stem)))

    # DataLad (Lessons 1-6)
    dl_titles = {1: "Your First Dataset", 2: "Provenance with datalad run", 3: "Consuming Data: clone, get, drop",
                 4: "Nested Datasets and the YODA Layout", 5: "Sharing and Collaboration", 6: "Power Tools"}
    for f in sorted((ROOT / "03_datalad").glob("dl-lesson-0[1-6]*.md")):
        n = int(f.name[10:12])
        stem = f"dl-lesson-0{n}"
        chapters.append((stem, chapter(f.read_text(encoding="utf-8"), f"DataLad Lesson {n}: {dl_titles[n]}", stem=stem)))

    # Snakemake (Lessons 1-5)
    sm_titles = {1: ("01-first-rules.md", "Your First Rules"),
                 2: ("02-wildcards-and-dag.md", "Wildcards and the DAG"),
                 3: ("03-config-logs-resources.md", "Config, Logs and Resources"),
                 4: ("04-environments-and-provenance.md", "Environments and Provenance"),
                 5: ("05-real-projects.md", "Real Projects")}
    for n, (fname, title) in sm_titles.items():
        stem = f"sm-lesson-0{n}"
        sm = ROOT / "04_snakemake" / "lessons" / fname
        chapters.append((stem, chapter(sm.read_text(encoding="utf-8"), f"Snakemake Lesson {n}: {title}", stem=stem)))

    # FAIR (Lessons 1-2)
    fair_titles = {1: ("01-fair-and-metadata.md", "FAIR and Metadata"),
                   2: ("02-provenance-licensing-publication.md", "Provenance, Licensing and Publication")}
    for n, (fname, title) in fair_titles.items():
        stem = f"fair-lesson-0{n}"
        fl = ROOT / "05_fair" / "lessons" / fname
        chapters.append((stem, chapter(fl.read_text(encoding="utf-8"), f"FAIR Lesson {n}: {title}", stem=stem)))

    # Cheat sheets (appendices)
    cheat = (git / "git-cheatsheet.md").read_text(encoding="utf-8")
    chapters.append(("cheatsheet", chapter(cheat, "Git Cheat Sheet")))
    acheat = (ROOT / "02_git-annex" / "annex-cheatsheet.md").read_text(encoding="utf-8")
    chapters.append(("annex-cheatsheet", chapter(acheat, "git-annex Cheat Sheet")))
    dcheat = (ROOT / "03_datalad" / "datalad-cheatsheet.md").read_text(encoding="utf-8")
    chapters.append(("datalad-cheatsheet", chapter(dcheat, "DataLad Cheat Sheet")))
    scheat = (ROOT / "04_snakemake" / "cheatsheet.md").read_text(encoding="utf-8")
    chapters.append(("snakemake-cheatsheet", chapter(scheat, "Snakemake Cheat Sheet")))
    fcheat = (ROOT / "05_fair" / "cheatsheet.md").read_text(encoding="utf-8")
    chapters.append(("fair-cheatsheet", chapter(fcheat, "FAIR Cheat Sheet")))

    from epigraphs import EPIGRAPHS
    for name, tex in chapters:
        if name in EPIGRAPHS:
            eps = EPIGRAPHS[name]
            if isinstance(eps, tuple):
                eps = [eps]
            block = "".join("\\epigr{" + rich(q) + "}{" + tex_escape(who) + "}\n" for q, who in eps)
            tex = re.sub(r"(\\chapter\{[^\n]*\n)", lambda m: m.group(1) + "\n" + block, tex, count=1)
        if name.startswith(("annex-lesson", "dl-lesson", "sm-lesson", "fair-lesson")):
            tex = "\\begingroup\\sloppy\n" + tex + "\n\\par\\endgroup\n"   # long inline commands
        if name not in ("cheatsheet", "annex-cheatsheet", "datalad-cheatsheet", "snakemake-cheatsheet", "fair-cheatsheet"):
            tex = add_index(tex)      # \index entries (see indexing.py)
        (BUILD / f"{name}.tex").write_text(tex, encoding="utf-8")
    (BUILD / "chapters.tex").write_text(
        "\n".join(f"\\input{{build/{n}.tex}}" if True else "" for n, _ in chapters), encoding="utf-8")
    import json
    (BUILD / "notes.json").write_text(json.dumps(NOTES, indent=1), encoding="utf-8")
    print("chapters:", [n for n, _ in chapters], "| margin notes:", len(NOTES))


if __name__ == "__main__":
    main()
