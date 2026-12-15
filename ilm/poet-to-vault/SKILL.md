---
name: poet-to-vault
description: Collect all the Arabic poems of a given poet from a website through the user's Chrome browser and file them in ilm-vault, one note per poem. Use whenever the user gives a poet's page (e.g. an aldiwan.net cat-poet link) or names a poet and asks to take, save, scrape, import or store their poems, qasidas or diwan in the vault. It never translates, parses or renders (those are arabic-tashkeel, arabic-poem-interlinear and arabic-poem-renderings, run only when the user asks).
---

# Poet to vault

Take every poem a site gives under one poet and file it in ilm-vault. That is the whole job: stop after filing. Do not start an interlinear, a gloss, renderings or summaries unless the user asks.

The Arabic must reach the vault byte for byte, partial vowelling and apparent typos included. So it travels from page to disk as a file. Never retype verses, and never pass them through your own output to write a note.

## 1. Open the poet's page in Chrome

Use the Chrome browser tools in a new tab. If the extension is not connected, say so and stop. Sites such as aldiwan.net refuse plain fetches (403), so do not fall back to curl or web fetch. If a CAPTCHA or bot check appears, ask the user to clear it.

Collect the link of every poem, following all pagination and "load more" controls, and compare the count with any total the page states.

## 2. Extract into one JSON file

Run JavaScript in the tab that fetches each poem page from the same site, a few at a time with a pause between requests, parses it with `DOMParser`, and builds:

```json
{"poet": "<vault spelling of the poet>", "source": "aldiwan.net", "poet_url": "...",
 "poet_tag": "abu-madyan", "tags": ["islam/sufism"], "retrieved": "YYYY-MM-DD",
 "poems": [{"url": "...", "title_ar": "...", "lines": [["sadr", "ajz"], ["single line"]],
            "meter": "", "rhyme": "", "category": ""}]}
```

- Take `poet` from the folder already in `03 Islamic Studies/Poetry/` if there is one.
- `lines` follows the page: a pair for a two-hemistich line, one item otherwise.
- Check the first poem's extraction against a screenshot or the page text before running the rest.
- Add `tags: ["islam/sufism"]` only for Sufi poets.

Get the file to disk through the clipboard, not a download (the user wants the poems in the vault, not in Downloads). Tell the user first that it replaces what they have copied. `navigator.clipboard.writeText` needs a real click: add a temporary button to the page that writes the JSON, click it with the browser's click tool, then `pbpaste > poems.json` in the scratchpad. Compare `shasum -a 256` with the same hash computed in the page (`crypto.subtle.digest`); they must match. Do not return the JSON through the JavaScript tool: its output is truncated.

### aldiwan.net

- The poet page shows 30 poems; click `[data-poet-next]` (تحميل المزيد) until the link count (`/poem<N>.html`) stops growing, and compare with the count in the page's sidebar.
- Poem page: each `.poem-verses-list .poem-line` is a line, its direct `span` children the hemistichs. `عدد الأبيات` gives the number to check against.
- The `نبذة عن القصيدة` block holds category, form, `بحر <meter>` and `قافية <rhyme>`, in that order. Write meters transliterated (al-Kamil, al-Basit, al-Tawil, muwashshah). The meter field is sometimes junk (a line of verse); leave it empty then.
- The title is `og:title` up to ` - `.

## 3. File the notes

Scripts are in this skill's `scripts/`; `VAULT=~/Workspace/ilm-vault`.

```bash
python3 -I scripts/file_poems.py poems.json --vault $VAULT --pending
```

This lists each poem not yet filed from this site. Write `titles.json` (`{"<url>": "English Title"}`): a short, plain English title rendering the opening hemistich or the site's title. Poems marked `already` have a note from another source and need no title.

```bash
python3 -I scripts/file_poems.py poems.json --vault $VAULT --titles titles.json
python3 -I scripts/file_poems.py poems.json --vault $VAULT --check
```

A poet has exactly one folder, whatever the source; never make a second one named for the site. The script writes `Poetry/<Poet>/<English title> (<first hemistich>).md`. It never overwrites. Where the poet already has the poem from another source, it files this text under `Poetry/<Poet>/<English title>/Versions/`. The job is finished when `--check` accounts for every poem and the number of poems matches the number of links from step 1.

## 4. The poet's list

`Poetry/<Poet>/<Poet> - Poems.md` (`type: index`) lists the poems.

- If it exists, add under each entry one line `**Text.** [[<note name>]]` where it has no link. Change nothing else.
- If not, create it: frontmatter `created`, `type: index`, `poet`, `source`, `url`, tags; then one line per poem with its link, meter and number of lines.

## 5. Report

Give the number of links found, notes written, already filed, and any poem with no text or a failed check. Say that attribution is the site's own and unchecked. Update `~/Workspace/TODO.md` under `ilm-vault`. Leave changes uncommitted.
