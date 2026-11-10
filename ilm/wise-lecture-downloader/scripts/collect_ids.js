// Run in the WISE tab with the javascript_tool, AFTER opening the first lecture's player
// (so the page URL is .../mod/scorm/player.php and window.frames[0] is the content frame).
//
// 1. Paste this file's body, then call:   collectCourse(<lectureCount>)
//    It returns immediately ("started"); poll window.__collect for progress.
//    (The javascript_tool times out at 45 s, so the work runs in the background.)
// 2. When window.__collect.done is true, call:   saveIds()
//    It makes the page save wise_drive_ids.json to ~/Downloads (move it out afterwards).
//
// NEVER print the IDs themselves back through the tool: the tool output masks IDs that
// look like base64, so printed lists come back with holes. Print only counts/prefixes.

async function packageIds(base) {
  // base: .../pluginfile.php/<ctx>/mod_scorm/content/<rev>/
  const r = await fetch(base + 'html5/data/js/data.js');
  if (!r.ok) return null;
  const d = await r.text();
  if (!/projectId/.test(d)) return null;
  // slide ids look like  "<scene>.<11-char slide id>"; each has html5/data/js/<id>.js
  const slides = [...new Set([...d.matchAll(/slideref[^a-z]{1,8}id[^a-z]{1,8}[A-Za-z0-9]+\.([A-Za-z0-9]{11})/gi)].map(m => m[1]))];
  const title = (d.match(/Lecture\s+\w+/i) || [''])[0];
  const drive = [];
  const other = [];
  for (const id of slides) {
    const t = await fetch(base + 'html5/data/js/' + id + '.js').then(r => r.ok ? r.text() : '').catch(() => '');
    // a video slide embeds a web object: story_content/<x>.html, which holds the iframe URL
    for (const h of new Set(t.match(/story_content\/[\w\-]+\.html/g) || [])) {
      const html = await fetch(base + h).then(r => r.text()).catch(() => '');
      const found = [...html.matchAll(/drive\.google\.com\/file\/d\/([\w\-]+)/g)].map(m => m[1]);
      drive.push(...found);
      if (!found.length) other.push(...(html.match(/https?:\/\/[^"'\s<>]+/g) || []).filter(u => !/w3\.org/.test(u)).slice(0, 2));
    }
  }
  return { slides: slides.length, title, drive, other };
}

// The first lecture's content path is read from the live player; later lectures sit at
// ctx+1, ctx+2, ... in the same revision (checked on the course this was written for:
// verify the count and titles it reports instead of trusting that blindly).
function collectCourse(lectureCount) {
  const m = window.frames[0].location.href.match(/^(.*pluginfile\.php\/)(\d+)(\/mod_scorm\/content\/)(\d+)\//);
  if (!m) return 'open the first lecture player first (frames[0] is not a SCORM content frame)';
  const [, root, ctx0, mid, rev0] = m;
  window.__collect = { done: false, ids: {}, report: [] };
  (async () => {
    // Which lecture is the player showing? Lecture 1 is assumed; the report's titles tell you.
    for (let n = 1; n <= lectureCount; n++) {
      const ctx = Number(ctx0) + n - 1;
      let res = null, usedRev = null;
      for (const rev of [Number(rev0), 1, 2, 3, 4, 5]) {
        res = await packageIds(`${root}${ctx}${mid}${rev}/`);
        if (res) { usedRev = rev; break; }
      }
      if (!res) { window.__collect.report.push(`L${n}: no package at ctx ${ctx}`); continue; }
      window.__collect.ids[n] = res.drive;
      window.__collect.report.push(`L${n}: ctx=${ctx} rev=${usedRev} slides=${res.slides} title="${res.title}" videos=${res.drive.length} unique=${new Set(res.drive).size}` +
        (res.other.length ? ` NON-DRIVE LINKS: ${res.other.length}` : ''));
    }
    window.__collect.done = true;
  })();
  return 'started';
}

function saveIds() {
  const blob = new Blob([JSON.stringify(window.__collect.ids)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'wise_drive_ids.json';
  document.body.appendChild(a); a.click(); a.remove();
  return 'saved ' + Object.keys(window.__collect.ids).length + ' lectures';
}
