#!/usr/bin/env python3
"""Check each stage's output of arabic-poem-interlinear against the source poem.

  check.py source <poem.md>                      list the verses and words the source holds; flag lines starting with Arabic
  check.py parse  <poem.md> <parse.json>         stage 1: every word of every verse parsed, in order
  check.py gloss  <parse.json> <gloss.json>      stage 2: every candidate term resolved (insider or compendium source), every verse read
  check.py draft  <parse.json> <translation.md>  stage 3: Literal translation, Word by word (every verse with its rows and Literal line), Open questions

Exit code 0 = complete; 1 = gaps (listed); 2 = usage or unreadable input.
"""
import json
import re
import sys

HARAKAT = re.compile(r"[ً-ٰٟـ]")  # tashkil, superscript alif, tatweel
VERSE = re.compile(r"^>\s*(\d+)\.\s+(.+?)\s*$")
SEP = " … "

WORD_FIELDS = ["i", "hemistich", "surface", "vocalized", "pos", "irab", "gloss", "lexical_source"]
TERM_FIELDS = ["verse", "words", "outward", "technical", "fits_context"]


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def norm(s):
    return HARAKAT.sub("", s).strip()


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


def read_source(path):
    verses = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            # poet-to-vault keeps the unvocalised site text below this line; it is not a second poem.
            if line.startswith("> [!quote]- Text as given by the source"):
                break
            m = VERSE.match(line.rstrip("\n"))
            if not m:
                continue
            n, text = int(m.group(1)), m.group(2)
            if SEP not in text:
                die(f"verse {n}: no ' … ' between the hemistichs")
            sadr, ajuz = text.split(SEP, 1)
            verses.append({"n": n, "sadr": sadr.split(), "ajuz": ajuz.split()})
    if not verses:
        die(f"{path}: no verses found (expected '> 1. sadr … ajuz' lines)")
    return verses


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        die(f"{path}: {e}")


def check_parse(source, parse):
    gaps = []
    by_n = {v.get("n"): v for v in parse.get("verses", [])}
    for sv in source:
        n = sv["n"]
        pv = by_n.get(n)
        if pv is None:
            gaps.append(f"verse {n}: missing")
            continue
        expected = [("sadr", w) for w in sv["sadr"]] + [("ajuz", w) for w in sv["ajuz"]]
        words = pv.get("words", [])
        got = [(w.get("hemistich"), w.get("surface", "")) for w in words]
        if [(h, norm(s)) for h, s in got] != [(h, norm(s)) for h, s in expected]:
            gaps.append(f"verse {n}: words differ from source\n    source: {[s for _, s in expected]}\n    parse:  {[s for _, s in got]}")
        for w in words:
            missing = [k for k in WORD_FIELDS if w.get(k) in (None, "", [])]
            if missing:
                gaps.append(f"verse {n} word {w.get('i')} {w.get('surface')}: missing {missing}")
        if not pv.get("syntax"):
            gaps.append(f"verse {n}: no 'syntax' note")
    extra = set(by_n) - {v["n"] for v in source}
    if extra:
        gaps.append(f"verses in parse but not in source: {sorted(extra)}")
    return gaps


def check_gloss(parse, gloss):
    gaps = []
    words = {(v["n"], w["i"]): w for v in parse["verses"] for w in v["words"]}
    candidates = {k for k, w in words.items() if w.get("candidate_term")}
    covered = set()
    for t in gloss.get("terms", []):
        missing = [k for k in TERM_FIELDS if t.get(k) in (None, "", [])]
        if missing:
            gaps.append(f"term {t.get('outward')}: missing {missing}")
        if not t.get("citations") and t.get("status") != "uncited":
            gaps.append(f"term {t.get('outward')} (verse {t.get('verse')}): no citations and not marked status 'uncited'")
        stance = t.get("stance", [])
        if len(stance) != len(t.get("citations", [])):
            gaps.append(f"term {t.get('outward')} (verse {t.get('verse')}): one 'stance' per citation needed")
        elif t.get("citations") and not ({"insider", "compendium"} & set(stance)):
            gaps.append(f"term {t.get('outward')} (verse {t.get('verse')}): defined only by critics; needs an insider or compendium source")
        for i in t.get("words", []):
            key = (t.get("verse"), i)
            if key not in words:
                gaps.append(f"term {t.get('outward')}: verse {key[0]} has no word {i}")
            covered.add(key)
    for key in sorted(candidates - covered):
        gaps.append(f"verse {key[0]} word {key[1]} {words[key]['surface']}: candidate term with no gloss entry")
    read = {r.get("verse") for r in gloss.get("verse_readings", []) if r.get("reading")}
    for v in parse["verses"]:
        if v["n"] not in read:
            gaps.append(f"verse {v['n']}: no verse_readings entry")
    return gaps


def check_draft(parse, text):
    gaps = []
    m = re.search(r"^## Literal translation\s*$(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    if not m:
        gaps.append("no '## Literal translation' section")
    else:
        numbered = {int(x) for x in re.findall(r"^(\d+)\.\s+\S", m.group(1), flags=re.M)}
        for v in parse["verses"]:
            if v["n"] not in numbered:
                gaps.append(f"Literal translation: no line {v['n']}.")
    if not re.search(r"^## Open questions\s*$", text, flags=re.M):
        gaps.append("no '## Open questions' section")
    study = re.search(r"^## Word by word\s*$(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    sections = re.split(r"^### Verse (\d+)\s*$", study.group(1) if study else "", flags=re.M)
    found = {int(sections[i]): sections[i + 1] for i in range(1, len(sections) - 1, 2)}
    for v in parse["verses"]:
        n = v["n"]
        body = found.get(n)
        if body is None:
            gaps.append(f"verse {n}: no '### Verse {n}' section under '## Word by word'")
            continue
        rows = [l for l in body.splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]
        if len(rows) != len(v["words"]):
            gaps.append(f"verse {n}: {len(rows)} word rows, parse has {len(v['words'])} words")
        if not re.search(r"^\*\*Literal:\*\*\s*\S", body, flags=re.M):
            gaps.append(f"verse {n}: no '**Literal:**' line")
    return gaps


def main(argv):
    if len(argv) < 3 or argv[1] not in {"source", "parse", "gloss", "draft"}:
        print(__doc__)
        return 2
    mode = argv[1]
    if mode == "source":
        for v in read_source(argv[2]):
            print(f"verse {v['n']}: sadr {len(v['sadr'])} words, ajuz {len(v['ajuz'])} words")
        with open(argv[2], encoding="utf-8") as f:
            gaps = rtl_lines(f.read(), "source")
        for g in gaps:
            print(g)
        return 0 if not gaps else 1
    if len(argv) != 4:
        print(__doc__)
        return 2
    if mode == "parse":
        gaps = check_parse(read_source(argv[2]), load_json(argv[3]))
    elif mode == "gloss":
        gaps = check_gloss(load_json(argv[2]), load_json(argv[3]))
    else:
        with open(argv[3], encoding="utf-8") as f:
            text = f.read()
            gaps = check_draft(load_json(argv[2]), text) + rtl_lines(text, "translation note")
    for g in gaps:
        print(g)
    print("COMPLETE" if not gaps else f"{len(gaps)} gap(s)")
    return 0 if not gaps else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
