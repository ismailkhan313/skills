---
name: book-to-chapter-notes
description: Turn a book given as a .txt or .md file (a converted PDF/EPUB, a Shamela export, an OCR dump) into Obsidian study notes — one note per chapter, with a heading and notes for every section heading inside it, plus a book outline and terms note. Reads every chunk of every chapter through a script and checks coverage. Use whenever the user points at a book text and wants it "noted", "summarised chapter by chapter", "broken down by chapter and section", or "turned into notes", including a whole book of many chapters, even if they don't say "skill".
---

# Book to chapter notes

The notes are for **studying and rereading the book later without reopening it**. Each chapter gets one note. Inside it, **every section heading the author gave gets its own heading and its own notes**, in the book's order. Nothing the author argues, defines, rules, narrates or cites in a section may be missing from that section's notes.

This is the book counterpart of `transcript-to-lesson-note`: same vault conventions, same read-everything discipline, different source (authored prose with its own chapters and headings, instead of a lecture).

## Inputs

The user names the book file (`.txt` or `.md`). From it, and from asking only what is missing, settle:

- **Title, author, translator/editor, language.** Read them from the file's opening lines.
- **Where the notes go.** In ilm-vault: `03 Islamic Studies/<Subject>/<Title> (Book)/` (or the subject folder that fits; `05 Philosophy & Tradition/` for non-Islamic-studies works). Look at how sibling `(Book)` folders are laid out, and read the vault's `CLAUDE.md`/`README.md`; they override this skill.
- **Source copy.** If the text is not already in `98 Sources/Books/`, copy it there as `<author>-<short-title>.md` (never move or edit the original). Notes are written from that copy.
- **Tags.** `text/<author>-<short-title>` plus the subject tag (`islam/sufism`, …); copy siblings' pattern. Ask once if unclear.

## Step 1: map the book and agree the structure

```
python3 -I ~/.claude/skills/book-to-chapter-notes/scripts/book.py map "<book file>"
```

It prints every chapter (numbered, with words and chunk count) and the section headings under each. **Check the map against the book's own contents page** before anything else:

- OCR and PDF conversions repeat running page headers as headings, glue page numbers onto titles, or split one chapter in two. Treat these as noise to merge, not as chapters.
- Wrong chapter depth: re-run with `--chapter-level N` (1 = shallowest). No headings found, or the wrong lines: give the lines that start a chapter as a regex, `--pattern '^CHAPTER '`. Pass the same options to every later `read` and `check`.
- Front matter (chapter 0) such as a preface, translator's introduction or prologue is its own note when it has content. Index, bibliography and endnotes get no note unless the user asks.
- Headings that exist only as plain lines in the text (a section the author marks with ALL CAPS or a numbered line) count as sections; add any the script missed to your own list.

Show the user the final chapter list (number, title, section headings, word count) and get a go-ahead. A book with no section headings inside a chapter gets topic headings by content, named in the author's own words where possible.

## Step 2: write the chapter notes

**One Sonnet agent per chapter** (`model: "sonnet"`), about five at a time. The next batch starts after the previous one passes `check` and a spot read. Give each agent: the book file, its chapter number, the map options, the destination folder, the frontmatter, the conventions below, and the instruction to write only its own chapter's note. A short book (under about 30,000 words) may be one agent. If you are the agent given a chapter, write it yourself and spawn nothing.

Each chapter agent:

1. `book.py read FILE CH` prints the chunk count and section list. Then `book.py read FILE CH N` for N = 1, 2, … to the last chunk, **in order, every chunk**. Never read the book with `head`, `grep`, `Read` with a limit, or its own script; the reader logs every chunk served.
2. **Writes as it reads**: after each chunk, add what it taught to the note, so early chunks are not forgotten.
3. When done, runs `book.py check FILE CH NOTE`. It must print `COVERAGE: FULL` (all chunks read, and a note heading for every section heading in the chapter), or the chapter is not done.
4. Reports chapter words against note words and any chapter it did not read fully. A chapter not fully read is not counted as written.

A chapter whose note is under 15% of the chapter's words, or that the agent says it struggled with, gets checked by a different agent that reads every chunk and adds what is missing.

## Note shape

File name: `NN <Chapter title>.md` (`NN` from the book's order, front matter first; use the book's own chapter title, e.g. `03 Chapter One - The Inciting Soul.md`).

