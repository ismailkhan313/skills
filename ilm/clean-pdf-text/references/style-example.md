# Example style sheet (from The Degrees of the Soul, al-Shabrawi): copy and adapt for each book; the book-specific parts are the title, headings, transliteration examples and damage map

Source: the text layer of a 92-page scanned PDF, badly OCR-damaged. NO page images may be used.

## What changed from v1 (read this first)
v1 took the layer's stored order as reading order. That was WRONG: the PDF stores page blocks out of order. The raw text you now have was rebuilt **from word coordinates**: lines grouped by vertical position, sorted top to bottom, words left to right, pages in page order. **The order of the text you receive is the book's true order. Do not move, reorder or "repair the order" of anything.** The old structural fixes (displaced chapter headings, contents reversed, stray hadith tails, "Afterword" tokens) should no longer be needed. If something still looks out of order or discontinuous, keep it where it is, mark the spot `[?]` and report it in your rules file; never move text.
A previous, wrongly ordered cleaning exists at `prior_clean_WRONG_ORDER.md` in the work folder. You may grep it to see how a damaged word was read before, but only as a hint: it contains guesses, and the raw text decides.

## Decision (user, 2026-12-04)
No vision. Restore what the layer lost, from context and your own knowledge, and LOG every non-routine repair. Anything not restorable with reasonable confidence stays as it is, followed by `[?]`. Never invent the author's sentence to fill a gap.

## Layout hints in the raw text
- A blank line marks a paragraph start *detected from the page layout* (first-line indent, or a full line that stopped well short of the right margin). In clean stretches this is reliable. In damaged stretches (fragment lines of one or two words) it is noisy: a blank line there may be spurious, and a real break may be missing. You make the final paragraph decision: join spurious breaks, split a block only where an indent/topic shift clearly shows (log splits P). Paragraphs continue across page breaks (pages are joined with a single newline).
- Running headers (`SHA YKH AL-SHABRA WI`, `THE DEGREES OF THE SOUL`, the section headers of the front matter) and bare page numbers were mostly removed already; remove any that remain, and log one line per kind.
- The contents page now shows page numbers in the layer's own column order; tidy it into reading order lines `- Title: page` (page numbers as in the layer; repair damaged digits from the sequence: vii, 1, 5, 20, 29, 36, 48, 53, 56, 59, 61, 65, 73).

## What the damage looks like
- `~` for a letter: `~ave`=have, `patt~m`=pattern, `~hich`=which, `an~`=and, `th~ir`=their, `Lor~`=Lord. Also `?` `'` `_` `,` standing for a letter or pair (`t?`=to, `~t`=that).
- Letters or pairs dropped: `survrv`=survival, `onentalists`=orientalists, `musr`=must, `relat1on`=relation, `15·`=is. Words glued (`requitingHisservantsfortheirworks`) or split (`T RA N S L A T O R' S`). Debris lines of one or two stray characters are scattered letters of damaged words: use them as evidence when rebuilding the word; otherwise drop them (log).
- Diacritics are absent: `badith`/`hadith`=ḥadīth, `Sanusi`=Sanūsī, `ijma`=ijmāʿ, `umm`=imām (check context), ʿayn appears as `'` or `c` or `<` or `‘`.
- Superscript note numbers got glued to words or turned into punctuation (`Sanūsī26`, `gasping.'25`, `Hibbarr'?`).

