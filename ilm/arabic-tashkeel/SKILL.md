---
name: arabic-tashkeel
description: Add the missing tashkeel (harakat, sukun, shadda, tanwin, case endings) and diacritics to Arabic text, whether prose, poetry, a matn or a single line, given as pasted text, a file, or a folder of vault notes. Use whenever the user asks to add tashkeel, harakat, vowels or diacritics to Arabic, or to vocalise it (تشكيل), including classical poems already filed in ilm-vault. It only adds marks; it never translates, corrects spelling or rewrites.
---

# Arabic tashkeel

Add every missing mark to Arabic text and change nothing else. A script enforces the second half; the first needs real judgment of grammar, so it goes to Opus.

## 1. Get the text into files

Pasted text goes into a `.txt` file in the scratchpad, copied exactly. Files and folders are used where they are.

```bash
python3 -I scripts/tashkeel.py list <file or folder>... > todo.json
```

It returns the lines to vocalise by line number: those in `[!arabic]` callouts if a note has them, otherwise every line containing Arabic. Files already vocalised are left out.

## 2. Vocalise with Opus

Give the lines to Agent subagents with `model: "opus"`, about 150 lines each (the user asked for this, so spawning them is expected). Each agent writes `vocalised-<n>.json` as `{"<file>": {"lines": {"<line number>": "..."}, "notes": [...]}}`, with these rules:

- Mark every letter that takes a mark, including the case and mood endings.
- Add marks only. Letters, hamzas, dots, spacing and punctuation stay as they are, and marks already there stay even when they look wrong.
- Read each sentence for its grammar before marking endings. In verse, read each line against the meter and let it decide between readings the grammar allows.
- Qurʾan and hadith quotations take their established reading.
- In colloquial or muwashshah lines, mark them as they are said or sung; do not force classical endings onto dialect.
- Put in `notes` every doubtful reading, suspected misprint, missing hamza or dot, wrong existing mark and line that will not scan, as "Line N: …", starting with Latin letters.

## 3. Apply and check

```bash
python3 -I scripts/tashkeel.py apply vocalised-<n>.json --model <model id>            # new "<name> (tashkeel)" file
python3 -I scripts/tashkeel.py apply vocalised-<n>.json --model <model id> --in-place # edit the note itself
```

Use the default copy unless the user asks for the notes themselves to be updated; poem notes in ilm-vault are updated `--in-place`, which keeps the old lines in a collapsed callout at the end of the note. A refused file means the text was altered: send it back to the agent with the message, never edit it past the check.

For pasted text, reply with the vocalised text from the file, then the doubtful readings.

A passing check proves the text was not altered, not that the marks are right. Say the result is unreviewed and give the number of doubtful readings.
