#!/usr/bin/env python3
"""Map, read and check a book (.txt / .md) chapter by chapter.

  book.py map FILE [--chapter-level N] [--pattern REGEX]   structure: every chapter and its section headings, with words
  book.py read FILE CH                   chapter CH: chunk count and its section list
  book.py read FILE CH N                 print chunk N (1-based) of chapter CH, and log it
  book.py check FILE CH NOTE             coverage of chapter CH by NOTE: chunks read, section headings present, word ratio

Headings are detected from Markdown '#' lines; in plain text from lines such as 'CHAPTER ONE', 'Part 2',
'1. Title', short ALL-CAPS lines, and Arabic 'باب / كتاب / فصل / مقدمة'. The chapter level is the shallowest
heading level used at least twice (override with --chapter-level, or give --pattern REGEX to say which lines are chapter headings; pass the same options to read and check). Text before the first chapter is chapter 0
(front matter). Always check the map by eye before relying on it.
"""
import sys, os, re, time, argparse

CH = 8000
LEDGER = os.path.expanduser("~/.claude/book-read-ledger.tsv")
KW1 = r"(part|book|volume|juz|كتاب|جزء)"
KW2 = (r"(chapter|section|lesson|lecture|stage|station|introduction|preface|foreword|prologue|epilogue|afterword|"
       r"conclusion|appendix|translator'?s? (note|introduction|preface)|author'?s? (note|introduction|preface|prologue)|"
       r"acknowledg\w+|باب|فصل|مقدمة|خاتمة|مسألة|تنبيه)")
PAGE = re.compile(r"^\s*(\[?\s*(page|p\.?|ص|\{\{?\d+\}?\})\b.*|<!--\s*page.*-->|-{2,}\s*page.*|\[\d+\])\s*$", re.I)


def load(path):
    return open(path, encoding="utf-8", errors="replace").read().splitlines()


def headings(lines, pattern=None):
    """-> list of (line_index, level, title)"""
    if pattern:
        rx = re.compile(pattern)
        return [(i, 1, l.strip()) for i, l in enumerate(lines) if rx.search(l) and len(l) <= 200]
    md = [(i, len(m.group(1)), m.group(2).strip(" #*")) for i, l in enumerate(lines)
          if (m := re.match(r"^(#{1,6})\s+(.+?)\s*$", l))]
    if len(md) >= 2:
        return md
    out = []
    for i, l in enumerate(lines):
        s = l.strip()
        if not s or len(s) > 90 or PAGE.match(s):
            continue
        blank_around = (i == 0 or not lines[i - 1].strip()) and (i + 1 >= len(lines) or not lines[i + 1].strip())
        arabic_kw = re.match(r"^(كتاب|باب|فصل|مقدمة|خاتمة)(\s|$)", s) and len(s) <= 60
        if not (blank_around or arabic_kw):
            continue
        if re.match(rf"^{KW1}\b[\s\d.:IVXLC\w-]*", s, re.I) and re.match(rf"^{KW1}\b", s, re.I) and len(s.split()) <= 10:
            out.append((i, 1, s))
        elif re.match(rf"^{KW2}\b", s, re.I):
            out.append((i, 2, s))
        elif re.match(r"^(\d{1,3}|[IVXLC]{1,6})[.)]\s+\S", s) and len(s.split()) <= 12 and not s.endswith((".", ",", ";")):
            out.append((i, 2, s))
        elif s.isupper() and 1 <= len(s.split()) <= 10 and re.search(r"[A-Z]{5}", s) and not re.search(r"\d{3}", s):
            out.append((i, 3, s))
    return out


def structure(lines, chapter_level=None, pattern=None):
    hs = headings(lines, pattern)
    if not hs:
        return [dict(n=0, title="(whole text, no headings found)", start=0, end=len(lines), sections=[])]
    if chapter_level is None:
        counts = {}
        for _, lv, _ in hs:
            counts[lv] = counts.get(lv, 0) + 1
        chapter_level = min((lv for lv, c in counts.items() if c >= 2), default=min(counts))
    chs, cur = [], None
    for i, lv, t in hs:
        if lv <= chapter_level:
            cur = dict(n=len(chs) + 1, title=t, start=i, sections=[])
            chs.append(cur)
        elif cur is not None:
            cur["sections"].append(dict(level=lv, title=t, start=i))
    first = chs[0]["start"] if chs else 0
    chs.insert(0, dict(n=0, title="(front matter before first chapter)", start=0, sections=[]))
    chs[0]["end"] = first
    for k in range(1, len(chs)):
        chs[k]["end"] = chs[k + 1]["start"] if k + 1 < len(chs) else len(lines)
    for c in chs:
        for k, s in enumerate(c["sections"]):
            s["end"] = c["sections"][k + 1]["start"] if k + 1 < len(c["sections"]) else c["end"]
    return [c for c in chs if c["n"] > 0 or c["end"] > c["start"] and any(x.strip() for x in lines[c["start"]:c["end"]])]


