#!/usr/bin/env python3
"""Check an asciinema recording (.cast) before you submit it.

usage: check_cast.py FILE.cast [--expect TEXT ...] [--allow-fake-secrets]

What it does
  * reads the recording (asciicast v2 or v3) and prints duration, size and event count
  * looks for things that look like SECRETS (passwords, tokens, private keys) -- a recording
    contains everything that appeared on your screen, so a pasted token is in the file
  * with --expect TEXT (repeatable): checks that TEXT appears somewhere in the recording
    (for example --expect "git init" --expect "git commit")

Exit status: 0 = fine, 1 = problem found (missing expected text, or possible secrets),
2 = the file could not be read. Python 3.6+, standard library only.
Instructors can use the same script to triage a stack of submissions.
"""
import json
import re
import sys

ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\x1b[()][A-B0-2]")

SECRET_PATTERNS = [
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("password", re.compile(r"(?i)\b(?:password|passwd|passphrase)\s*[:=]\s*\S+")),
    ("key/token assignment", re.compile(r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|secret)\s*=\s*\S{6,}")),
]


def load(path):
    with open(path, encoding="utf-8") as fh:
        lines = [ln for ln in fh.read().splitlines() if ln.strip()]
    header = json.loads(lines[0])
    version = header.get("version")
    events = []
    t = 0.0
    for ln in lines[1:]:
        ev = json.loads(ln)
        if version == 3:
            t += float(ev[0])           # v3: time since previous event
        else:
            t = float(ev[0])            # v2: time since start
        events.append((t, ev[1], ev[2]))
    return header, events


def main(argv):
    args = argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    path = args[0]
    expects = []
    allow = False
    i = 1
    while i < len(args):
        if args[i] == "--expect" and i + 1 < len(args):
            expects.append(args[i + 1])
            i += 2
        elif args[i] == "--allow-fake-secrets":
            allow = True
            i += 1
        else:
            print("unknown argument: " + args[i])
            return 2
    try:
        header, events = load(path)
    except (OSError, ValueError, IndexError, KeyError) as e:
        print("Cannot read %s as an asciinema recording: %s" % (path, e))
        return 2

    text = ANSI.sub("", "".join(d for _, code, d in events if code == "o")).replace("\r", "")
    duration = events[-1][0] if events else 0.0
    print("file:      %s" % path)
    print("version:   asciicast v%s" % header.get("version"))
    print("title:     %s" % header.get("title", "(none)"))
    print("duration:  %.0f s (%.1f min)" % (duration, duration / 60.0))
    print("events:    %d output events, %d characters of text" % (len(events), len(text)))
    problems = 0

    if len(events) == 0 or len(text.strip()) < 50:
        print("PROBLEM: the recording is (almost) empty")
        problems += 1

    for what, rx in SECRET_PATTERNS:
        hits = []
        for ln in text.splitlines():
            if rx.search(ln):
                hits.append(ln.strip()[:100])
        if hits:
            label = "NOTE" if allow else "PROBLEM"
            print("%s: possible %s on screen (%d line(s)); first: %r" % (label, what, len(hits), hits[0]))
            if not allow:
                problems += 1
    if allow:
        print("(--allow-fake-secrets: only use this for Lesson 3, where the secrets are fake by design)")

    for e in expects:
        if e in text:
            print("ok:      found %r" % e)
        else:
            print("MISSING: %r not found in the recording" % e)
            problems += 1

    if problems:
        print("\n%d problem(s). Fix them (re-record if needed) before you submit." % problems)
        return 1
    print("\nLooks fine.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
