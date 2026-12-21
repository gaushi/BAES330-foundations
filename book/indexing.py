"""Build the book's index: insert \\index entries into the generated chapter LaTeX.

Commands are filed under their tool (git, git annex, datalad, snakemake) with the subcommand or flag
as a sub-entry; concepts are plain entries. Each term is indexed once per chapter, at its first
occurrence: in running text if it appears there, otherwise before the first code block that uses it.
"""
import re

GIT = ["add", "commit", "status", "log", "diff", "restore", "reset", "revert", "branch", "switch",
       "checkout", "merge", "rebase", "stash", "remote", "fetch", "pull", "push", "clone", "tag",
       "reflog", "init", "config", "show", "cherry-pick", "blame", "rm", "mv"]
ANNEX = ["init", "add", "get", "drop", "copy", "move", "whereis", "sync", "fsck", "metadata", "unlock",
         "lock", "addurl", "migrate", "numcopies", "initremote", "enableremote", "find", "info",
         "unused", "dropunused", "view", "group", "wanted"]
DATALAD = ["create", "save", "status", "run", "rerun", "clone", "get", "drop", "siblings", "download-url",
           "unlock", "diff", "push", "subdatasets"]
SNAKE_FLAGS = ["-n", "-p", "-F", "-R", "--cores", "--summary", "--lint", "--dag", "--report"]

# (index key text, sort/display macro, regex of the command text)
def tt(s):
    return "\\texttt{" + s + "}"

COMMANDS = []
for c in GIT:
    COMMANDS.append(("git", c, rf"git {re.escape(c)}(?![\w-])"))
for c in ANNEX:
    COMMANDS.append(("git annex", c, rf"git annex {re.escape(c)}(?![\w-])"))
for c in DATALAD:
    COMMANDS.append(("datalad", c, rf"datalad {re.escape(c)}(?![\w-])"))
for f in SNAKE_FLAGS:
    COMMANDS.append(("snakemake", f, rf"snakemake\b[^}}\n]*?\s{re.escape(f)}(?![\w-])"))
COMMANDS.append(("snakemake", "Snakefile", r"Snakefile"))

# plain concepts: (entry, regex), matched in running text only, case-insensitive
CONCEPTS = [
    ("staging area", r"staging area"), ("working directory", r"working directory"),
    ("branch", r"branch(?:es)?(?![\w-])"), ("merge conflict", r"merge conflicts?"),
    ("fast-forward merge", r"fast-forward"), ("pull request", r"pull requests?"),
    ("fork", r"forks?(?![\w-])"), ("remote", r"remotes?(?![\w-])"), ("SSH key", r"SSH keys?"),
    ("personal access token", r"personal access token"), ("reflog", r"reflog"),
    (".gitignore", r"\.gitignore"), ("commit", r"commits?(?![\w-])"),
    ("checksum", r"checksums?"), ("SHA256E", r"SHA256E"), ("MD5E", r"MD5E"),
    ("special remote", r"special remotes?"), ("numcopies", r"numcopies"), ("symlink", r"symlinks?"),
    ("annex", r"annex(?:ed)?(?![\w-])"), ("provenance", r"provenance"),
    ("reproducibility", r"reproducib\w+"), ("text2git", r"text2git"), ("dataset", r"datasets?"),
    ("sibling", r"siblings?"), ("dry run", r"dry[- ]run"), ("largefiles rule", r"largefiles"),
    ("metadata", r"metadata"), ("rule (Snakemake)", r"Snakemake rules?"),
    ("DataLad", r"DataLad"), ("Snakemake", r"Snakemake"), ("git-annex", r"git-annex"),
    ("GitHub", r"GitHub"),
]

VERB = re.compile(r"\\begin\{Verbatim\}.*?\\end\{Verbatim\}", re.S)
SKIP_LINE = re.compile(r"^\s*\\(?:chapter|section|subsection|subsubsection|paragraph|caption|hypertarget|label|epigr|marginnote\{\\cautionmark)")


def find_close(text, pos):
    """Index just after the closing brace of the group that contains position pos."""
    depth = 1
    i = pos
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return pos


def entry(tool, sub):
    return "\\index{" + tool + "@" + tt(tool) + "!" + sub.replace("-", "-") + "@" + tt(sub) + "}"


def add_index(tex):
    pieces = []          # list of (is_code, text)
    last = 0
    for m in VERB.finditer(tex):
        pieces.append((False, tex[last:m.start()]))
        pieces.append((True, m.group(0)))
        last = m.end()
    pieces.append((False, tex[last:]))

    done = set()
    out = []
    for is_code, seg in pieces:
        if is_code:
            ins = ""
            for tool, sub, rx in COMMANDS:
                key = (tool, sub)
                if key in done:
                    continue
                if re.search(r"(?<![\w/.-])" + rx, seg):
                    ins += entry(tool, sub)
                    done.add(key)
            out.append(ins + seg)
            continue
        # running text: commands in \texttt{...}, then concepts in plain text, line by line
        lines = seg.split("\n")
        for li, ln in enumerate(lines):
            if SKIP_LINE.match(ln):
                continue
            inserts = []          # (position, text)
            for tool, sub, rx in COMMANDS:
                key = (tool, sub)
                if key in done:
                    continue
                m = re.search(r"\\texttt\{" + rx, ln)
                if m:
                    end = find_close(ln, m.start() + len("\\texttt{"))
                    inserts.append((end, entry(tool, sub)))
                    done.add(key)
            for name, rx in CONCEPTS:
                key = ("concept", name)
                if key in done:
                    continue
                urls = [(u.start(), u.end()) for u in re.finditer(r"\\(?:url|href)\{[^}]*\}", ln)]
                m = None
                for cand in re.finditer(r"(?<![\w\\{-])" + rx, ln, re.I):
                    if not any(a <= cand.start() < b for a, b in urls):   # never index inside a web address
                        m = cand
                        break
                if m:
                    inserts.append((m.end(), "\\index{" + name.replace("@", "") + "}"))
                    done.add(key)
            for pos, text in sorted(inserts, reverse=True):
                ln = ln[:pos] + text + ln[pos:]
            lines[li] = ln
        out.append("\n".join(lines))
    return "".join(out)
