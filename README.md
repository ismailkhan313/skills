# skills

A collection of [Claude Skills](https://docs.claude.com/en/docs/claude-code/skills) — picked up from other repos or written from scratch.

## Skills

| Skill | What it does | Source |
| --- | --- | --- |
| [ilm/calibre-lookup](ilm/calibre-lookup) | Finds a book in the Calibre library (read-only via metadata.db), searches its full text for a topic, and answers with page citations, with no conversion needed; uses Calibre's full-text index to find which books mention a topic | own |
| [ilm/calibre-import](ilm/calibre-import) | Imports books from `~/Workspace/library-inbox` into the Calibre library: reads each title page, checks for duplicates, gets approval of a metadata table, adds via calibredb, and files the originals | own |
| [ilm/calibre-to-markdown](ilm/calibre-to-markdown) | Converts a Calibre book (text PDF, Arabic or English scan, EPUB) into one Markdown file of the whole book with chapter headings and page markers, via text layer, tesseract, or page-by-page vision transcription | own |
| [ilm/arabic-poem-interlinear](ilm/arabic-poem-interlinear) | Turns a classical Arabic poem into a hyper-literal English interlinear draft in three script-checked stages (word-by-word parse with Lisan al-ʿArab senses, Sufi technical gloss sourced first from the marifah-wiki and raw-sources, then insider works on Shamela, with Lane beside the classical lexicons, then the interlinear), and files poems pasted from aldiwan.net into ilm-vault sources | own |
| [ilm/arabic-poem-renderings](ilm/arabic-poem-renderings) | Turns an Arabic poem's interlinear draft into five English renderings (side-by-side English–Arabic; measured, after Arberry/Nicholson; Shadhili devotional; after Martin Lings, from a cited profile of his method; with commentary from the Sufi masters), then has an independent subagent audit them against the parse for added imagery, dropped nuance and flattened Sufi terms, and logs a revision for every error; stages 4–5 after arabic-poem-interlinear | own |
| [ilm/poet-to-vault](ilm/poet-to-vault) | Collects all of a poet's poems from a website through Chrome and files them in ilm-vault, one note per poem, with a script that never overwrites and checks the Arabic line for line; no translation | own |
| [ilm/arabic-tashkeel](ilm/arabic-tashkeel) | Adds the missing tashkeel to any Arabic text (pasted, file or folder of notes) with Opus agents, with a script that rejects any change beyond added marks | own |
| [ilm/book-to-chapter-notes](ilm/book-to-chapter-notes) | Turns a book (.txt/.md) into Obsidian notes, one per chapter with a heading and notes for every section heading, plus outline and terms; a script maps the structure, serves every chunk and checks coverage | own |
| [ilm/clean-pdf-text](ilm/clean-pdf-text) | Cleans a PDF's text (from the clipboard, a .txt, or straight from the PDF in true reading order via word coordinates): Opus agents repair garbled transliteration and OCR damage under a per-book style sheet, every non-certain repair is logged into a separate review note, two-column indexes are read column by column, and the book is saved as Markdown in `library-inbox`; precursor to book-to-chapter-notes | own |
| [commit](commit) | Commits and pushes every git repo under `~/Workspace` with uncommitted or unpushed changes, ignoring generated clutter, then reports a table | own |
| [excalidraw-diagram](excalidraw-diagram) | Generates `.excalidraw` diagram JSON that argues visually, with a Playwright render loop for self-validation | [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill) |
| [ilm/merge-lecture-notes](ilm/merge-lecture-notes) | Combines the full text of several lecture-note files into one Markdown document, verbatim and in lecture order, via a script that checks word counts | own |
| [ilm/notes-to-binder](ilm/notes-to-binder) | Typesets an ilm-vault course (outline + lesson notes) as a minimal printable binder PDF through the publishing-engine binder template, saved to `~/Workspace/publications/binder/` | own |
| [ilm/translate-arabic-notes](ilm/translate-arabic-notes) | Translates Arabic lecture or study notes into a faithful, complete English Markdown file saved beside the original | own |
| [ilm/wise-lecture-downloader](ilm/wise-lecture-downloader) | Downloads every lecture video of a WISE course (SCORM packages with Google Drive embeds) into one folder named by lecture and part: finds the Drive IDs through the logged-in Chrome tab, then downloads with curl in the background, stopping cleanly on Drive's quota limit | own |
| [mattpocock/](mattpocock) *(37 skills)* | Matt Pocock's full collection — TDD, code review, debugging, domain modelling, writing workflows, TypeScript setup | [mattpocock/skills](https://github.com/mattpocock/skills) |

Full provenance for imported skills (upstream repo, license, import date, whether it's been forked) lives in [SOURCES.md](SOURCES.md).

## Structure

Each skill is a folder at the repo root containing a `SKILL.md` (plus any supporting files it needs):

```
.
├── some-skill/
│   └── SKILL.md
├── another-skill/
│   ├── SKILL.md
│   └── references/
├── ilm/                 # my own skills for Islamic studies and metaphysics research
│   └── calibre-to-markdown/ …
└── mattpocock/          # an imported collection, kept together under its author
    ├── tdd/
    │   └── SKILL.md
    └── ...
```

Flat at the root — no `skills/` wrapper, no `own/` vs `vendored/` split; ownership is tracked in `SOURCES.md`, not in the directory tree. That way the repo itself is a skills directory. Two exceptions: `mattpocock/`, a whole upstream collection kept in its own folder so the 37 skills stay identifiable as his; and `ilm/`, my own skills for Islamic studies and metaphysics research, grouped by area of work.

## Adding a skill

- **From elsewhere:** copy the folder to the repo root unmodified, add a row to the table above with the source repo, and add an entry to [SOURCES.md](SOURCES.md).
- **New:** create `<name>/SKILL.md` (or `ilm/<name>/SKILL.md` for Islamic studies and metaphysics work) describing what it does and when to use it, and add a row above with `own`.

See [CLAUDE.md](CLAUDE.md) for the full rules an agent should follow when adding, importing, or forking a skill.

## Using these skills

Symlink or copy the ones you want into a project's `.claude/skills/` directory, or point your Claude Code config at this repo.
