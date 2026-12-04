#!/usr/bin/env python3
"""coverage.py NOTE.md TRANSCRIPT.txt [TRANSCRIPT2.txt ...]
Checks that every chunk of every transcript was served by read_chunk.py, and prints word counts."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from read_chunk import chunks, LEDGER
note, files = sys.argv[1], [os.path.abspath(f) for f in sys.argv[2:]]
seen = {}
if os.path.exists(LEDGER):
    for l in open(LEDGER):
        p, m, n, tot, _ = l.rstrip("\n").split("\t")
        seen.setdefault((p, m), set()).add(int(n))
ok, tw = True, 0
for f in files:
    c = chunks(f); tw += sum(len(x.split()) for x in c)
    got = seen.get((f, f"{os.path.getmtime(f):.0f}"), set())
    miss = [i for i in range(1, len(c)+1) if i not in got]
    print(("OK      " if not miss else "MISSING ") + os.path.basename(f)[:60] + ("" if not miss else f"  chunks not read: {miss}"))
    ok &= not miss
nw = len(open(note, encoding="utf-8").read().split()) if os.path.exists(note) else 0
print(f"transcript words {tw}, note words {nw}, ratio {100*nw/max(tw,1):.0f}%")
print("COVERAGE: FULL" if ok else "COVERAGE: INCOMPLETE - lesson not done")
sys.exit(0 if ok else 1)
