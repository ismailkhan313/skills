#!/usr/bin/env python3
"""File a poet's poems (scraped to JSON) into ilm-vault, one note per poem.

Never overwrites a note. Input JSON:
  {"poet": "...", "source": "aldiwan.net", "poet_url": "...", "poet_tag": "abu-madyan",
   "tags": ["islam/sufism"], "retrieved": "YYYY-MM-DD",
   "poems": [{"url": "...", "title_ar": "...", "lines": [["sadr", "ajz"], ["single line"]],
              "meter": "", "rhyme": "", "category": ""}]}
titles.json: {"<poem url>": "English Title"}

  file_poems.py poems.json --vault DIR --titles titles.json          write
  file_poems.py poems.json --vault DIR --pending                     list poems needing a title
  file_poems.py poems.json --vault DIR --check                       verify every line is on file
"""
import argparse, json, re, sys, unicodedata
from pathlib import Path

POETRY = "03 Islamic Studies/Poetry"
MARKS = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭـ]")


def norm(s):
    """Reduce Arabic to bare letters, so two vowellings of one line compare equal."""
    s = MARKS.sub("", s)
    s = s.translate(str.maketrans("أإآٱىة", "ااااي" + "ه"))
    return "".join(c for c in s if "ء" <= c <= "ي")


def render(line):
    return " … ".join(p.strip() for p in line if p.strip())


def key_of(lines):
    """A poem's text in comparable form."""
    return tuple(unicodedata.normalize("NFC", render(l)) for l in lines)


def body_lines(text):
    """Numbered verse lines inside a note's callouts."""
    # NFC, so that the same marks stored in another order still compare equal.
    text = unicodedata.normalize("NFC", text)
    # A vocalised note keeps the site's own text in a last callout; compare against that.
    text = text.split("> [!quote]- Text as given by the source")[-1]
    return [m.group(1).strip() for m in re.finditer(r"^> \d+\. (.*)$", text, re.M)]


def existing(vault, poet, source):
    """Notes already holding this poet's poems: (path, normalised first hemistich, from this source)."""
    root = vault / POETRY
    paths = list((root / poet).glob("*.md")) + list((root / poet).glob("*/Versions/*.md"))
    out = []
    for p in paths:
        text = p.read_text(encoding="utf-8")
        verses = body_lines(text)
        if verses:
            same = re.search(rf"^source: {re.escape(source)}\s*$", text, re.M) is not None
            out.append((p, norm(verses[0].split("…")[0]), same))
    return out


def note(data, poem, title, hemi):
    full = f"{title} ({hemi})"
    meta = [("created", data["retrieved"]), ("type", "poem"), ("poet", data["poet"]),
            ("title", json.dumps(full, ensure_ascii=False))]
    for key in ("meter", "rhyme"):
        if poem.get(key):
            meta.append((key, json.dumps(poem[key], ensure_ascii=False)))
    meta += [("verses", len(poem["lines"])), ("source", data["source"]), ("url", poem["url"]),
             ("retrieved", data["retrieved"])]
    if poem.get("category"):
        meta.append(("category", json.dumps(poem["category"], ensure_ascii=False)))
    tags = ["islam/poetry", *data.get("tags", []), f"personalities/{data['poet_tag']}"]
    out = ["---", *[f"{k}: {v}" for k, v in meta], "tags:", *[f"  - {t}" for t in tags], "---", "",
           f"# {full}", "",
           f"Text as given on [{data['source']}]({poem['url']}), retrieved {data['retrieved']}.", "",
           "> [!arabic]"]
    out += [f"> {i}. {render(l)}" for i, l in enumerate(poem["lines"], 1)]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("--vault", required=True, type=Path)
    ap.add_argument("--titles")
    ap.add_argument("--pending", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    data = json.loads(Path(a.json).read_text(encoding="utf-8"))
    poet, source = data["poet"], data["source"]
    titles = json.loads(Path(a.titles).read_text(encoding="utf-8")) if a.titles else {}
    have = existing(a.vault, poet, source)

    empty = [p["url"] for p in data["poems"] if not p.get("lines")]
    if empty:
        print(f"NO TEXT ({len(empty)}), not filed:", *empty, sep="\n  ")
    poems = [p for p in data["poems"] if p.get("lines")]

    if a.check:
        filed = {tuple(body_lines(p.read_text(encoding="utf-8"))) for p, _, _ in existing(a.vault, poet, source)}
        missing = [p["url"] for p in poems if key_of(p["lines"]) not in filed]
        print(f"{len(poems) - len(missing)}/{len(poems)} poems on file line for line")
        if missing:
            print("Not on file exactly (an older note with different text counts here):", *missing, sep="\n  ")
        return 1 if missing or empty else 0

    written = skipped = 0
    for poem in poems:
        first = poem["lines"][0][0].strip()
        key = norm(first)
        matches = [(p, same) for p, k, same in have if k == key]
        same_source = [p for p, same in matches if same]
        # Two poems can open alike; only an identical text counts as the same poem.
        text = key_of(poem["lines"])
        twin = [p for p in same_source if tuple(body_lines(p.read_text(encoding="utf-8"))) == text]
        if twin:
            skipped += 1
            if not a.pending:
                print(f"SKIP already filed: {twin[0].name}")
            continue
        if a.pending:
            print(json.dumps({"url": poem["url"], "opening": render(poem["lines"][0]),
                              "already": matches[0][0].stem if matches else None}, ensure_ascii=False))
            continue
        others = [p for p, same in matches if not same]
        hemi = re.sub(r'[\\/:*?"<>|#^\[\]()«»]', "", first).strip(" .،؛")
        hemi = " ".join(MARKS.sub("", hemi).split())[:80]
        if others:
            # Same poem from another source: keep their note, file this text as a second witness.
            title = others[0].stem.rsplit(" (", 1)[0]
            path = a.vault / POETRY / poet / title / "Versions" / f"{title} - Text ({source}).md"
        else:
            title = titles.get(poem["url"])
            if not title:
                print(f"NO TITLE, not filed: {poem['url']}")
                continue
            title = re.sub(r'[\\/:*?"<>|#^\[\]()]', "", title).strip()
            path = a.vault / POETRY / poet / f"{title} ({hemi}).md"
        n = 2
        stem = path.stem
        while path.exists():
            path = path.with_name(f"{stem} {n}.md")
            n += 1
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(note(data, poem, title, hemi), encoding="utf-8")
        have.append((path, key, True))
        written += 1
        print(("WITNESS " if others else "WROTE ") + str(path.relative_to(a.vault)))
    print(f"-- written {written}, already filed {skipped}, of {len(poems)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
