---
name: wise-exam-answerer
description: Answer WISE University quiz or exam questions using the course's transcripts in the ilm-vault Transcripts folder. The user names one WISE course, then sends questions; read every transcript file of that course and reply with only the most correct answer for each question, no explanation. Use when the user says they are taking a WISE quiz or test, names a WISE course and says "here are the questions", or asks to answer questions from a WISE course's transcripts.
---

# WISE exam answerer

The user names a WISE University course, then sends questions. Answer each from that course's transcripts. **Reply with the answer only. No explanation, reasoning, quotes, file names or caveats.**

## Steps

1. **Find the course folder.** Transcripts live at `~/Workspace/ilm-vault/98 Sources/Transcripts/`, one folder per course, named like `Science of Hadith (WISE University)`. List the WISE ones with:
   `find ~/Workspace/ilm-vault/"98 Sources/Transcripts" -maxdepth 3 -type d -iname "*WISE*"`
   Match the user's course name to one folder. If two folders could fit, ask which; otherwise do not ask.
2. **Read every transcript file in the folder** (all `.txt`/`.md`, in numeric lecture order), in full, before the first question. A course is about 60–100k words, so read in a few large batches. Do not answer from a keyword search alone; a question's answer may sit in a different lecture from where its keywords first appear. Read once per course and reuse it for later questions in the same conversation; only re-read if the user names a different course.
3. **Take the questions.** The user may send them all at once or in turn. Handle multiple choice, true/false, fill-in-the-blank and short-answer.
4. **Answer from the transcripts.** The transcripts are speech-to-text and may garble Arabic terms and names; read through the garbling to the intended word. If the transcripts do not settle a question, give the best answer from general knowledge of the subject and mark it with `(?)`.
5. **Format.** One line per question, numbered as the user numbered them:
   - Multiple choice: the letter and the option text, e.g. `3. B) Mutawatir`
   - True/false: `True` or `False`
   - Fill-in-the-blank or short answer: the word or shortest correct phrase.
   - "Select all that apply": every correct option, comma-separated.
   Nothing else in the reply.

## Rules

- Answer only. If the user wants a reason, they will ask for it after.
- Prefer what the lecturer said over a textbook version when they differ; the exam is marked against the lectures.
- Read-only: never edit, move or create files in the vault.
- Never invent a source. `(?)` is the only hedge allowed.
