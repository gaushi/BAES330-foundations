#!/usr/bin/env python3
"""Build the Tufte-style manual from the course Markdown lessons.

Usage: python3 build.py          (needs pandoc, xelatex, the tufte-latex package)
Reads  ../01_git/*.md and ../02_git-annex/README.md; writes build/*.tex and the PDF.
"""
import re, subprocess, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = HERE / "build"
BUILD.mkdir(exist_ok=True)

EMOJI = {  # not in the book fonts: replace with words
    "⚠️ ": "Caution: ", "⚠️": "Caution:", "⚠ ": "Caution: ", "⚠": "Caution:",
    "✅": "Yes:", "❌": "No:", "💡": "Tip:", "📝": "Note:", "🧹": "Clean up:",
    "🛑": "Stop:", "🎉": "", "⭐": "", "⏱️": "Timing:", "⏱": "Timing:", "\ufe0f": "",
}
MARGIN_MAX = 330   # blockquotes shorter than this become margin notes


def pandoc(md, fmt="markdown", extra=()):
    r = subprocess.run(["pandoc", "-f", fmt, "-t", "latex", "--wrap=preserve",
                        "--top-level-division=chapter", "--listings", *extra],
                       input=md, capture_output=True, text=True)
    if r.returncode:
        sys.exit("pandoc failed:\n" + r.stderr)
    return r.stdout


def clean(md):
    md = re.sub(r"[ ]*(?:⚠️|⚠)(?=\s*(?:\||$))", " (caution)", md, flags=re.M)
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
            if "```" not in block and len(block) <= MARGIN_MAX:
                tex = fix_code(pandoc(block)).strip()
                out.append("```{=latex}\n\\marginnote{" + tex + "}\n```")
                i = j
                continue
        out.append(ln)
        i += 1
    return "\n".join(out)


TEX_SPECIAL = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "_": r"\_", "%": r"\%", "&": r"\&",
               "#": r"\#", "$": r"\$", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}


def tex_escape(t):
    return "".join(TEX_SPECIAL.get(c, c) for c in t)


def fix_code(tex):
    """pandoc --listings output -> plain \\texttt (inline) and fvextra Verbatim (blocks): both handle Unicode."""
    tex = re.sub(r"\\passthrough\{\\lstinline(.)(.*?)\1\}", lambda m: "\\texttt{" + tex_escape(re.sub(r"\\([_#%&{}^~\\])", r"\1", m.group(2))) + "}", tex, flags=re.S)
    tex = re.sub(r"\\begin\{lstlisting\}(\[[^\]]*\])?", r"\\begin{Verbatim}[breaklines,breakanywhere,fontsize=\\footnotesize,frame=leftline,framerule=1.2pt,rulecolor=\\color{black!25},xleftmargin=0.8em]", tex)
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


def chapter(md, title=None):
    md = clean(md)
    if title:
        md = re.sub(r"^# .*$", "# " + title, md, count=1, flags=re.M)
    else:
        md = re.sub(r"^# Lesson \d+ — ", "# ", md, count=1, flags=re.M)
    md = re.sub(r"^(#{2,4}) \d+\. ", r"\1 ", md, flags=re.M)   # drop hand-numbered headings
    md = link_footnotes(margin_notes(md))
    return fix_code(pandoc(md))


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
        chapters.append((f"lesson-{n}", chapter(f.read_text(encoding="utf-8"))))

    # git-annex introduction (from the Part 2 README)
    annex = (ROOT / "02_git-annex" / "README.md").read_text(encoding="utf-8")
    body = section(annex, "# Introduction: why git-annex", "## Before you start")
    body = re.sub(r"## How it works in one picture.*", "", body, flags=re.S)
    chapters.append(("annex-intro", chapter(body, "git-annex: Git for the Data")))

    # Cheat sheet (appendix)
    cheat = (git / "git-cheatsheet.md").read_text(encoding="utf-8")
    chapters.append(("cheatsheet", chapter(cheat, "Git Cheat Sheet")))

    for name, tex in chapters:
        (BUILD / f"{name}.tex").write_text(tex, encoding="utf-8")
    (BUILD / "chapters.tex").write_text(
        "\n".join(f"\\input{{build/{n}.tex}}" if True else "" for n, _ in chapters), encoding="utf-8")
    print("chapters:", [n for n, _ in chapters])


if __name__ == "__main__":
    main()
