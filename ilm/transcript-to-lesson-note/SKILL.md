---
name: transcript-to-lesson-note
description: Turn a raw course or video lecture transcript (.txt, .md, .srt/.vtt, auto-captions) into a readable Obsidian lesson note, one per lesson with all its parts consolidated — headings, bullet points and lists, Arabic terminology in callouts, and a summary of the main concepts — for rereading and refreshing later. Use whenever the user wants a transcript, lecture, class recording, dars or lesson "written up", "turned into notes", "made readable" or "converted to a lesson note", including a whole course folder of transcripts, even if they don't say "skill" or "lesson note".
---

# Transcript to lesson note

The note is for **rereading once a year to refresh the memory**, not for exam revision. It should read like a clean, well-organized record of what the teacher taught: the gist first, then every point in the lecture's own order, easy to skim. So: no questions, flashcards, quizzes, "test yourself" or "reflection" sections.

The note keeps **everything taught**: each point, definition, example, story, condition, difference of opinion and cited source. It drops only what carries no content: filler, repetition, small talk, technical trouble, admin and attendance. If you're unsure whether something is content, keep it.

## Model: Sonnet writes the notes

**Every lesson note is written by Sonnet**, whichever model the session runs on. Spawn one fresh agent per **course** (not per lesson) with `model: "sonnet"`; it follows this skill for every lesson of that course, in lesson order, and also writes the course terms note and fills in the course outline. This skill is the user's standing request for those agents. If you are the agent that was given a course, write the notes yourself and spawn no agents.

The session that spawns the agents:
- settles anything that needs the user (steps 2–3) first and passes the answers in each prompt;
- gives each agent its own course folder, so no two agents edit the same file;
- runs the link checker and reports after the course agents finish.

## Steps

1. **Read the project rules.** In a vault with a `CLAUDE.md`/`README.md`, read them first; they decide links, frontmatter, folders and callouts, and override the defaults here.
2. **Collect the inputs.** **One note per lesson**: all of a lesson's parts (`1.1`, `1.2`…) go into a single note. Write one note per part only when the user asks for split notes. If a folder also holds merged transcripts (`Concatenated_Lessons/`, `Lesson_1_Complete`), ask whether to use those or the part files. Before writing, check the part files:
   - **Order by content.** Part numbers can differ from the taught order (a platform may number the closing segment 2). Read how each part opens and ends ("our second segment", "to conclude") and arrange the lesson as it was taught: introduction first, conclusion last.
   - **Duplicates.** Compare checksums, use identical files once, and report them; a segment may be missing.
   - **Misfiled parts.** Leave a part that belongs to another course out of the lesson, and report it.
   Convert `.srt`/`.vtt` to plain text first (drop timestamps and cue numbers).
3. **Learn the course's conventions from sibling lesson notes** (same course folder, `type: lesson-note`): frontmatter keys and values (`source`, `term`, tags such as `text/…`, `course/…`), filename pattern (e.g. `01 <Title>.md`; `01-2 <Title>.md` for split notes), and transliteration style. Copy them. If there are no siblings, ask the user once for `source`, `term` and the `text/` tag, and use them for the whole batch.
4. **Read all of the lesson's parts before writing.** Work out the lesson's real structure: its topics and subtopics, in order. Transcripts are often auto-generated, so names and Arabic come out garbled ("Prophery" = Porphyry, "Isagوج" = Īsāghūjī/Isagoge, "rahimahullah" run together). Fix mis-hearings you're confident of from context, silently. When unsure, write your best reading followed by `(?)`.
   - **Only what the lecture says.** Don't complete a list, add a ḥadīth, date, name or book, or fill a gap from your own knowledge, even when you're sure it's right. If the teacher names three of the six books, the note names three. A year from now the user needs to trust that every line came from this class.
   - **Correcting a word is silent; correcting the teacher is not.** If the teacher seems to have the facts wrong (who wrote what, a date, a ruling), or a vault note disagrees, keep the teacher's version and add a visible bullet beneath it: `- *Note:* Salem's preface ([[01 Translators Preface]]) attributes this to al-Abharī.`
5. **Write the note** in the shape below.
6. **Link.** Search the vault for notes on the main texts, scholars and concepts the lecture names, and wikilink the first mention when a note exists. Don't link to notes that don't exist.
7. **Save** the note, then update the course terms note (below). Notes go beside the sibling lesson notes in the course folder, never beside the transcripts (in ilm-vault they live in a separate `98 Sources/Transcripts/<course path>/`), named after the sibling pattern with a title that states the lesson's main topic. Part numbers stay out of a consolidated note's name, headings and links. Never overwrite an existing file; if one exists, tell the user and save under a new name.
8. **Check.** If the vault has a link checker (e.g. `python3 .claude/scripts/vault.py check`), run it; the unresolved-link count must not go up.
9. **Report** each note's path, its sections, the part order wherever it differs from the numbering, any duplicate, misfiled or missing parts, and any `(?)` readings the user may want to confirm.

## Course outline: complete it when the notes are done

As soon as a course's lesson notes are all written (none missing for lack of a transcript), finish its `course-outline` in the same
run: fill `instructor`, `matn`, `author`, `lessons`, `institute` and the description from what the lectures state (leave a field blank
rather than guess), list the lessons, and set `completion_date` to the day the last note was written. A course with a missing lesson
stays open: no `completion_date`, and say why in its Recordings section. Do not leave a "Course outline stub" line behind.
The `01 Indexes/Course Outlines.base` index is a live query, so it needs no edit.

## Course terms note

Each course also has one separate terms note beside its lesson notes (`type: index`, e.g. `00-2 <Course> - Terms.md`), created if missing and updated whenever lesson notes change. Under one heading per lesson, linked to that lesson note, list every `[!term]` callout in the order taught: the title and its definition, copied from the callout. A term taught in two lessons appears under both. The callouts stay in the lesson notes.

## Note shape

A consolidated note **reads as one lesson**: a single summary callout at the top covering all parts, then topic headings in taught order with no part titles. Cut the seams between parts (recaps of the previous part, "next segment" lines) and keep whatever they add. A closing part goes under `## Conclusion`; the lesson's opening recap and pointers to other lessons stay.

