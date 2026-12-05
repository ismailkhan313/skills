---
name: clean-pdf-text
description: Clean up text taken out of a PDF — copied from the clipboard, saved as a .txt, or read straight from the PDF's text layer — in the book's true reading order; repair garbled transliteration and diacritics, broken words, hyphenation, hard wraps, running headers and page numbers; mark up chapter and section headings; and save the cleaned book as Markdown in ~/Workspace/library-inbox with a separate review note of every uncertain repair. Use when the user says they will paste or have copied a PDF's text, or asks to pull a PDF from Calibre and clean its text, or wants a book "cleaned up", "fixed", "reformatted" or "made readable", or prepared as a precursor to book-to-chapter-notes.
---

# Clean PDF text

Precursor to `book-to-chapter-notes`. Input: a book's PDF text (usually a translated Islamic-studies book with transliteration). Output: one clean Markdown file of the **entire** book in `~/Workspace/library-inbox/`, plus a **review note** listing every repair that is not certain.

**Repair, never rewrite.** Fix what the copy or OCR process broke. Do not paraphrase, summarise, translate, modernise, correct the author, or add anything the author did not write.

**No vision (the user's decision, 2026-12-04).** Never read page images to repair a text; work from the text layer alone. Where it lost letters, words or diacritics, restore them from context and your own knowledge of the names, terms, ḥadīth and Qurʾān involved, and **log every repair** so the user can check it. A word you cannot restore with reasonable confidence stays as it is with `[?]`. Where whole words are missing, keep the surviving words and mark the gap `[?]`; never invent the author's sentence.

**Model: Opus does the cleaning** (the user's decision, 2026-12-04, after Sonnet's pass went wrong). One Opus agent per chunk (`model: "opus"`). Sonnet may only do mechanical jobs (e.g. choosing paragraph breaks from numbered sentences). If you are the agent given a chunk, clean it yourself and spawn nothing.

## Step 1: get the text, in reading order

**From a PDF (a Calibre book, or a path):** never use the stored text order. An OCR'd PDF often stores a page's text blocks out of order (the bottom block first, the top block last, headings displaced) and the stored order is not the reading order. Use the coordinates:

```
uv run --with pymupdf python ~/.claude/skills/clean-pdf-text/scripts/pdf_text.py "<pdf>" "<scratch>/raw.txt" [PAGE_TO_PRINT] [--two-col-pages=88-91]
```

It groups every word into lines by vertical position, sorts lines top to bottom and words left to right, marks paragraph starts from the layout (first-line indent, or a full line that stops short), and joins pages in order, so paragraphs continue across page breaks. In a Calibre library, find the PDF with `uv run ~/.claude/skills/calibre-to-markdown/scripts/book2md.py find "<title>"` and `probe <id>` (it prints the source path; if the text layer is clean and well-ordered you may not need this skill at all). **Check the order before going on**: print a few pages, and spot-check where sections change (a heading must be followed by its own text). Pages of an index, glossary or bibliography in **two columns** go in `--two-col-pages=` (read the PDF's page numbers off the probe; the extractor then reads the left column, then the right). The index starts after the last page of the notes: check by printing the page before it.

**From the clipboard:** the user copies the text and says so; `python3 -I ~/.claude/skills/clean-pdf-text/scripts/prep.py clip "<scratch>/raw.txt"` saves it byte for byte (a book never needs to pass through chat). Clipboard text is in whatever order the viewer copied it; check it the same way.

**From a `.txt`:** copy it to scratch as `raw.txt`. The raw file is never edited afterwards.

Ask the user only what the text does not tell you: title, author, translator/editor, language (read them from the first lines first). The output name follows `library-inbox/CLAUDE.md`: `<Transliterated title> - <Author>.md` for an ordinary English book (`(Arabic)` or `(English Summary)` tags where that file says), plain ASCII. It must not already exist in the inbox or `_imported/`; never overwrite.

## Step 2: mechanical pass

```
python3 -I ~/.claude/skills/clean-pdf-text/scripts/prep.py clean "<scratch>/raw.txt" "<scratch>/work"
```

Fixes layout only: ligatures, soft hyphens, odd spaces, line-end hyphenation, hard wraps rejoined, repeated running headers and bare page numbers removed, blank lines collapsed; then splits the text into `work/chunks/in_NNN.md` (about 3,500 words, on paragraph breaks). **Read `work/dropped.txt`** (every removed line, counted); a pattern there that is real content means the script's threshold needs fixing. Skim the start, middle and end of `mech.md`.

## Step 3: style sheet (before any chunk is edited)

Copy the style sheet of an earlier book as the starting point (`~/Workspace/skills/ilm/clean-pdf-text/references/style-example.md`) and adapt it, then save it as `work/style.md`. It must say, for this book:

- **Reading order**: that the raw text is already in true order and nothing may be moved (Step 1), and that a previous cleaning, if any, is only a hint.
- **The book's transliteration scheme** and which words it treats as English (left unaccented). Text layers strip diacritics, so the scheme is the printed book's: take it from the layer's surviving marks and the front matter, and ask the user if unsure. Restore diacritics on transliterated **terms, personal names and book titles**.
- **A damage map** (each broken glyph or pattern and what it stands for, with at least two examples from the text) and **standard spellings** of recurring names, terms and formulae (the shahāda, the Names of God, the Prophet's blessings), decided once for the whole book.
- **Heading convention** from the book's contents page: `#` book title, `##` front matter, chapters and back matter, `###` the author's section titles, `####` below. The contents page gives the chapter list and its page numbers.
- **Log format** and **rules-file** instructions (below).

Show the user the style sheet's decisions and the chapter list, and say what is still uncertain.

## Step 4: clean the chunks (Opus, one agent per chunk, about five at a time)

Each agent reads `style.md` and its chunk completely, then writes `out_NNN.md`, `log_NNN.tsv` and `rules_NNN.md` in `work/chunks/`. The rules every agent works under:

- **No reordering.** Pieces of one damaged *printed line* that the coordinate rebuild split into sub-lines (word fragments, letters on a slightly different baseline) are merged back into their word, and a whole word may be put back into its slot **within the same printed line, or one line away when the sentence plainly requires it** ("is never complete"); log it `P`. Nothing else moves. If something still looks discontinuous, keep it where it is, mark the spot `[?]` and say so in the rules file.
- **Headings** that the layer glued to the end of the previous paragraph ("…grants success. Chapter Three") are split off into their own heading line. The chapter's subtitle lines become one paragraph under it.
- **Paragraphs.** Blank lines in the raw text are layout hints: reliable in clean stretches, noisy in damaged ones. The agent decides: join spurious breaks, split only where an indent or topic shift clearly shows (log it).
- **Footnote numbers** become `<sup>n</sup>`. Numbers repeat in some books when a person is mentioned again; keep what the layer shows and do not renumber. A damaged number read from the sequence is `<sup>n</sup>[?]`.
- **Legible numbers are not corrected**: a Qurʾān reference or date that reads clearly stays as printed even if the agent believes the book is wrong; the rules file lists it, and it goes in the review note.
- **Capitals** (title-page and signature lines) stay plain capitals; mixed-case lines follow the transliteration rule.
- **A passage the OCR printed twice** is kept once (the clearer copy, merged where the other reads better); log it `P` and name it in the rules file. That is the only case where text may be dropped besides headers, page numbers and debris.
- **Whole-word gaps** stay as gaps. A confident guess from surviving letters is allowed and marked (`G`, `[?]`); a reading the agent is sure of from surviving letters plus the book's own parallel (the index, a note) is `P`.
- **Log** (`log_NNN.tsv`, tab-separated, no header): `original<TAB>repaired<TAB>~6 words of context<TAB>confidence`; `C` certain, `P` probable, `G` guess (also `[?]` in the text), `U` unrestored (kept, `[?]`). Routine fixes grouped by form with `×n`; diacritic forms once each; headers/page numbers by kind; paragraph joins/splits by kind.
- **Rules file**: every quirk the style sheet does not cover or got wrong, every place something was kept as printed although believed wrong, and every discontinuity in the order.
- The Sonnet failure to remember: its pass on this task reordered nothing but trusted a scrambled layer order, and one chunk was repeatedly blocked by the content filter (split such a chunk in four and retry).

After each batch run `prep.py verify "<scratch>/work" 0.12` (word counts within ±12%; the text-layer damage is why 4% is too strict). Read the agents' rules files and fold the new rules back into `style.md` before the next batch.

## Step 5: index and other two-column sections

A two-column index read row by row interleaves its columns. Extract it separately in column order (`pdf_text.py … --two-col-pages=`, or the `two_col_text` function for a page range) and have one Opus agent clean it (`## Index`, one entry per line as a bullet, wrapped entries joined, page numbers repaired, nothing re-sorted or rebuilt from memory); then replace the interleaved index from the chunk outputs with that.

## Step 6: assemble, review note, save, report

1. **Assemble.** Join the chunk outputs in order. A chunk that ends mid-sentence (no closing punctuation) is joined to the next with a space, not a blank line (`prep.py assemble` does this). Never overwrite; write to the inbox only once everything below passes.
2. **Check the map and the order.** Run `python3 -I ~/.claude/skills/book-to-chapter-notes/scripts/book.py map "<file>"` and compare the chapter list, with its word counts, to the contents page (page numbers × ~330 words a page is a useful sanity check). Spot-check the places where an earlier cleaning went wrong. Count the `[?]` marks and `grep` for leftover damage (`~`, `ﬁ`, stray `^`).
3. **Review note.** Build one note from all `log_*.tsv` files: ilm-vault `99 Meta/<Short title> - Text Cleaning Review.md` (`type: note`): a short "things to know" section (inserted headings, kept-as-printed items, dropped duplicates, moved words, index handling), then every `U` and `G` line first as `- [ ] original → repaired — context`, then `P`, then a count of `C`. It is a separate note; the cleaned text carries only the `[?]` marks. Add the follow-up to `TODO.md`.
4. **Report**: the saved path, the word counts, the chapter list with its sanity check, the review note's path with its `U`/`G`/`P`/`C` counts, anything the user has to confirm. The user commits from VS Code; leave changes uncommitted. The file can then go to `calibre-import` (the PDF may already be in Calibre) or `book-to-chapter-notes`.

## Scripts

- `scripts/pdf_text.py`: PDF → text in true reading order (geometry), paragraph hints, `--two-col-pages`.
- `scripts/prep.py`: `clip`, `clean`, `verify`, `assemble`, `long` and `breaks` (sentence-numbered paragraph splitting that cannot change the text).
