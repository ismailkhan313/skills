#!/usr/bin/env python3
"""Serve a transcript in sequential chunks and log every chunk served.

  read_chunk.py FILE            -> prints chunk count and size
  read_chunk.py FILE N          -> prints chunk N (1-based) and logs it
The ledger (~/.claude/transcript-read-ledger.tsv) is what coverage.py checks.
"""
import sys, os, time
CH = 8000
LEDGER = os.path.expanduser("~/.claude/transcript-read-ledger.tsv")
def chunks(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    out, i = [], 0
    while i < len(t):
        j = min(i + CH, len(t))
        if j < len(t):
            k = t.rfind("\n", i + CH // 2, j)
            if k == -1: k = t.rfind(" ", i + CH // 2, j)
            if k != -1: j = k + 1
        out.append(t[i:j]); i = j
    return out
if __name__ == "__main__":
    p = os.path.abspath(sys.argv[1]); c = chunks(p)
    if len(sys.argv) == 2:
        print(f"{len(c)} chunks, {sum(map(len,c))} chars"); sys.exit()
    n = int(sys.argv[2])
    if not 1 <= n <= len(c): sys.exit(f"chunk {n} out of range 1..{len(c)}")
    with open(LEDGER, "a") as f: f.write(f"{p}\t{os.path.getmtime(p):.0f}\t{n}\t{len(c)}\t{int(time.time())}\n")
    print(f"[chunk {n}/{len(c)}{' - LAST CHUNK' if n==len(c) else ''}]"); print(c[n-1])
