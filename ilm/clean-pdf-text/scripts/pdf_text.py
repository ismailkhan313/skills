#!/usr/bin/env python3
"""Extract a PDF's text layer in true reading order, from word coordinates (no page images).

  uv run --with pymupdf python pdf_text.py PDF OUT.txt [PAGE_TO_PRINT] [--two-col-pages=88-91]

Why: an OCR'd PDF often stores a page's text blocks out of order (a page's bottom block first, its
top block last, headings displaced). The stored order is NOT reading order; the coordinates are.
Method per page: take every word with its box, group words into lines by vertical position (so
fragments of one damaged line join up), sort lines top to bottom and words left to right, then mark
paragraph starts from the layout: a first-line indent (x0 well right of the left margin), or a
previous full line that stopped well short of the right margin. Pages follow in page order and are
joined with a single newline, so a paragraph that crosses a page break stays one paragraph.
Pages named in --two-col-pages (an index or bibliography in two columns) are read column by column, left first, one entry per line.
A blank line in OUT marks a paragraph start. Running headers and page numbers are left in for
prep.py clean to remove.
"""
import sys, statistics, pymupdf


def page_lines(p, tol=6.0, words=None):
    ws = sorted(words if words is not None else p.get_text("words"), key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    lines, cur, cy = [], [], None
    for w in ws:
        yc = (w[1] + w[3]) / 2
        if cur and abs(yc - cy) > tol:
            lines.append(cur); cur = []
        cy = yc if not cur else (cy * len(cur) + yc) / (len(cur) + 1)
        cur.append(w)
    if cur:
        lines.append(cur)
    out = []
    for l in lines:
        l = sorted(l, key=lambda w: w[0])
        out.append(dict(x0=l[0][0], x1=max(w[2] for w in l), t=" ".join(w[4] for w in l), n=len(l)))
    return out


def page_text(lines):
    full = [l for l in lines if l["n"] >= 6]
    if len(full) < 4:
        return "\n".join(l["t"] for l in lines)
    left = statistics.median(l["x0"] for l in full)
    right = statistics.median(l["x1"] for l in full)
    res = []
    for i, l in enumerate(lines):
        indent = l["x0"] > left + 8 and l["n"] >= 3
        prev = lines[i - 1] if i else None
        ends = prev is not None and prev["t"].rstrip().endswith((".", "!", "?", "'", '"', "\u201d", "\u2019", ")", "]", ".'", ".\""))
        prev_short = prev is not None and prev["x1"] < right - 40 and (prev["n"] >= 3 or ends)
        res.append(("\n" if i and (indent or prev_short) else "") + l["t"])
    return "\n".join(res)


def two_col_text(p):
    """Two-column page (index, bibliography): left column top to bottom, then right column; one entry per line."""
    ws = [w for w in p.get_text("words")]
    mid = p.rect.width / 2
    cols = [[w for w in ws if (w[0] + w[2]) / 2 < mid], [w for w in ws if (w[0] + w[2]) / 2 >= mid]]
    return "\n".join("\n".join(l["t"] for l in page_lines(p, words=c)) for c in cols if c)


def page_range(spec):
    pages = set()
    for part in (spec or "").split(","):
        if "-" in part:
            a, b = part.split("-"); pages.update(range(int(a), int(b) + 1))
        elif part.strip():
            pages.add(int(part))
    return pages


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    two_col = page_range(opts.get("two-col-pages"))
    d = pymupdf.open(args[0])
    show = int(args[2]) if len(args) > 2 else 0
    pages = []
    for pn, p in enumerate(d, 1):
        t = two_col_text(p) if pn in two_col else page_text(page_lines(p)); pages.append(t)
        if pn == show:
            print(t)
    open(args[1], "w", encoding="utf-8").write("\n".join(pages))
    print(f"{len(pages)} pages, {sum(len(t.split()) for t in pages)} words", file=sys.stderr)
