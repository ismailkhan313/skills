#!/usr/bin/env python3
"""Prepare, split and verify text copied out of a PDF.

  prep.py clip RAW                  save the clipboard (pbpaste) to RAW, byte for byte, and report size
  prep.py clean RAW WORKDIR         mechanical clean-up of RAW -> WORKDIR/mech.md, then split into
                                    WORKDIR/chunks/in_001.md ...  (~CHUNK_WORDS words, on paragraph breaks)
  prep.py verify WORKDIR [TOL]     compare each in_NNN.md with the agent's out_NNN.md (word counts, giant lines); TOL is a fraction, default 0.04
  prep.py long WORKDIR N            print chunk N's paragraphs over 350 words with numbered sentences
  prep.py breaks WORKDIR N JSON     apply {paragraph: [sentence numbers that start a new paragraph]} to out_N (text unchanged, else refuses)
  prep.py assemble WORKDIR OUT [TOL]  join out_001... into OUT (a chunk ending mid-sentence is joined to the next with a space); refuses if any chunk is missing or fails verify
The mechanical pass only fixes layout: ligatures, soft hyphens, control characters, odd spaces, line-end
hyphenation, hard-wrapped lines, repeated running headers and bare page numbers, blank-line runs.
"""
import sys, os, re, subprocess, unicodedata, collections, glob

CHUNK_WORDS = 3500
LIG = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st", "­": "", "​": "",
       "﻿": "", " ": " ", " ": " ", " ": " ", " ": " ", " ": " ", " ": " ",
       "\f": "\n\n", "\r\n": "\n", "\r": "\n", " ": "\n", " ": "\n\n"}


def words(t):
    return len(t.split())


def clip(raw):
    data = subprocess.run(["pbpaste"], capture_output=True).stdout
    if not data.strip():
        sys.exit("clipboard is empty")
    open(raw, "wb").write(data)
    t = data.decode("utf-8", errors="replace")
    print(f"saved {len(data)} bytes, {len(t.splitlines())} lines, {words(t)} words to {raw}")


WORK = "."


