#!/usr/bin/env python3
"""Add tashkeel to Arabic in a text or Markdown file without altering the text.

  tashkeel.py list <file or folder>...    JSON: {file: {line number: line}} still to vocalise
  tashkeel.py apply <vocalised.json> --model NAME [--in-place]
      input: {"<file>": {"lines": {"<n>": "vocalised line"}, "notes": ["Line 3: doubtful ..."]}}

Lines are those of the [!arabic] callouts if the file has any, else every line with Arabic
outside frontmatter and code. apply refuses a file if any character other than an added
mark differs, or a mark already there is gone. By default it writes "<name> (tashkeel)"
beside the file; --in-place edits a Markdown note and keeps the old lines at its end.
"""
import argparse, datetime, json, re, sys, unicodedata
from pathlib import Path

ORIGINAL = "> [!quote]- Text as given by the source"
LETTERS = re.compile("[ء-غف-يٱ-ۓ]")


def clusters(line):
    """[(base character, set of marks on it)]."""
    out = []
    for c in unicodedata.normalize("NFC", line):
        if unicodedata.category(c) == "Mn" and out:
            out[-1][1].add(c)
        else:
            out.append((c, set()))
    return out


def fault(old, new):
    a, b = clusters(old), clusters(new)
    if [c for c, _ in a] != [c for c, _ in b]:
        return "letters, spacing or punctuation differ"
    if any(not x <= y for (_, x), (_, y) in zip(a, b)):
        return "an existing mark was removed or changed"
    if any(sum("ً" <= m <= "ِ" for m in y) > 1 for (_, x), (_, y) in zip(a, b) if x != y):
        return "two vowels on one letter"
    return None


def marked_share(lines):
    """Share of Arabic letters carrying at least one mark."""
    marks = [m for l in lines for c, m in clusters(l) if LETTERS.match(c)]
    return sum(bool(m) for m in marks) / len(marks) if marks else 0


def targets(text):
    """{line index: line} of the Arabic to vocalise."""
    lines = text.split(ORIGINAL)[0].split("\n")
    callout, plain, inside, fence, front = {}, {}, False, False, lines[:1] == ["---"]
    for i, line in enumerate(lines):
        if front:
            front = not (i and line == "---")
            continue
        if line.startswith("```"):
            fence = not fence
        if line.startswith("> [!"):
            inside = line.startswith("> [!arabic]")
        elif not line.startswith(">"):
            inside = False
        if fence or not LETTERS.search(line):
            continue
        plain[i] = line
        if inside:
            callout[i] = line
    return callout or plain


def done(text):
    return re.search(r"\A---\n(?:(?!---\n).*\n)*?tashkeel:", text) is not None or ORIGINAL in text


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").add_argument("paths", nargs="+", type=Path)
    p = sub.add_parser("apply")
    p.add_argument("json", type=Path)
    p.add_argument("--model", required=True)
    p.add_argument("--in-place", action="store_true")
    a = ap.parse_args()

    if a.cmd == "list":
        out = {}
        for path in a.paths:
            files = sorted(f for f in path.rglob("*") if f.suffix in (".md", ".txt")) if path.is_dir() else [path]
            for f in files:
                text = f.read_text(encoding="utf-8")
                found = {} if done(text) or f.stem.endswith("(tashkeel)") else targets(text)
                if found:
                    out[str(f.resolve())] = {str(i + 1): l for i, l in found.items()}
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0

    bad = 0
    for name, entry in json.loads(a.json.read_text(encoding="utf-8")).items():
        f = Path(name)
        text = f.read_text(encoding="utf-8")
        old = targets(text)
        new = {int(n) - 1: l for n, l in entry["lines"].items()}
        faults = []
        if done(text):
            faults.append("already vocalised")
        if a.in_place and f.suffix != ".md":
            faults.append("--in-place is for Markdown only")
        if set(new) != set(old):
            faults.append(f"expected lines {[i + 1 for i in old]}")
        faults += [f"line {i + 1}: {why}" for i in old if i in new and (why := fault(old[i], new[i]))]
        if faults:
            bad += 1
            print(f"REFUSED {f.name}: " + "; ".join(faults))
            continue
        lines = text.split("\n")
        for i, l in new.items():
            lines[i] = l
        text = "\n".join(lines)
        stamp = f"tashkeel: added by {a.model}, {datetime.date.today()}, unreviewed"
        text = re.sub(r"\A---\n(.*?)\n---\n", lambda m: f"---\n{m.group(1)}\n{stamp}\n---\n", text, count=1, flags=re.S)
        if entry.get("notes"):
            text = text.rstrip() + "\n\n## Tashkeel notes\n\n" + "".join(f"- {n}\n" for n in entry["notes"])
        if a.in_place:
            kept = "".join(l + "\n" if l.startswith(">") else f"> {l}\n" for l in old.values())
            text = text.rstrip() + f"\n\n{ORIGINAL}\n{kept}"
            out = f
        else:
            out = f.with_name(f"{f.stem} (tashkeel){f.suffix}")
            if out.exists():
                bad += 1
                print(f"REFUSED {f.name}: {out.name} already exists")
                continue
        out.write_text(text, encoding="utf-8")
        print(f"OK {out.name}: marked letters {marked_share(old.values()):.0%} -> {marked_share(new.values()):.0%}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
