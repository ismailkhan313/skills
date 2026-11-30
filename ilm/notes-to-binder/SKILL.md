---
name: notes-to-binder
description: Typeset an ilm-vault course (its course outline plus lesson notes) as a minimal, printable PDF for the user's ring binder, with cover, contents, one section per lesson, styled callouts and Arabic, using the binder template in ~/Workspace/publishing-engine. The PDF goes to ~/Workspace/publications/binder/. Use when asked to print, typeset, publish, make a PDF of, or "binder" a course's notes or some of its lessons from ilm-vault.
---

# Notes to binder

The engine lives in `~/Workspace/publishing-engine`, and this skill only drives it. The PDF is for printing and filing, and is reread on paper.

- `templates/binder/binder.typ` is the design.
- `templates/binder/binder.lua` maps Obsidian markup to it.
- `scripts/binder.py` assembles a course and compiles it.

Never edit the vault notes to make a build work. Fix the engine, or report the note.

## Steps

1. **Find the course folder** in `~/Workspace/ilm-vault`. It holds `00 <Course> Course Outline.md` and lessons named `NN <Title>.md`. If more than one folder matches the user's words, ask which one.
2. **Check the outline's frontmatter.** The cover prints these fields:
   - `course_name`
   - `institute` or `source`
   - `term`, written as e.g. `fall25` and printed as "Fall 2025"
   - `lessons`
   - `instructor`
   - `matn` (printed as "Text studied")
   - `completion_date`

   Tell the user which fields are blank, but don't fill them in yourself. The description is the outline's text before its first `##`. A `## Recordings` section becomes a closing "Notes on the recordings" section.
3. **Build** from the engine folder:

   ```
   make binder COURSE="<course folder>"                 # whole course
   make binder COURSE="<course folder>" LESSONS=1,4-6   # some lessons
   python3 scripts/binder.py "<course folder>" --duplex # double-sided printing
   ```

   `--duplex` alternates the 1.5″ punch margin between left and right pages. The default suits single-sided printing. A different destination takes `-o <path>`.
4. **Look at it.** Render a few pages to PNG in the scratchpad and view them:

   ```
   typst compile --font-path fonts _output/binder/<slug>/main.typ "<scratchpad>/p-{0p}.png" --ppi 70 --pages 1-4
   ```

   Look at the cover, the contents, the first page of a lesson, and any page with callouts or Arabic. Check that:
   - nothing overflows its box;
   - Arabic shapes correctly and runs right to left;
   - no raw markup like `[!term]`, `<br>` or `\` shows.
5. **Report:**
   - the PDF path and its page count;
   - which lessons are included;
   - the blank cover fields;
   - anything that rendered badly, with the note it came from.

## What the template handles

| In the note | In print |
|---|---|
| `> [!summary] Main concepts` | Box with a navy rule under the lesson title |
| `> [!term] Name — عربي` | Bordered entry: transliteration on the left, Arabic on the right, definition below |
| `> [!arabic]` | Centred, larger Arabic |
| `> [!slide]` | Pale grey "SLIDE" panel |
| `> [!cite] Source` | Thin left rule, with the source in small capitals above |
| `> [!quote] Reference` | Indented italic, with "— Reference" below on the right |
| `> [!poetry]` | Centred italic lines, with the line and stanza breaks kept |
| any other callout | Indented aside, with its title as a small label |
| `[[Note\|Title]]` | Plain text (paper has no links) |

Two more conventions:

- **Lesson titles** come from the file name. Text after the first " - " becomes the subtitle. File names carry no diacritics, so the titles don't either.
- **Running header and contents:** the running header shows the course and lesson number. The contents page lists each lesson with its subtitle and page number.

## When something breaks

- **Typst error:** it names a line in `_output/binder/<slug>/lesson-NN.typ`, which is the Pandoc output for lesson NN. Find the markup that produced it in the note, then fix `binder.lua` or the callout rewrite in `binder.py`.
- **A new callout type, or a style change:** edit `binder.typ` and `binder.lua`. Then add an example to `templates/binder/sample/` and preview it:

  ```
  python3 scripts/binder.py templates/binder/sample -o "<scratchpad>/sample.pdf"
  ```

  Ask the user before changing the look of an existing element.
