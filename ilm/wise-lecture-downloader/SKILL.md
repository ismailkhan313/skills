---
name: wise-lecture-downloader
description: Download every lecture video of a WISE university course (online.wise.edu.jo, a Moodle site whose lectures are Articulate Storyline SCORM packages with Google Drive video embeds) into one folder under ~/Downloads, named by lecture and part. Finds the Drive links through the player data, then downloads with curl in the background so Chrome does not take over the screen. Use when asked to download, save, archive or back up lecture videos or recordings from WISE or a university course site.
---

# WISE lecture downloader

WISE lectures are SCORM packages. Each lecture has a **Start** screen, then an introduction video, three topic videos, and a summary video, which makes **5 videos per lecture**. Each video is a Google Drive file embedded in the slide, shared "anyone with the link". The Drive file IDs sit in the package's data files, so the lecture player never has to be clicked through, and the files can be fetched with `curl` with no cookies.

Why not just click Download in Chrome: every download opens a tab that grabs focus, so the user can't use the computer, and each file needs a "Download anyway" click. Browser work here is limited to **finding the IDs**; the downloading happens in the terminal.

## Rules

- The user logs in to WISE themselves. Never type their password. Use the `anthropic-skills:chrome-browser` skill for the browser, a new tab, and `tabs_context_mcp` first.
- Downloads need the user's go-ahead. If the request already says "download the lecture videos", that covers it, but state the file count, total size, folder and free disk space before starting.
- Output goes to `~/Downloads/<Course title>/`, one folder per course. Files: `L01_1_intro.mp4`, `L01_2_topic1.mp4`, `L01_3_topic2.mp4`, `L01_4_topic3.mp4`, `L01_5_summary.mp4`. Never put videos in a project directory.
- Never print Drive IDs through a tool result. The tool output **masks IDs that look like base64**, so printed lists come back with holes. Print counts and 4-character prefixes only; carry the IDs in a file (step 4).

## Steps

1. **Find the lectures.** On the course page, list the SCORM links:
   `[...document.querySelectorAll('a[href*="/mod/scorm/view.php"]')].map(a => a.textContent.trim() + ' | ' + a.href)` (each appears twice). Note the course title for the folder name and the number of lectures.
2. **Open the first lecture's player** in the same tab: navigate to its `view.php?id=…`, then `document.querySelector('form[action*="player.php"]').submit()` and wait about 4 seconds. Confirm `window.frames[0].location.href` is `…/pluginfile.php/<ctx>/mod_scorm/content/<rev>/index_lms.html`. Opening the player may mark the lecture viewed in WISE; mention that once.
3. **Collect the IDs.** Paste `scripts/collect_ids.js` into the javascript tool, call `collectCourse(<lectureCount>)`, wait, and poll `window.__collect.report` until `window.__collect.done`. (The tool times out at 45 s, so it runs in the background.) Read the report: each lecture should show `videos=5 unique=5` and a title matching its number. The script assumes lecture N's package sits at `ctx0 + N - 1`; if a title or count is wrong, open that lecture's player and read its real path instead (step 2). Any `NON-DRIVE LINKS` means the course hosts videos elsewhere: stop and tell the user, because this skill only handles Drive.
4. **Save the IDs to a file.** Call `saveIds()`; Chrome saves `wise_drive_ids.json` to `~/Downloads`. Move it into the scratchpad as `ids.json` straight away (it is only a list of IDs, and the page generated it).
5. **Dry run.** `python3 -I <this-skill-dir>/scripts/download_videos.py --ids ids.json --dest "<course folder>" --dry-run` prints Drive's file name and size for every ID. Check the order matches `--parts` (default: intro, summary, topic1, topic2, topic3; Drive names are usually `…int`, `…sum`, `p1…p3` or `N.1…N.5` with .1 intro and .5 summary). Add up the sizes and compare with free space (`df -h ~/Downloads`); a 15-lecture course was about 90 GB. If the order differs, pass `--parts`.
6. **Download in the background.**
   `nohup python3 -I <skill-dir>/scripts/download_videos.py --ids ids.json --dest "<course folder>" --pause 20 > run.out 2>&1 &`
   Tell the user it is running and they can use the computer. Check `download.log` (next to `ids.json`) when asked or after a long wait; do not poll in a loop. The script skips files already present, resumes `.part` files, and only renames a file once it is the announced size and has an MP4 header.
7. **If Drive says "Quota exceeded"** (log line "Drive returned an error page… quota", or files of about 2 KB), the script stops by itself. Drive rate-limits shared files after roughly 50 GB in a short time (seen at 56 files / 69 GB in about 20 minutes). Do not retry in a loop. Tell the user and wait for their go-ahead. The user's stated preference (2026-11-10): when the quota hits, finish the remaining files with the **Chrome fallback below** once they say go, rather than waiting for the limit to lift. The other option is to re-run the same command later (the limit usually lifts within about a day; `--pause 60` or doing one lecture at a time spreads it out). Warn them that Chrome will take over their screen while it runs.
8. **Verify and report.** `… --verify` lists every file with size and minutes, and flags MISSING ones. Report: files present out of the expected total, anything missing and why, total size, and the folder.

## Chrome fallback (used when `curl` hits the quota)

Chrome downloads with the user's signed-in Google session were **not** blocked when `curl` was (Nov 2026: 56 files by `curl`, then the quota; the remaining 19 all came through Chrome). It takes over the screen, so only run it after the user says go.

1. Start the redirector so no ID has to be printed: `nohup python3 -I <skill-dir>/scripts/redirect_server.py ids.json > redirect.log 2>&1 &` (listens on `127.0.0.1:8766` only).
2. Work out which files are missing (`--verify`). For each missing file, in one tab: navigate to `http://127.0.0.1:8766/go/<lecture>/<index>` (index 0 intro, 1 summary, 2–4 topics); `wait 3` (clicking too early fails with "navigated to a different domain"); click **Download anyway** at about (559, 164) in a 1440-wide window; then run `<skill-dir>/scripts/file_download.sh <lecture> <index> "<course folder>"`, which waits for the download and files it. Do the files one at a time; never click twice (a second click saves a duplicate).
3. When done: `pkill -f redirect_server.py`, close the tab you opened, and run `--verify`.

A tab that is not a normal web page (the local redirect before it lands) rejects screenshots and clicks; wait for the Drive page first.

## Pitfalls seen

- `drive.google.com/file/d/<id>/view` page is the human page; the `usercontent` download URL with `confirm=t` is what `curl` needs.
- A 1-byte range request still succeeds when Drive is rate-limiting, so a good pre-flight does not prove the download will work; the script checks the first bytes too.
- Never resume (`curl -C -`) onto a `.part` that holds an HTML error page; the script deletes it.
- Revisions of a package (`content/1…4`) can all exist and were identical here; use the revision the live player shows.
- Chrome blocks page-to-localhost requests (a `fetch` from the page hangs the tab), so don't try to post IDs to a local server. Saving a blob from the page works; so does navigating the tab *to* a local server (the redirector).
- A lecture's intro can legitimately be longer than the others (Lecture 3's was 10 minutes against about 3 elsewhere); check `--verify` minutes for outliers before assuming a wrong file.
- Run Python on downloaded or scraped data with `python3 -I`.