## Transliteration scheme (the book's: ʿayn ʿ, hamza ʾ, macrons, dotted emphatics)
ā ī ū ḥ ṣ ḍ ṭ ẓ ʿ ʾ; digraphs plain: kh gh dh sh th. As printed: ḥadīth/ḥadīths, Sanūsī, ijmāʿ, tamkīn, adab.
- Restore diacritics on transliterated Arabic **terms, personal names and book titles**: bracketed terms after English glosses (`courtesy [adab]`, `mastery [tamkin]`→`[tamkīn]`), scholars (`al-Sanūsī`, `Ibn Ḥibbān`, `al-Ghazālī`, `Ibn ʿAṭāʾ Allāh`, `Abū Ḥanīfa`), titles.
- Leave unaccented what the book treats as English: Sufi, Sufism, Islam, Muslim, Qur'an (straight apostrophe as in the layer), sunna, Shaykh before a name, wayfarer, Paradise, God.
- If unsure whether the book would print a diacritic on a form, use the standard scholarly transliteration and log `P`.
- `al-` lower-case with hyphen mid-sentence (`al-Sanūsī`), `Al-` at the start of a sentence.
- Where you cannot tell which person or term is meant, restore only what context proves, log `G`, mark `[?]`.
- Qurʾān references in brackets (`[6:160]`) stay exactly as the layer has them. If a digit is damaged and you are sure which verse is meant, restore it, log `G`, mark `[?]`. **Do not "correct" a reference the layer shows legibly, even if you believe the book's number is wrong**: keep it and say so in your rules file.

## Footnote numbers
Note numbers run upward through the book. A number glued to the end of a word or after closing punctuation, in sequence with its neighbours, becomes `<sup>26</sup>`. A damaged number inferred from the sequence: `<sup>26</sup>[?]`, log `G`. Never convert a number you cannot tell from a quantity or date. In the Translator's Notes section, notes are numbered entries: one per paragraph, `26. text`.

## Headings (apply only where the heading text is really in your chunk)
`# The Degrees of the Soul: Spiritual Stations on the Sufi Path` once, after the title-page lines. `##` for each of: Copyright · Contents · Translator's Introduction · Author's Prologue · Author's Introduction · Chapter One: The Inciting Soul · Chapter Two: The Reproachful Soul · Chapter Three: The Inspired Soul · Chapter Four: The Serene Soul · Chapter Five: The Contented Soul · Chapter Six: The Soul Found Pleasing · Chapter Seven: The Perfect Soul · Afterword · Translator's Notes · Index · Also Available. Write chapter headings as `## Chapter One: The Inciting Soul` (title case, the contents list's wording). The chapter's subtitle line ("The Inciting Soul: Its wayfaring, world, location, state, wārid, attributes…") stays as a plain paragraph under it, then the summary lines ("Its wayfaring is…").
The Author's Introduction is headed `## Author's Introduction: Containing an encouragement to take the path of Sufism, expounding the merits of the Path, and how to free oneself of vices` **if its heading text is in the layer**; if it is not in your chunk, add nothing (the session places it from the contents page and page positions).
`###` for the author's own section titles: short title-like lines on their own line, sometimes followed by a bracketed Arabic term (e.g. `Talking excessively [kathrat al-kalām]`, `Levity [mizāḥ]`, `Bad character [sūʾ al-khuluq]`). Mark a line a heading only when it is clearly a title; keep its printed wording, glosses restored. `####` for sub-subsections.
Index: one entry per line; tidy what is legible, mark unreadable entries `[?]`, never rebuild entries from memory.

## Arabic script
The layer has no Arabic script (transliteration only). Add none.

## Log format (`log_NNN.tsv`, tab-separated, no header): `original<TAB>repaired<TAB>~6 words of context<TAB>confidence`
`C` certain, `P` probable, `G` guess (also `[?]` in the text), `U` unrestored (kept, `[?]`). Routine one-letter fixes may be grouped by distinct original (`×7` in the context column). Restored diacritic forms: one line per distinct form with a count. Header/page-number removals: one line per kind. Paragraph joins/splits: one line per kind with a count.

## Rules file (`rules_NNN.md`)
After the chunk, write a short note listing every quirk you met that this style sheet does not cover or got wrong, and the rule you applied (or propose) for it. Also list every place where you kept something exactly as the layer has it although you believe it is wrong (a verse reference, a name), and any place where the order looks discontinuous. Plain bullets; empty file if nothing.