def words(lines, a, b):
    return sum(len(x.split()) for x in lines[a:b])


def chapter_text(lines, c):
    return "\n".join(lines[c["start"]:c["end"]]) + "\n"


def chunks(text):
    out, i = [], 0
    while i < len(text):
        j = min(i + CH, len(text))
        if j < len(text):
            k = text.rfind("\n", i + CH // 2, j)
            if k != -1:
                j = k + 1
        out.append(text[i:j]); i = j
    return out


def pick(chs, n):
    for c in chs:
        if c["n"] == n:
            return c
    sys.exit(f"no chapter {n}; chapters are {[c['n'] for c in chs]}")


def norm(s):
    return re.sub(r"[^\w]+", " ", s.lower()).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["map", "read", "check"])
    ap.add_argument("file"); ap.add_argument("args", nargs="*")
    ap.add_argument("--chapter-level", type=int)
    ap.add_argument("--pattern", help="regex: every matching line is a chapter heading (use when detection finds none or the wrong ones)")
    a = ap.parse_args()
    path = os.path.abspath(a.file); lines = load(path)
    chs = structure(lines, a.chapter_level, a.pattern)

    if a.cmd == "map":
        print(f"{os.path.basename(path)}: {len(lines)} lines, {words(lines, 0, len(lines))} words, {len([c for c in chs if c['n']])} chapters")
        for c in chs:
            print(f"\nCH {c['n']:>2}  {c['title']}   [line {c['start']+1}, {words(lines, c['start'], c['end'])} words, {len(chunks(chapter_text(lines, c)))} chunks]")
            for s in c["sections"]:
                print(f"      {'  ' * (s['level'] - 1)}- {s['title']}   [line {s['start']+1}, {words(lines, s['start'], s['end'])} w]")
        return

    c = pick(chs, int(a.args[0])); cs = chunks(chapter_text(lines, c))
    if a.cmd == "read":
        if len(a.args) == 1:
            print(f"CH {c['n']} {c['title']}: {len(cs)} chunks, {sum(map(len, cs))} chars")
            for s in c["sections"]:
                print(f"  {'  ' * (s['level'] - 1)}- {s['title']}")
            return
        n = int(a.args[1])
        if not 1 <= n <= len(cs):
            sys.exit(f"chunk {n} out of range 1..{len(cs)}")
        with open(LEDGER, "a") as f:
            f.write(f"{path}\t{os.path.getmtime(path):.0f}\t{c['n']}\t{n}\t{len(cs)}\t{int(time.time())}\n")
        print(f"[chapter {c['n']} chunk {n}/{len(cs)}{' - LAST CHUNK' if n == len(cs) else ''}]")
        print(cs[n - 1])
        return

    note = a.args[1]
    seen = set()
    if os.path.exists(LEDGER):
        for l in open(LEDGER):
            p, m, ch, n, tot, _ = l.rstrip("\n").split("\t")
            if p == path and m == f"{os.path.getmtime(path):.0f}" and int(ch) == c["n"]:
                seen.add(int(n))
    miss = [i for i in range(1, len(cs) + 1) if i not in seen]
    nt = open(note, encoding="utf-8").read() if os.path.exists(note) else ""
    heads = [norm(m.group(2)) for m in re.finditer(r"^(#{1,6})\s+(.+)$", nt, re.M)]
    gone = [s["title"] for s in c["sections"] if not any(norm(s["title"]) in h or h in norm(s["title"]) for h in heads if h)]
    cw, nw = words(lines, c["start"], c["end"]), len(nt.split())
    print(("OK      all chunks read" if not miss else f"MISSING chunks not read: {miss}"))
    print(("OK      every section heading has a note heading" if not gone else "MISSING section headings with no heading in the note: " + "; ".join(gone)))
    print(f"chapter words {cw}, note words {nw}, ratio {100 * nw / max(cw, 1):.0f}%")
    ok = not miss and not gone
    print("COVERAGE: FULL" if ok else "COVERAGE: INCOMPLETE - chapter not done")
    sys.exit(0 if ok else 1)


main()
