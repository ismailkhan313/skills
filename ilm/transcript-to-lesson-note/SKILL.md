---
name: transcript-to-lesson-note
description: Turn a raw course or video lecture transcript (.txt, .md, .srt/.vtt, auto-captions) into a readable Obsidian lesson note, one per lesson with all its parts consolidated — headings, bullet points and lists, Arabic terminology in callouts, and a summary of the main concepts — for rereading and refreshing later. Use whenever the user wants a transcript, lecture, class recording, dars or lesson "written up", "turned into notes", "made readable" or "converted to a lesson note", including a whole course folder of transcripts, even if they don't say "skill" or "lesson note".
---

# Transcript to lesson note

The note is for **rereading once a year to refresh the memory**, not for exam revision. It should read like a clean, well-organized record of what the teacher taught: the gist first, then every point in the lecture's own order, easy to skim. So: no questions, flashcards, quizzes, "test yourself" or "reflection" sections.

The note keeps **everything taught**: each point, definition, example, story, condition, difference of opinion and cited source. It drops only what carries no content: filler, repetition, small talk, technical trouble, admin and attendance. If you're unsure whether something is content, keep it.

## Model: Sonnet writes the notes

(This section's "one agent per course" is superseded by the one-agent-per-lesson batches in "Full extraction" above.)

**Every lesson note is written by Sonnet**, whichever model the session runs on. Spawn one fresh agent per **course** (not per lesson) with `model: "sonnet"`; it follows this skill for every lesson of that course, in lesson order, and also writes the course terms note and fills in the course outline. This skill is the user's standing request for those agents. If you are the agent that was given a course, write the notes yourself and spawn no agents.

The session that spawns the agents:
- settles anything that needs the user (steps 2–3) first and passes the answers in each prompt;
- gives each agent its own course folder, so no two agents edit the same file;
- runs the link checker and reports after the course agents finish.

## Full extraction: read everything, keep everything on-topic

The note is a **full extraction, not a summary**. Everything the teacher says that is tied to the course, the source text, or
ancillary information about them (background, history, stories, examples, asides that explain a point, answers to questions on the
material, scholars and books cited) goes into the note. Only speech with no bearing on the material is left out: greetings,
filler, repetition, technical trouble, admin, jokes and chatter unrelated to what is being taught. If in doubt, keep it.

- **Read every word of every part of the lesson, in full, through the chunk reader.** Use
  `python3 -I ~/.claude/skills/transcript-to-lesson-note/scripts/read_chunk.py "<file>"` (prints the chunk count) and then
  `... read_chunk.py "<file>" N` for N = 1, 2, … to the last chunk. Read the chunks in order and write the note as you go, so
  nothing is dropped from memory. Never use `head`, `cut`, `grep`, `Read` with a limit, or your own script to read a transcript.
  Every chunk served is logged. Before finishing, run
  `python3 -I ~/.claude/skills/transcript-to-lesson-note/scripts/coverage.py "<note>" "<transcript1>" "<transcript2>" …`;
  it must print `COVERAGE: FULL`, or the lesson is not done (go back and read the missing chunks, then add what they teach).
- **Length follows the content.** Do not shrink to a target size. A long lecture of teaching yields a long note; most of a
  course's transcript words are expected to survive as note content except filler and repetition.
- **One agent per lesson, in small batches.** The session spawns a Sonnet agent for each lesson (all parts of that lesson), about
  five at a time, and starts the next batch only after the previous one passes `coverage.py` and a spot check of the notes. The
  lesson agent writes only its own lesson note; the session (or one agent) then builds the terms note and outline from the
  finished notes. A short course (under about 40,000 transcript words) may be one agent.
- **Write as you read.** After every chunk or two, add what it taught to a draft, so early chunks are not forgotten by the end;
  never read the whole lesson first and write at the end.
- **Dropped material goes in its own note, never in the lesson note.** Each course has `00-3 <Course> - Dropped Material.md`
  (`type: index`, beside the terms note), one heading per lesson linked to its note, listing what was left out as short lines
  grouped by kind (filler, repetition, greetings/boilerplate, technical trouble, admin, unrelated talk), each line quoting a few
  words so it can be found. A lesson agent writes its list to a scratch file; the session assembles the course note. Nothing
  that teaches the course may appear there; if it would, it belongs in the lesson note.
- **Flag and check thin lessons.** A lesson whose note is under 70% of the transcript's words is flagged. After its batch, a separate
  agent (not the one that wrote it) reads every chunk of that lesson's transcript, lists each teaching point, and adds to the note
  whatever is missing; it reports how many omissions it found. Lessons at 70% or more need no check.
- **Arabic from memory is allowed** (the user's decision, 2026-12-03) for Qur'an verses, hadith and well-known texts the teacher cites,
  when you are confident of the wording; otherwise give the sense in English and mark `(?)`. Never invent Arabic.
- **Report coverage honestly.** Every agent's final report states, per lesson, that it read the whole transcript (and the
  transcript's word count against the note's), and names any lesson it did not read fully. A lesson not fully read is not done:
  it is not counted as written, and the course is not marked completed.

## Lesson log

`99 Meta/Lesson Note Log.md` tracks every course and, for redone courses, every lesson (transcript words, note words, coverage,
date). It is built by `scripts/log.py`. **Update it after each lesson and each course:**
`python3 -I ~/.claude/skills/transcript-to-lesson-note/scripts/log.py record "<course path under the vault>" <N> "<note>" "<transcript files>"`
(this re-checks coverage and refreshes the log), and `log.py method "<course path>" "<text>"` to set a course's method (`full`
once all its lessons pass, otherwise e.g. `redo in progress`). Read the log before starting a course to see where it stands.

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

As soon as the notes for every lesson that is available are written, finish the course's `course-outline` in the same
run: fill `instructor`, `matn`, `author`, `lessons`, `institute` and the description from what the lectures state (leave a field blank
rather than guess), list the lessons, and set `completion_date` to the day the last note was written. We work with what is available:
- **Not available** (no recording, private or removed video, no access, or the teacher never taught it): there is nothing to be done.
  Complete the course anyway and list the gap in the outline's Recordings section.
- **Needs a redo** (a transcript that is garbled, looped or hallucinated, so its note cannot be written or trusted): leave the course
  open, with no `completion_date`, and say which recordings need re-transcribing in its Recordings section and in `TODO.md`.
Do not leave a "Course outline stub" line behind.
The `01 Indexes/Course Outlines.base` index is a live query, so it needs no edit.

**Every time a course is marked completed** (a `completion_date` is set), also update the course's row in
`01 Indexes/SeekersGuidance Islamic Studies Levels.md` in the same run, if the course is listed there (match by title or Academy id):
set its Status to `✅ Completed`, put `[[<the course outline's filename>]]` in the outline column, clear any "not done" or
"notes deleted" remark, and adjust that level's counts in the Progress tables (✅ up, ⬜ or 📝 down; recompute the Total row).
If the course is not on that page, say so in the report. A course left open (a recording that needs re-transcribing) is not marked completed there.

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
