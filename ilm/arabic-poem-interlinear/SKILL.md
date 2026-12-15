---
name: arabic-poem-interlinear
description: Turn a classical Arabic poem (a qasida, Sufi verse, a diwan poem) into a hyper-literal English interlinear draft through three checked stages: a word-by-word morphological parse (root, form, iʿrab, Lisan al-ʿArab sense), a Sufi technical-term gloss grounded in cited definitions (al-Jurjani, al-Tahanawi, al-Munawi), then the interlinear itself. Also files a poem pasted from a website as a vault source. Use when asked for a literal, interlinear or word-by-word translation of an Arabic poem, to parse or gloss its verses, or to add a pasted poem to the sources.
---

# Arabic poem → literal interlinear draft

Stages 1–3 of a five-stage translation pipeline. Stages 4 (poetic renderings) and 5 (fidelity audit against the parse) belong to `arabic-poem-renderings`; what is written here is their input, so keep it complete.

**One note per poem.** Everything the user reads goes in a single note, `<English title> - Translation.md`: this skill creates it, and `arabic-poem-renderings` adds the renderings to it. The parse, gloss and audit are JSON working files beside it. Never make a second translation note for a poem.

Each stage ends only when `scripts/check.py` prints `COMPLETE` for it. The schemas and the note's layout are in [references/formats.md](references/formats.md): read it before stage 1.

## Where files go (ilm-vault)

- **Source poem:** `03 Islamic Studies/Poetry/<Poet>/<English title> (<Arabic title>).md`. The Arabic title is the poem's first hemistich, as the site gives it; the English title is a short rendering of its opening (`Say Allah and Leave Existence`). The same `English (Arabic)` form is the note's `title` and H1.
- **Translation:** `03 Islamic Studies/Poetry/<Poet>/<English title>/`, holding `<English title> - Translation.md`, `parse.json` and `gloss.json` (stage 5 adds `audit.json`).

**No line starts with Arabic.** The vault's CSS sets a line's direction from its first letter, so outside an `[!arabic]` or `[!quote]` callout or a table cell, every paragraph, list item and heading begins with a Latin letter: lead with the transliteration, then the Arabic (`- **mumsik** (مُمْسِكُ): …`). The checks flag any line that breaks this.

`<Poet>` is transliterated without diacritics (`Abu Madyan al-Tilimsani`); `<Source>` is where the text came from (`aldiwan.net`).

## Stage 0: file the poem (when given a paste)

The user pastes a whole web page. Keep only the poem and its metadata: title, poet, meter, rhyme letter, verse count, era and category. The site's navigation, read counts, follower counts and "you may also like" poems are page clutter.

