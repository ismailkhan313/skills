#!/usr/bin/env python3
"""Check stages 4–5 of the poem translation pipeline.

  check.py renderings <parse.json> <translation.md>            stage 4: renderings A–E present (more allowed), each covers every verse, has Liberties
  check.py audit <parse.json> <translation.md> <audit.json>    stage 5: one finding per rendering per verse; every error revised, every minor revised or an open question

Exit code 0 = complete; 1 = gaps (listed); 2 = usage or unreadable input.
"""
import json
import re
import sys

VERDICTS = {"ok", "minor", "error"}
STANDARD = "ABCDE"  # side by side, measured, Shadhili devotional, after Lings, with commentary


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


AR_RE = re.compile(r"[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]")
LAT_RE = re.compile(r"[A-Za-zÀ-ɏḀ-ỿ]")


def rtl_lines(text, label):
    """Lines whose first letter is Arabic, outside frontmatter, code, [!arabic]/[!quote] callouts and tables.
    The vault's CSS sets a line's direction from its first letter."""
    gaps, fm, code, callout = [], False, False, False
    for n, s in enumerate(text.splitlines(), 1):
        if n == 1 and s == "---":
            fm = True
            continue
        if fm:
            fm = s != "---"
            continue
        if s.startswith("```"):
            code = not code
            continue
        if code:
            continue
        if re.match(r"^>\s*\[!(arabic|quote)\]", s):
            callout = True
            continue
        if callout and s.startswith(">"):
            continue
        callout = False
        if s.startswith("|"):
            continue
        a, l = AR_RE.search(s), LAT_RE.search(s)
        if a and (not l or a.start() < l.start()):
            gaps.append(f"{label} line {n} starts with Arabic (lead with transliteration or English): {s[:60]}")
    return gaps


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError as e:
        die(f"{path}: {e}")


def verses(parse_path):
    try:
        return [v["n"] for v in json.loads(read(parse_path))["verses"]]
    except (json.JSONDecodeError, KeyError) as e:
        die(f"{parse_path}: {e}")


def renderings(text):
    """{letter: body} for each '## Rendering X — …' section."""
    parts = re.split(r"^## Rendering ([A-Z])\b.*$", text, flags=re.M)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        body = re.split(r"^## (?!#)", parts[i + 1], maxsplit=1, flags=re.M)[0]
        out[parts[i]] = body
    return out


def check_renderings(ns, text):
    gaps = []
    rs = renderings(text)
    for letter in STANDARD:
        if letter not in rs:
            gaps.append(f"no '## Rendering {letter} — …' section (the standard set is A–E)")
    for letter, body in rs.items():
        tag = letter.lower()
        found = [int(x) for x in re.findall(rf"\^{tag}(\d+)\s*$", body, flags=re.M)]
        found += [int(x) for x in re.findall(r"^\|\s*(\d+)\s*\|", body, flags=re.M)]  # table renderings (C)
        missing = [n for n in ns if n not in found]
        if missing:
            gaps.append(f"Rendering {letter}: no block id for verse(s) {missing}")
        if found != sorted(found):
            gaps.append(f"Rendering {letter}: verses out of order {found}")
        blines = body.splitlines()
        for i, l in enumerate(blines[:-1]):
            if re.search(r"\s\^[a-z]\d+$", l) and blines[i + 1].strip():
                gaps.append(f"Rendering {letter}: block id '{l.split()[-1]}' is not followed by a blank line, so Obsidian shows it as text")
        if letter == "E":
            for l in blines:
                if re.search(r"\s\^e\d+$", l) and not re.match(r"^\*\*\d+\. .+\*\* \^e\d+$", l):
                    gaps.append(f"Rendering E: verse line '{l[:40]}…' must be one bold line: **N. text** ^eN")
            ids = [i for i, l in enumerate(blines) if re.search(r"\s\^e\d+$", l)]
            for i in ids:
                if i > 0 and blines[i - 1].strip() and not blines[i - 1].startswith("*"):
                    gaps.append(f"Rendering E: verse {blines[i].split()[-1]} is broken over two lines; make it one line")
        if not re.search(r"^### Liberties\s*$", body, flags=re.M):
            gaps.append(f"Rendering {letter}: no '### Liberties' section")
    return gaps, rs


def check_order(text):
    """The note reads: Profile, Literal translation, renderings, Word by word, Open questions."""
    heads = re.findall(r"^## (Profile|Literal translation|Rendering|Word by word|Open questions)\b", text, flags=re.M)
    order = ["Profile", "Literal translation", "Rendering", "Word by word", "Open questions"]
    gaps = [f"no '## {h}' section" for h in order if h not in heads]
    ranks = [order.index(h) for h in heads]
    if ranks != sorted(ranks):
        gaps.append(f"sections out of order; the note reads: {', '.join(order)}")
    return gaps


def check_audit(ns, text, audit):
    gaps, rs = check_renderings(ns, text)
    seen = {}
    for f in audit.get("findings", []):
        letter, n, verdict = f.get("rendering"), f.get("verse"), f.get("verdict")
        if verdict not in VERDICTS:
            gaps.append(f"audit {letter} {n}: verdict '{verdict}' not ok/minor/error")
        if not f.get("finding"):
            gaps.append(f"audit {letter} {n}: no finding text")
        if (letter, n) in seen:
            gaps.append(f"audit {letter} {n}: more than one finding; merge them")
        seen[(letter, n)] = verdict
    for letter in rs:
        for n in ns:
            if (letter, n) not in seen:
                gaps.append(f"audit: no finding for Rendering {letter} verse {n}")
    if not audit.get("summary"):
        gaps.append("audit: no 'summary'")
    revised = {(r.get("rendering"), r.get("verse")) for r in audit.get("revisions", [])}
    q = re.search(r"^## Open questions\s*$(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    opened = {(l, int(n)) for l, n in re.findall(r"^- \*\*([A-Z]) (\d+)\*\*", q.group(1), flags=re.M)} if q else set()
    if not q:
        gaps.append("no '## Open questions' section in the translation note")
    for key, verdict in sorted(seen.items(), key=str):
        if verdict == "error" and key not in revised:
            gaps.append(f"error {key[0]} {key[1]} has no entry in audit.json 'revisions'")
        if verdict == "minor" and key not in revised and key not in opened:
            gaps.append(f"minor {key[0]} {key[1]} is neither revised nor listed under '## Open questions' (- **{key[0]} {key[1]}** …)")
    return gaps


def main(argv):
    if len(argv) == 4 and argv[1] == "renderings":
        text = read(argv[3])
        gaps, _ = check_renderings(verses(argv[2]), text)
    elif len(argv) == 5 and argv[1] == "audit":
        text = read(argv[3])
        try:
            audit = json.loads(read(argv[4]))
        except json.JSONDecodeError as e:
            die(f"{argv[4]}: {e}")
        gaps = check_audit(verses(argv[2]), text, audit)
    else:
        print(__doc__)
        return 2
    gaps += check_order(text) + rtl_lines(text, "translation note")
    for g in gaps:
        print(g)
    print("COMPLETE" if not gaps else f"{len(gaps)} gap(s)")
    return 0 if not gaps else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