```markdown
---
created: <today>
type: book-note
source: <author, short title>
tags:
  - text/<author>-<short-title>
  - <subject tag>
---
> [!summary] Chapter in brief
> - <3–7 bullets: the chapter's main claims, each a full sentence that stands on its own>

## <Section heading exactly as the book has it>

- <point>
  - <supporting detail, reason, example>
- <point>

> [!term] Nafs — نَفْس
> <meaning as this author defines it>

### <Subsection heading as the book has it>
…

## <Next section heading>
```

### How to write it

- **Headings are the book's.** One `##` per section heading the author gave, one `###` per subsection beneath it, same wording and order (fix OCR damage and strip page numbers). Do not merge, reorder or rename the author's sections. Anything between the chapter title and its first section goes under `## Opening`.
- **Everything the author teaches is kept**: arguments and their steps, definitions, distinctions, rulings, conditions, lists (as numbered lists, in the author's count), examples, stories, quotations the author relies on, sources the author cites (who, which book). Drop only filler: repetition, rhetorical flourish, transitions, publisher boilerplate, running headers and page numbers.
- **Compress the prose, not the content.** Bullets, one idea each, short complete sentences, nested for support; a table where the author compares positions, schools or stages. Bold only the key phrase in a bullet. No questions, quizzes, flashcards or "reflection" sections.
- **Only what the book says.** Do not complete a list, add a ḥadīth, date, name or book, or correct the author from your own knowledge. If the author names three of six, the note names three. To flag something that looks wrong, keep the author's version and add `- *Note:* …` beneath it.
- **Attribute.** "al-Shabrāwī holds…", "the translator notes…", "the author quotes Ibn ʿAṭāʾ Allāh…". Say whose view each point is, especially where the book reports differing views.
- **Quote sparingly**: a short phrase in quotation marks when the wording matters (a definition, a key line). Never paste paragraphs. If the text has page markers, put the page in the section's first bullet, e.g. `(pp. 20–23)`.
- **Don't narrate the book** ("the author then explains…"); write the content itself.
- **Translated/Arabic books:** follow the book's transliteration; keep the translator's choices of English terms and put the Arabic in the callout.

### Arabic

- **`[!term]`**: each technical term the author defines or glosses, where first taught; title is transliteration, em dash, Arabic script; body is the literal then technical meaning as this author gives it. A passing use is only italic transliteration.
- **`[!arabic]`**: Qurʾān, ḥadīth, matn lines, poetry and duʿāʾ the book quotes, Arabic only, with the English as a normal line beneath it with its reference. If the source text has the Arabic, copy it from the source. Otherwise write it from memory only when certain of the wording (Qurʾān, well-known ḥadīth); else give the sense in English and mark `(?)`. Never invent Arabic.
- **`[!cite]`**: quotations from scholars or books, given in English.
- **OCR damage**: fix mis-readings you are confident of silently; otherwise write your best reading followed by `(?)`.

## Step 3: book outline, terms, links

After the chapter notes exist (the session does this, from the finished notes):

- **Book outline** `00 <Title> Outline.md` from the vault's `New Book Outline` template: `type: book-outline`, `book_name`, `chapters` (count), `author`, `completion_date` (the day the last chapter note passed `check`; leave it blank if any chapter was not fully read), `links`, and a `## MOC` list of every note in the folder in order, plus a `## Contents` list with the book's page numbers when known. Never leave an outline stub behind.
- **Terms note** `Key Terms - <Title>.md` (`type: index`): under one heading per chapter, linked to its note, every `[!term]` callout copied in the order taught.
- **Links.** Wikilink the first mention of scholars, texts and concepts that have notes in the vault; never link to notes that don't exist. Chapter notes link to the outline and to the next/previous chapter only if siblings do so.
- **Check.** Run the vault's link checker (`python3 .claude/scripts/vault.py check` in ilm-vault); the unresolved-link count must not go up.
- **TODO.md.** If the book is on `~/Workspace/TODO.md`, tick it off with the date when finished and checked, as that file's rules say; mention in the reply that you changed it.

## Report

State: the structure used (and any `--chapter-level`/`--pattern`), each chapter note's path with its section count and note-to-chapter word ratio, any chapter not fully read, front matter or back matter left out, and any `(?)` readings or OCR damage the user may want to confirm. Never overwrite an existing file: if one exists, say so and save under a new name. The user commits from VS Code, so leave changes uncommitted.