Write the source file in the shape of the existing ones (see the folder's other poems; the first is `Say Allah and Leave Existence (الله قل وذر الوجود وما حوى).md`). Each verse is one line in the `> [!arabic]` callout, `> N. sadr … ajuz`, with ` … ` between the two hemistichs. Copy the text **exactly**, its partial vowelling and slips included, and list every suspected slip under `## Text notes`. The parse corrects readings; the source keeps the witness.

**Check the attestation, and look for commentaries.** Web anthologies like aldiwan.net give no sources and can misattribute a poem or cut it short; and a Sufi poem is often quoted and glossed by later masters, whose readings are the best material for the commentary rendering (Rendering E in `arabic-poem-renderings`). Search four places for the first hemistich and one later verse:
- **Shamela**: `shamela_find`, keywords of four or five words each, no `book_queries`.
- **The marifah-wiki raw copies**: grep `~/Workspace/ilm-wiki/marifah-wiki/raw/*.md` for a distinctive phrase.
- **The Calibre library**: `calibre-lookup`'s `library` command with the Arabic phrases and an English rendering of the opening ("leave existence"), then read the hits' pages. English translations of Shadhili and Darqawi texts often quote such verses.
- **The web**: one search in Arabic with «شرح», one in English, for commentaries and published translations.

**Collect the published English versions.** Search on purpose for English renderings from Shadhili and other Sufi sources: tariqa websites (Damas, the Karkariyya, Islamic Pearls and the like), Sufi blogs and PDFs online, and the English Shadhili and Darqawi books in Calibre. Save each as its own note in `03 Islamic Studies/Poetry/<Poet>/<English title>/Versions/`, named `<English title> - Version (<source>).md`, `type: published-translation`, with the source, translator (or "not named"), URL or Calibre id and pages, and the verses covered. Give the text exactly as printed, numbered by the source poem's verse order. When it comes from an image, transcribe it. Fetch tools that refuse to copy long text are no reason to paraphrase: download the page with `curl` into the scratchpad and extract it. In `## Notes`, say how it differs: verses missing or reordered, choices that shift the sense, attribution, the teaching it is set in. One translation published in several places is one note naming all of them. Then list every version, with a wikilink, under `## English versions` in the source note. For every earlier book that quotes the poem, record under `## Attribution and other witnesses`: who it names as poet, how many verses it has, its order, and its differing readings, each cited. Quote the fullest early witness in a `> [!quote]` callout, its lines unnumbered so the checker skips them. If a witness names a different poet, add a `> [!warning]` and ask the user which text and attribution to translate before stage 1.

Done when `check.py source <poem.md>` lists the same number of verses the site states, and the attestation search is recorded.

## Stage 1: parse → `parse.json`

Parse every word of every verse, in order: its vocalized reading, clitics, root, pattern or verb form, part of speech, iʿrab (case or mood and its role in the sentence), and a literal gloss. Record every alternative reading or sense a reader could defend, and flag possible tawriya (a word meant in two senses at once). Mark `candidate_term: true` on every word that could carry a technical sense in Sufism or kalam (wujud, ʿadam, fanaʾ, shuhud, haqiqa, ʿarif…). Give each verse a `syntax` note: fronted objects, elided subjects, what each pronoun refers to, how the verse joins the one before.

**Lexical sense.** Look a root up when the poem uses it in anything other than its everyday sense, when it carries alternatives, or when it is a candidate term. Cite two lexicons side by side in `lexical_source`:
- a classical Arabic lexicon on Shamela: *Lisan al-ʿArab* (1687) first; when it has no entry, al-Jawhari's *al-Sihah*, Ibn Sida's *al-Muhkam*, *Taj al-ʿArus* or *al-Misbah al-Munir*;
- Lane's *Arabic-English Lexicon* in `~/Workspace/raw-sources/lexicons/lane/` (TEI XML, Arabic in Buckwalter; the root is the `<div2 type="root" n="…">` element, e.g. `n="rwd"`), quoting his English. Lane compiles from those same lexicons (his sigla S, L, K, Msb, TA), so the two check each other. Lane lacks some roots; say so when he does. For a plain word you did not look up, `lexical_source` is `"general"`. That label is honest; an unseen citation is not.

Done when `check.py parse <poem.md> parse.json` prints `COMPLETE`: every source word present in order with every field filled.

## Stage 2: technical gloss → `gloss.json`

For every candidate term, give the outward (lexical) sense and the technical referent, each technical definition quoted briefly in Arabic and cited from the source that gives it.

**Define a Sufi term from inside the tradition.** Shamela ranks by relevance, not by stance, and it holds many works written against Sufism; those surface readily and read the terms polemically. Take sources in this order:

0. **The user's own library first.** The marifah-wiki (`~/Workspace/ilm-wiki/marifah-wiki/`): its `concepts/` and `entities/` pages (e.g. `concepts/erasure-mahw.md`, `entities/abu-madyan.md`) gather the masters' words with page references, quoted from the copies in its `raw/` (al-Qushayri tr. Knysh, the *Hikam* tr. Danner, Keller's *Sea Without Shore*, Ibn ʿAjiba's *Miʿraj*, Durkee's Shadhili *Orisons*, and others; `raw/catalog.md` lists them). Find the term's page, take the quotation, and confirm its exact words in the raw file (grep the phrase; the `<!-- page N · printed P -->` markers give the page). Cite the master and page, then the wiki page and raw file. A Western academic quoted there (Knysh's notes, Chittick, Morrissey) is named as an academic, as the wiki itself does.
1. **Insiders on Shamela**, for the Arabic wording or where the wiki is silent, naming the book in `book_queries`: al-Qushayri, *al-Risala* (9953) and *Lataʾif al-Isharat* (23629); al-Kalabadhi, *al-Taʿarruf* (6518); Ibn ʿAjiba, *al-Bahr al-Madid* (10273), a Maghribi Shadhili close to the poet's own lineage; al-Qashani, *Istilahat al-Sufiyya* (not on Shamela; check Calibre with `calibre-lookup`). Al-Nakhjawani, *al-Fawatih al-Ilahiyya* (23624), is an insider of the Akbarian school: when he reads a verse through wahdat al-wujud, say so in `note`.
2. **Reference compendia**, to support or fill gaps: al-Jurjani, *al-Taʿrifat* (7312); al-Tahanawi, *Kashshaf* (2573); al-Munawi, *al-Tawqif* (10640); *Dastur al-ʿUlamaʾ* (7038).
3. **Critics** (Ibn Taymiyya, Ibn al-Qayyim, al-Dhahabi, and modern works refuting Sufism): never the source of a definition. Quote one only to record a contested reading, labelled as a critic's view.

Record each citation's tier in `stance` (`insider`, `compendium`, `critic`). A definition belongs to the book that gives it: attribute it to al-Qushayri or al-Jurjani, never to the poet. When no insider or compendium gives the sense, set `status: "uncited"` and explain the reading in `note`; a Qur'anic echo you recognise is labelled general knowledge.

Then judge `fits_context` for each term (`yes`, `partly`, `no`, with a one-line reason) from the verse and the poem around it. A technical referent belongs in the draft only where the verse supports it; where the poet is speaking plainly, the plain sense is the reading. Finally write one `verse_readings` entry per verse: what the verse says, in one or two plain sentences, and which terms carry its weight.

Done when `check.py gloss parse.json gloss.json` prints `COMPLETE`: every candidate term glossed and cited or marked uncited, every verse read.

## Stage 3: interlinear draft → `<English title> - Translation.md`

Create the note with `stage: 3-interlinear` and three sections, in this order. If the note already exists, replace only these sections and leave its renderings as they are.

**`## Literal translation`**: the whole poem's literal lines, one numbered line per verse, for reading straight through. It keeps the `[ ]` supplied words and drops the `{ }` layers and the `/` alternatives (take the first reading).

**`## Word by word`**: the sources and conventions, then one `### Verse N` section per verse, in the layout in [references/formats.md](references/formats.md): the Arabic as you read it (vocalized), a word table in Arabic order, a `**Literal:**` line, and the verse's layers. The literal line is hyper-literal: Arabic word order kept wherever English can still be parsed, fronting and inversion marked, every word accounted for. Beauty belongs to stage 4.

Brackets carry the layers:
- `[ ]` words English needs that the Arabic leaves implicit
- `{ }` a technical sense from `gloss.json`, only where `fits_context` is `yes` or `partly`
- `/` alternatives the parse kept open
- `(?)` an uncertain reading

**`## Open questions`**: what is left for the user to settle, one bullet each: every `(?)`, every term judged `partly`, every `uncited` term, and every source slip that changed the reading, with its verse. Write "None." if there are none.

Done when `check.py draft parse.json <translation.md>` prints `COMPLETE`.

## Report

Give the path of the translation note, then its open questions.
