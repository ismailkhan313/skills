---
name: arabic-tashkeel
description: Add the missing tashkeel (harakat, sukun, shadda, tanwin, case endings) and diacritics to Arabic text, whether prose, poetry, a matn or a single line, given as pasted text, a file, or a folder of vault notes. Use whenever the user asks to add tashkeel, harakat, vowels or diacritics to Arabic, or to vocalise it (تشكيل), including classical poems already filed in ilm-vault. It only adds marks; it never translates, corrects spelling or rewrites.
---

# Arabic tashkeel

Add every missing mark to Arabic text and change nothing else. A script enforces the second half; the first needs real judgment of grammar, so it goes to Opus.

## Do what was asked, and count the cost

Vocalising spends a lot of tokens: about 100,000 agent tokens for every 150 lines.

- Deliver the marks and nothing else: no review file, list of concerns, or commentary on the text, unless the user asks for it.
- Before starting more than one agent, tell the user the number of lines, agents and rough tokens, and wait for a yes.
- Never redo vocalised text on your own judgment. After a correction or a changed rule, first reuse what exists (a script edit, or git to restore an earlier version), then ask before running any agent again, saying what it would redo and roughly what it costs.
- If the request can be read two ways and the readings differ in cost or in what changes in the notes, ask first.

## 1. Get the text into files

Pasted text goes into a `.txt` file in the scratchpad, copied exactly. Files and folders are used where they are.

```bash
python3 -I scripts/tashkeel.py list <file or folder>... > todo.json
```

It returns the lines to vocalise by line number: those in `[!arabic]` callouts if a note has them, otherwise every line containing Arabic. Files already vocalised are left out.

## 2. Vocalise with Opus

**The text as given is final and correct.** The user wants marks, not an editor: a word that looks misprinted, ungrammatical or unmetrical is still the word. Nobody suggests another word or spelling, neither in a file nor in the reply, and no vowel is chosen for a word other than the one on the page.

Give the lines to Agent subagents with `model: "opus"`, about 150 lines each once the run is agreed as above. Each agent writes `vocalised-<n>.json` as `{"<file>": {"lines": {"<line number>": "..."}}}`, with these rules, the paragraph above included in its prompt:

- Mark every letter that takes a mark, including the case and mood endings.
- Add marks only. Letters, hamzas, dots, spacing and punctuation stay as they are, and so do marks already there.
- Read each sentence for its grammar before marking endings. In verse, read each line against the meter and let it decide between readings of the letters as they stand.
- Qurʾan and hadith quotations take their established reading where the letters are the same.
- In colloquial or muwashshah lines, mark them as they are said or sung; do not force classical endings onto dialect.
- Where the letters as written allow no sensible reading, mark what can be read and leave the rest bare.
- Return the lines only: no notes, corrections or comments on the text, in the file or in the final report.

## 3. Apply and check

```bash
python3 -I scripts/tashkeel.py apply vocalised-<n>.json --model <model id>            # new "<name> (tashkeel)" file
python3 -I scripts/tashkeel.py apply vocalised-<n>.json --model <model id> --in-place # edit the note itself
```

Use the default copy unless the user asks for the notes themselves to be updated; poem notes in ilm-vault are updated `--in-place`, which keeps the old lines in a collapsed callout at the end of the note. A refused file means the text was altered: send it back to the agent with the message, never edit it past the check.

For pasted text, reply with the vocalised text from the file.

A passing check proves the text was not altered, not that the marks are right. Say the result is unreviewed.