def mech(t):
    t = unicodedata.normalize("NFC", t)
    for k, v in LIG.items():
        t = t.replace(k, v)
    t = re.sub(r"[\x00-\x08\x0b\x0e-\x1f]", "", t)
    t = re.sub(r"[ \t]+\n", "\n", t)
    lines = t.split("\n")
    # repeated running headers/footers: short heading-like lines (<= 8 words, no sentence punctuation) that recur
    key = lambda s: re.sub(r"\d+", "#", s.strip().lower())
    def candidate(l):
        s = l.strip()
        return 6 <= len(s) <= 70 and len(s.split()) <= 8 and not s.endswith((".", ",", ";", ":", "!", "?", "،", "؟")) \
            and re.search(r"[A-Za-z\u0600-\u06ff]", s) and not re.match(r"^(chapter|part|book|section|باب|فصل|كتاب)\b", s, re.I)
    cnt = collections.Counter(key(l) for l in lines if candidate(l))
    need = max(5, len(lines) // 400)
    running = {k for k, c in cnt.items() if c >= need}
    out, dropped, log = [], 0, collections.Counter()
    for l in lines:
        s = l.strip()
        if s and ((candidate(l) and key(l) in running) or re.fullmatch(r"[-–—\[\(]?\s*\d{1,4}\s*[-–—\]\)]?", s) or re.fullmatch(r"(page|p\.|ص)\s*\d+", s, re.I)):
            dropped += 1; log[key(l)] += 1
            continue
        out.append(l.rstrip())
    open(os.path.join(WORK, "dropped.txt"), "w").write("".join(f"{c:5d}  {k}\n" for k, c in log.most_common()))
    t = "\n".join(out)
    t = re.sub(r"(\w)-\n(?=[a-z؀-ۿ])", r"\1", t)          # line-end hyphenation
    paras = re.split(r"\n\s*\n", t)
    res = []
    for p in paras:
        ls = [x.strip() for x in p.split("\n") if x.strip()]
        if not ls:
            continue
        # keep short-line blocks (headings, verse, lists) as they are; rewrap hard-wrapped prose
        avg = sum(map(len, ls)) / len(ls)
        listy = sum(bool(re.match(r"^([-•*]|\d+[.)])\s", x)) for x in ls) >= max(2, len(ls) // 2)
        if len(ls) > 1 and avg > 45 and not listy:
            res.append(" ".join(ls))
        else:
            res.append("\n".join(ls))
    t = "\n\n".join(res)
    t = re.sub(r"[ \t]{2,}", " ", t)
    return t.strip() + "\n", dropped, len(running)


def split(t, work):
    os.makedirs(os.path.join(work, "chunks"), exist_ok=True)
    for f in glob.glob(os.path.join(work, "chunks", "*")):
        os.remove(f)
    paras, chunks, cur, n = t.split("\n\n"), [], [], 0
    for p in paras:
        w = words(p)
        if cur and n + w > CHUNK_WORDS:
            chunks.append("\n\n".join(cur) + "\n"); cur, n = [], 0
        cur.append(p); n += w
    if cur:
        chunks.append("\n\n".join(cur) + "\n")
    for i, c in enumerate(chunks, 1):
        open(os.path.join(work, "chunks", f"in_{i:03d}.md"), "w").write(c)
    return len(chunks)


def pairs(work):
    ins = sorted(glob.glob(os.path.join(work, "chunks", "in_*.md")))
    return [(i, i.replace("in_", "out_")) for i in ins]


def verify(work, quiet=False, tol=0.04):
    bad = 0
    for i, o in pairs(work):
        name = os.path.basename(o)
        if not os.path.exists(o):
            print(f"MISSING {name}"); bad += 1; continue
        a, b = open(i).read(), open(o).read()
        wa, wb = words(a), words(b)
        r = wb / max(wa, 1)
        flag = "" if 1 - tol <= r <= 1 + tol else "  <-- word count off: text added or dropped?"
        if flag:
            bad += 1
        if flag or not quiet:
            print(f"{'CHECK  ' if flag else 'OK     '}{name}: {wa} -> {wb} words ({100*r:.1f}%){flag}")
    print("VERIFY: ALL OK" if not bad else f"VERIFY: {bad} chunk(s) need attention")
    return bad == 0


LONG = 350
SENT = re.compile(r"(?<=[.!?])(?:['\"\u201d\u2019)\]]|</sup>)*\s+(?=['\"\u201c\u2018\[<A-Z])")


def sentences(par):
    out, i = [], 0
    for m in SENT.finditer(par):
        out.append(par[i:m.end()].strip()); i = m.end()
    out.append(par[i:].strip())
    return [s for s in out if s]


def show_long(work, n):
    t = open(os.path.join(work, "chunks", f"out_{n:03d}.md")).read()
    for pi, par in enumerate(re.split(r"\n\s*\n", t.strip())):
        if words(par) > LONG and not par.startswith("#"):
            ss = sentences(par)
            print(f"=== paragraph {pi}: {words(par)} words, {len(ss)} sentences")
            for si, s in enumerate(ss):
                print(f"[{si}] {s}")


def apply_breaks(work, n, spec):
    """spec: {paragraph_index: [sentence indices that start a new paragraph]}; text itself is never changed"""
    import json
    f = os.path.join(work, "chunks", f"out_{n:03d}.md")
    t = open(f).read(); br = {int(k): set(v) for k, v in json.load(open(spec)).items()}
    out = []
    for pi, par in enumerate(re.split(r"\n\s*\n", t.strip())):
        if pi in br and not par.startswith("#"):
            ss, cur = sentences(par), []
            for si, s in enumerate(ss):
                if si in br[pi] and cur:
                    out.append(" ".join(cur)); cur = []
                cur.append(s)
            out.append(" ".join(cur))
        else:
            out.append(par)
    new = "\n\n".join(out) + "\n"
    if t.split() != new.split():
        sys.exit("refusing: the text would change")
    open(os.path.join(work, "chunks", f"pre_{n:03d}.md"), "w").write(t)
    open(f, "w").write(new)
    print(f"chunk {n}: {len(re.split(chr(10)+chr(10), t.strip()))} -> {len(out)} paragraphs, text unchanged")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "clip":
        clip(sys.argv[2])
    elif cmd == "clean":
        raw, work = sys.argv[2], sys.argv[3]
        os.makedirs(work, exist_ok=True)
        global WORK; WORK = work
        t, dropped, nrun = mech(open(raw, encoding="utf-8", errors="replace").read())
        open(os.path.join(work, "mech.md"), "w").write(t)
        n = split(t, work)
        print(f"raw {words(open(raw, encoding='utf-8', errors='replace').read())} words -> mechanical {words(t)} words; "
              f"dropped {dropped} running-header/page-number lines ({nrun} patterns, listed in dropped.txt); {n} chunks in {work}/chunks")
        print("Read dropped.txt before going on: every line removed is counted there.")
    elif cmd == "long":
        show_long(sys.argv[2], int(sys.argv[3]))
    elif cmd == "breaks":
        apply_breaks(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    elif cmd == "verify":
        sys.exit(0 if verify(sys.argv[2], tol=float(sys.argv[3]) if len(sys.argv) > 3 else 0.04) else 1)
    elif cmd == "assemble":
        work, out = sys.argv[2], sys.argv[3]
        if not verify(work, quiet=True, tol=float(sys.argv[4]) if len(sys.argv) > 4 else 0.04):
            sys.exit("not assembling until every chunk is OK")
        if os.path.exists(out):
            sys.exit(f"{out} exists; choose a new name")
        body = ""
        for _, o in pairs(work):
            part = open(o).read().strip()
            if body:
                glue = " " if (not re.search(r"[.!?:;\"'”’)\]>]\s*$", body) and not part.startswith(("#", "<", "-", "*"))) else "\n\n"
                body += glue
            body += part
        body += "\n"
        open(out, "w").write(body)
        print(f"wrote {out}: {words(body)} words")
    else:
        sys.exit(__doc__)


main()
