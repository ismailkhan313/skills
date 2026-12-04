#!/usr/bin/env python3
"""Course/lesson log for ilm-vault: writes '99 Meta/Lesson Note Log.md' (state in '99 Meta/lesson-log.json').

  log.py refresh                          rebuild the markdown from the vault + state
  log.py method "<course path>" "<text>"  set a course's method/status text (path as under '03 Islamic Studies/...')
  log.py record "<course path>" N "<note.md>" "<transcript>" ...
        runs coverage against the read ledger and records lesson N (words, ratio, coverage, date)
"""
import sys, os, json, re, glob, datetime
sys.path.insert(0, os.path.dirname(__file__))
from read_chunk import chunks, LEDGER
V = os.path.expanduser("~/Workspace/ilm-vault")
TR = V + "/98 Sources/Transcripts"
ST = V + "/99 Meta/lesson-log.json"
OUT = V + "/99 Meta/Lesson Note Log.md"
SUB = {"raw", "final", "sums", "Concatenated_Lessons"}
def wc(p):
    try: return len(open(p, encoding="utf-8", errors="ignore").read().split())
    except Exception: return 0
def load():
    return json.load(open(ST)) if os.path.exists(ST) else {}
def save(s): json.dump(s, open(ST, "w"), indent=1, ensure_ascii=False, sort_keys=True)
def courses():
    out = {}
    for r, d, f in os.walk(TR):
        if any(x.endswith((".txt", ".md")) for x in f):
            rel = os.path.relpath(r, TR).split("/")
            while rel and rel[-1] in SUB: rel.pop()
            out.setdefault("/".join(rel), []).append(r)
    return out
def coverage(files):
    seen = {}
    if os.path.exists(LEDGER):
        for l in open(LEDGER):
            p, m, n, tot, _ = l.rstrip("\n").split("\t"); seen.setdefault((p, m), set()).add(int(n))
    full = True
    for f in files:
        f = os.path.abspath(f); c = chunks(f)
        got = seen.get((f, f"{os.path.getmtime(f):.0f}"), set())
        full &= all(i in got for i in range(1, len(c) + 1))
    return full
def refresh():
    st = load(); rows = []; det = []
    for c, dirs in sorted(courses().items()):
        tw = sum(wc(os.path.join(r, x)) for d in dirs for r, _, fs in os.walk(d) for x in fs if x.endswith((".txt", ".md")))
        nd = V + "/" + c
        nf = [p for p in glob.glob(nd + "/**/*.md", recursive=True)
              if not re.match(r"00", os.path.basename(p)) and "/old" not in p.replace(nd, "") and "/attachments" not in p]
        nw = sum(wc(p) for p in nf)
        oc = ""
        for p in glob.glob(nd + "/00*Outline*.md"):
            m = re.search(r"^completion_date:\s*(\S+)", open(p, encoding="utf-8").read(), re.M)
            oc = m.group(1) if m else "open"
        e = st.get(c, {})
        meth = e.get("method", "legacy, not verified" if nf else "no notes yet")
        rows.append((c, len(nf), tw, nw, oc, meth))
        if e.get("lessons"):
            det.append((c, e["lessons"]))
    L = ["---", "type: index", f"updated: {datetime.date.today()}", "---",
         "Log of every course, its lesson notes and how they were extracted. Rebuilt by `log.py refresh`; "
         "**Method** is set per course and per lesson by the transcript-to-lesson-note skill. `full` means every chunk of the "
         "transcript was read through the chunk reader and `coverage.py` passed; `legacy` notes predate that check and are not verified. "
         "Word counts include only lesson notes (not outline/terms). The ratio is a flag, not a target.", "",
         "## Courses", "", "| Course | Lesson notes | Transcript words | Note words | Ratio | Completed | Method |", "|---|---|---|---|---|---|---|"]
    for c, n, tw, nw, oc, meth in rows:
        L.append(f"| {c} | {n} | {tw} | {nw} | {100*nw/max(tw,1):.0f}% | {oc or '-'} | {meth} |")
    for c, ls in det:
        L += ["", f"## {c}", "", "| Lesson | Note | Transcript words | Note words | Ratio | Coverage | Date |", "|---|---|---|---|---|---|---|"]
        for k in sorted(ls, key=int):
            x = ls[k]; L.append(f"| {k} | [[{x['note']}]] | {x['tw']} | {x['nw']} | {100*x['nw']/max(x['tw'],1):.0f}% | {x['cov']} | {x['date']} |")
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote", OUT, f"({len(rows)} courses)")
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "refresh": refresh()
    elif a[0] == "method":
        st = load(); st.setdefault(a[1], {})["method"] = a[2]; save(st); refresh()
    elif a[0] == "record":
        c, n, note, files = a[1], a[2], a[3], a[4:]
        st = load(); e = st.setdefault(c, {}); l = e.setdefault("lessons", {})
        l[n] = {"note": os.path.splitext(os.path.basename(note))[0], "tw": sum(wc(f) for f in files), "nw": wc(note),
                "cov": "full" if coverage(files) else "INCOMPLETE", "date": str(datetime.date.today())}
        save(st); refresh(); print(n, l[n])
