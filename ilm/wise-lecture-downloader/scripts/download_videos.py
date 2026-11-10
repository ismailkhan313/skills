#!/usr/bin/env python3
"""Download lecture videos from Google Drive with curl: no browser, no cookies.

  download_videos.py --ids ids.json --dest "<course folder>" [--only 3 4] [--dry-run]
  download_videos.py --ids ids.json --dest "<course folder>" --verify

ids.json maps lecture number -> list of Drive file IDs, in the order of --parts
(default: intro, summary, topic1, topic2, topic3).

Safe to re-run: files already in --dest are skipped, partial `.part` files resume,
and a file is only renamed into place after it is the size Drive announced and
starts with an MP4 `ftyp` header.
"""
import argparse, json, os, subprocess, sys, time

DEFAULT_PARTS = ["1_intro", "5_summary", "2_topic1", "3_topic2", "4_topic3"]


def preflight(url):
    """Range request for byte 0 only: returns (total_size, content_type, drive_filename)."""
    r = subprocess.run(["curl", "-sSL", "-r", "0-0", "-D", "-", "-o", "/dev/null", url],
                       capture_output=True, text=True)
    total = ctype = name = None
    for line in r.stdout.splitlines():
        low = line.lower()
        if low.startswith("content-range:") and "/" in low:
            total = int(low.rsplit("/", 1)[1].strip())
        elif low.startswith("content-type:"):
            ctype = low.split(":", 1)[1].strip()
        elif low.startswith("content-disposition:") and "filename=" in low:
            name = line.split("filename=", 1)[1].strip().strip('"')
    return total, ctype, name


def make_url(fid):
    # confirm=t skips Drive's "too large to scan for viruses" page.
    return f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"


def duration(path):
    r = subprocess.run(["mdls", "-name", "kMDItemDurationSeconds", "-raw", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout)
    except ValueError:
        return None


def verify(ids, dest, parts, prefix):
    missing = 0
    print(f"{'file':28} {'size':>9} {'minutes':>8}")
    for lec in sorted(ids, key=int):
        for part in parts[:len(ids[lec])]:
            p = os.path.join(dest, f"{prefix}{int(lec):02d}_{part}.mp4")
            if not os.path.exists(p):
                print(f"{os.path.basename(p):28} MISSING")
                missing += 1
                continue
            d = duration(p)
            print(f"{os.path.basename(p):28} {os.path.getsize(p)/1e6:7.0f}MB "
                  f"{(d/60 if d else 0):8.1f}")
    print("missing:", missing)
    return missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True)
    ap.add_argument("--dest", required=True)
    ap.add_argument("--only", nargs="*", type=int, help="lecture numbers to do")
    ap.add_argument("--parts", nargs="*", default=DEFAULT_PARTS,
                    help="file-name part for each position in the ID list")
    ap.add_argument("--prefix", default="L")
    ap.add_argument("--dry-run", action="store_true",
                    help="only print Drive's file name and size for each ID")
    ap.add_argument("--verify", action="store_true", help="list files, sizes, durations")
    ap.add_argument("--pause", type=int, default=0,
                    help="seconds to wait after each finished file (gentler on Drive's quota)")
    ap.add_argument("--log", default=None)
    a = ap.parse_args()

    ids = json.load(open(a.ids))
    dest = os.path.expanduser(a.dest)
    if a.verify:
        sys.exit(1 if verify(ids, dest, a.parts, a.prefix) else 0)

    os.makedirs(dest, exist_ok=True)
    logfile = a.log or os.path.join(os.path.dirname(os.path.abspath(a.ids)), "download.log")

    def log(msg):
        line = time.strftime("%H:%M:%S ") + msg
        print(line, flush=True)
        with open(logfile, "a") as f:
            f.write(line + "\n")

    failures = []
    break_all = False
    for lec in sorted(ids, key=int):
        if a.only and int(lec) not in a.only:
            continue
        for idx, fid in enumerate(ids[lec]):
            part = a.parts[idx]
            tag = f"{a.prefix}{int(lec):02d}_{part}"
            target = os.path.join(dest, tag + ".mp4")
            if a.dry_run:
                total, ctype, name = preflight(make_url(fid))
                print(f"{tag:22} drive name={name!r:28} {round(total/1e6) if total else None} MB  {ctype}")
                continue
            if os.path.exists(target):
                continue
            url = make_url(fid)
            total, ctype, name = preflight(url)
            if not total or "video" not in (ctype or ""):
                # Drive answers with an HTML page instead of the video when it has
                # rate-limited the file ("Quota exceeded") or the file is not shared.
                log(f"{tag}: FAILED preflight (size={total}, type={ctype}). "
                    "Drive quota/rate limit, or file not publicly shared. "
                    "Stopping so nothing is wasted: re-run later to resume.")
                failures.append(tag)
                break_all = True
                break
            partfile = target + ".part"
            log(f"{tag}: downloading {total/1e6:.0f} MB (drive name {name!r})")
            for attempt in range(1, 4):
                r = subprocess.run(["curl", "-sSL", "-C", "-", "--retry", "3", "-o", partfile, url])
                size = os.path.getsize(partfile) if os.path.exists(partfile) else 0
                if r.returncode == 0 and size == total:
                    break
                head = open(partfile, "rb").read(15) if size else b""
                if size < 100_000 and head.lstrip().lower().startswith((b"<!doctype", b"<html")):
                    os.remove(partfile)  # an error page, not video: never resume onto it
                    log(f"{tag}: Drive returned an error page mid-run (quota). Stopping; re-run later.")
                    failures.append(tag)
                    break_all = True
                    break
                log(f"{tag}: attempt {attempt} incomplete ({size}/{total}, rc={r.returncode})")
                time.sleep(5)
            if break_all:
                break
            size = os.path.getsize(partfile) if os.path.exists(partfile) else 0
            head = open(partfile, "rb").read(12) if size else b""
            if size == total and head[4:8] == b"ftyp":
                os.rename(partfile, target)
                log(f"{tag}: OK ({size/1e6:.0f} MB)")
                if a.pause:
                    time.sleep(a.pause)
            else:
                log(f"{tag}: FAILED verification (size {size}/{total}, header {head[4:8]!r})")
                failures.append(tag)
        if break_all:
            break
    if not a.dry_run:
        log("DONE. failures: " + (", ".join(failures) or "none"))
        sys.exit(1 if failures else 0)


main()
