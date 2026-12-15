---
name: arabic-poem-renderings
description: Turn the literal interlinear draft of a classical Arabic poem (made by arabic-poem-interlinear) into five English renderings (side-by-side English–Arabic, measured, Shādhilī devotional, after Martin Lings, and with commentary from the Sufi masters), then have an independent reviewer audit them against the word-by-word parse for added imagery, dropped nuance and flattened Sufi terms, and revise what it finds. Use when asked for a poetic, publishable or verse translation of an Arabic poem that already has its interlinear draft, or for stages 4–5 of the poem translation pipeline.
---

# Interlinear draft → verse renderings → fidelity audit

Stages 4 and 5 of the five-stage pipeline. They start from the poem's work folder, `03 Islamic Studies/Poetry/<Poet>/<English title>/`, which must already hold `parse.json`, `gloss.json` and `<English title> - Translation.md` that pass `arabic-poem-interlinear`'s checks. If they don't, run that skill first.

**One note per poem.** The renderings are added to that same translation note; never make a second note for them or for the audit. Each stage ends when `scripts/check.py` prints `COMPLETE`.

## Stage 4: renderings → added to `<English title> - Translation.md`

Read the note whole, then `gloss.json`. The note's order is Profile, Literal translation, Renderings A–E, Word by word, Open questions: put the profile above `## Literal translation`, and the renderings between it and `## Word by word`. Leave the literal translation and the study as they are, and set `stage: 4-renderings`.

1. **`## Profile`.** Meter, rhyme, verse count, and the one or two things the poem does with them (an argument built verse on verse, a refrain, enjambment). Say what the English will and won't try to carry over: a monorhyme forced into English adds words the Arabic lacks, so the default is unrhymed.
2. **The five standard renderings**, every poem, in this order:
   - **`## Rendering A — side by side`**, for study, memorising and the binder: a table, `| # | English | Arabic |`, English in the left column and Arabic in the right, one row per verse, the two half-lines joined by `<br>` in each cell. The Arabic is the vocalized text from `parse.json`; the English is one line per half-line, close to the literal draft but readable, keeping enjambment where the Arabic runs over.
   - **`## Rendering B — measured`**, after the restraint of A. J. Arberry and R. A. Nicholson: loose iambic blank verse, two lines per verse, formal diction, no archaisms.
   - **`## Rendering C — Shādhilī devotional`**: read [references/shadhili-devotional-style.md](references/shadhili-devotional-style.md) first and follow it. It is the cited profile of the Shādhilī translators in the user's library (Durkee's *Orisons*, Keller's *Sea Without Shore*): plain present-day English with no archaism, line for line and unrhymed, "Allāh" and capitalised divine pronouns, their equivalents for the terms, every image kept, no footnotes.
   - **`## Rendering D — after Martin Lings`**: read [references/lings-style.md](references/lings-style.md) first and follow it. It is the cited profile of his method: the form chosen by the poem's kind, two lines to each verse, his register and his words for the terms, the Sufi sense in footnotes (`[^d1]`), quoting his own renderings of the Qur'an where the poem echoes it.
   - **`## Rendering E — with commentary`**, as a Sufi commentator would set it out: each verse in English (the English of Rendering A) as one unbroken bold line, numbered and ending with its block id (`**3. And know that you … dissolving.** ^e3`), then a short `*Commentary.*` paragraph. Draw it first from any Sufi author who quotes or glosses this very poem (the attestation search in the source note finds them), then from the masters in `gloss.json` and the marifah-wiki. The masters speak for the realities; your voice only connects and orders, and every claim carries its source.

   No rhymed rendering and no spare free-verse rendering: the user has ruled both out. A further rendering only when the user asks for one; it takes the next letter, F onward.

**Fidelity rules, every rendering.** Every verse appears, in order. Every content word's sense is carried, or its loss is listed under Liberties. Add no image the Arabic lacks. Render a technical term in the sense `gloss.json` judged `yes`; where it judged `partly`, prefer the plain sense. Keep the Arabic's logic: conditionals, «لولا» ('but for Him'), what each pronoun refers to.

**No line starts with Arabic** (the vault's CSS sets a line's direction from its first letter): a Liberties line leads with the verse and the transliteration, `- Verse 3: *kullahā* «كلّها» as "entire"`. The checks flag any line that breaks this.

**Markup.** End the last line of each verse with an Obsidian block id, `^b3` for Rendering B's verse 3 and `^c3` for C's (hidden in reading view). Each verse is one paragraph: its two lines on consecutive lines, the id at the end of the second, then a blank line. Obsidian hides a block id only where it ends a paragraph; without the blank line the verses run together and the ids show as text. In E the verse is a single bold line, so its id ends that line, before the commentary. Rendering A's table rows are numbered by verse instead (`| 3 | … | … |`). Below each rendering, `### Liberties`: one line per verse that departs from the literal draft (a reordering, a compression, a supplied word), saying what changed.

Done when `check.py renderings parse.json <translation.md>` prints `COMPLETE`.

## Stage 5: fidelity audit → `audit.json`

The audit is done by a reviewer who did not write the renderings: dispatch a fresh subagent (Agent tool, general-purpose). A writer auditing their own verse cannot see what they added. Give it the paths of the translation note, `parse.json`, `gloss.json` and the `audit.json` to write, and this brief:

> Compare each verse of each rendering against `parse.json` (every word's gloss, iʿrab and alternatives) and `gloss.json` (technical senses, `fits_context`). For each rendering and verse write one finding. An **error** is: imagery or a claim the Arabic lacks; a content word or technical sense dropped without a Liberties note; a Sufi term flattened to a sense `gloss.json` rejected, or pushed past one it judged `partly`; a changed logical relation (condition, cause, 'but for Him'); a wrong referent. **Minor** is a defensible choice a scholar might query. Quote the English words at issue and the Arabic. Write `audit.json`: `{"findings": [{"rendering": "A", "verse": 3, "verdict": "ok|minor|error", "finding": "…"}], "summary": "counts by verdict, and the pattern, if any", "revisions": []}`, one finding per rendering per verse. Do not edit the translation note.

Then revise every `error` in the note and log each in `audit.json` under `revisions`: `{"rendering": "A", "verse": 3, "change": "«old words» → «new words» (reason)"}`. Leave `minor` findings for the user: add each to the note's `## Open questions`, as `- **A 3**: ` then the wording in question, why it was queried, and the alternative. When the user settles one, make the change, log it in `revisions` and remove the bullet. Set `stage: 5-audited`.

Done when `check.py audit parse.json <translation.md> audit.json` prints `COMPLETE`: one finding per rendering per verse, a revision logged for every error, and every minor finding revised or listed as an open question.

## Report

Give the note's path, the audit's counts, each revision in one line, and the open questions for the user to decide.