**Consolidating existing split notes** keeps their wording: join the bodies in the order from step 2 and edit only the seams. Replace the per-part summaries with one lesson summary drawn from them, move headings up to fill the gap left by the part titles, define each term in one callout, and repoint links to the old notes. Check that every line survived before removing the split notes, and only remove ones that git can restore.

```markdown
---
<frontmatter copied from siblings: created (today), type: lesson-note, source, term, tags>
---
> [!summary] Main concepts
> - <3–7 bullets: the lesson's main ideas, each a full sentence that stands on its own>

## <First topic, as the teacher framed it>

- <point>
  - <supporting detail, example, or reason>
- <point>

> [!term] Manṭiq — مَنْطِق
> Logic; literally "articulate speech". Technically: a tool (*āla*) that guards the mind from error in thinking.

1. <steps, conditions, categories or anything else the teacher counted out>

## <Next topic>
…
```

### How to write it

- **Headings follow the lecture.** `##` for each main topic, `###` for subtopics. Name them by content ("Why the Ḥanafī school spread in Kufa"), not "Part 2" or "Introduction to the lecture".
- **Bullets, not paragraphs.** One idea per bullet, nested for detail, and short complete sentences. Use a numbered list when the teacher counts things out (conditions, pillars, categories, stages, steps), and a table when comparing positions across schools, scholars or opinions. Bold only the key phrase in a bullet, not whole sentences.
- **Attribute.** Say whose view a point is: "Abū Ḥanīfa holds…", "the teacher's view…", "al-Ṭaḥāwī reports…". Where the lecture gives differing views, give each with its holder.
- **Keep examples and stories.** They are what jogs the memory a year later. Give each a bullet, e.g. `- *Example:* …` or `- *Story:* …`.
- **Don't narrate the lecture.** Write the content itself ("Logic is a tool…") rather than "The speaker then explains that…". Leave out meta-notes such as "no Qurʾān verses were quoted".

### Arabic

- **`[!term]` callout:** for each technical term the teacher explains in any way (defines it, glosses it, gives its literal meaning or root, or contrasts it with another term), at the point where it is first taught. A typical lecture has several, so one callout for a whole lecture usually means terms were missed. The title is the transliteration, an em dash, then the Arabic script. The body gives the meaning: the literal sense if one is given, then the technical sense as this teacher defined it. Later mentions of the term are just italic transliteration (*manṭiq*).
- **Passing mentions:** a term that is only used, not explained, gets italic transliteration only, with no callout. This keeps the note from turning into a wall of callouts.
- **`[!arabic]` callout:** Arabic passages such as Qurʾān, ḥadīth, lines of the *matn*, poetry and duʿāʾ go in this callout, Arabic only (the vault styles it right-to-left with a hidden title). Put the English translation as a normal line or bullet directly below it, with the reference (e.g. *al-Baqara 2:255*).
- **Accuracy:** reproduce Arabic script only when you are certain of it, e.g. the Qurʾān, well-known ḥadīth or standard terms. If the transcript garbles a passage you can't identify with certainty, give its sense in English, mark it `(?)`, and don't make up Arabic text.
- **Transliteration:** match the sibling notes' style. Default: full diacritics (ḥ, ṣ, ā, ʿ, ʾ).
- **Quotations** from scholars or books, given in English, go in `> [!cite] <who / which book>`.
