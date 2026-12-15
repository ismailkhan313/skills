# Formats

## parse.json

```json
{
  "poem": {"title": "…", "poet": "…", "meter": "al-Kamil", "rhyme": "ل", "source_file": "03 Islamic Studies/Poetry/…/….md"},
  "verses": [
    {
      "n": 1,
      "syntax": "Object اللهَ fronted before its verb قل for emphasis; …",
      "words": [
        {
          "i": 1,
          "hemistich": "sadr",
          "surface": "الِلّه",
          "vocalized": "اللهَ",
          "segments": ["اللهَ"],
          "root": "أ ل ه",
          "form": "proper noun",
          "pos": "noun",
          "irab": "accusative (mansub): object of قل, fronted",
          "gloss": "Allah",
          "alternatives": ["nominative اللهُ as a quoted word: say 'Allah'"],
          "tawriya": null,
          "candidate_term": false,
          "lexical_source": "general",
          "note": "source has a kasra slip; see the poem's Text notes"
        }
      ]
    }
  ]
}
```

- `i` counts from 1 across the whole verse, sadr then ʿajuz.
- `surface` is the word exactly as the source writes it; `check.py` compares it to the source with vowel marks ignored.
- `segments` splits clitics: `["وَ", "ذَرِ"]`, `["بِ", "عَقْلِ", "كَ"]`.
- `root` is spaced radicals, or `"—"` for particles and pronouns.
- `lexical_source` is a Shamela citation in Markdown (`[لسان العرب (١٣/ ٤٦٧)](https://shamela.ws/book/1687/…)`) or `"general"`.
- `tawriya`: `null`, or a sentence naming the two senses.

## gloss.json

```json
{
  "terms": [
    {
      "verse": 1,
      "words": [4],
      "outward": "al-wujud: existence, being found",
      "technical": "…",
      "citations": ["[التعريفات (ص ٢٥٠)](https://shamela.ws/book/7312/…) — «الوجود: …»"],
      "stance": ["compendium"],
      "status": "cited",
      "fits_context": "yes — the verse sets الوجود against الله as all that is other than Him",
      "note": ""
    }
  ],
  "verse_readings": [
    {"verse": 1, "reading": "Say 'Allah' and leave all existence, if you seek perfection.", "key_terms": ["الوجود", "كمال"]}
  ]
}
```

- `words` are `i` values from the same verse; a phrase term (لسان الحال) lists all its words.
- `status` is `cited` or `uncited`; an uncited term explains its reading in `note`.

## The translation note

The note reads: Profile, Literal translation, Renderings A–E, Word by word, Open questions. Stage 3 writes the literal translation, the word by word and the open questions; stage 4 adds the profile above the literal translation and the renderings below it. `stage` moves from `3-interlinear` to `4-renderings` to `5-audited`.

```markdown
---
created: YYYY-MM-DD
type: translation-draft
poet: <Poet>
source_poem: "[[<English title> (<Arabic title>)]]"
stage: 3-interlinear
tags:
  - islam/poetry
  - islam/sufism
  - personalities/<poet-tag>
---

# <English title> (<Arabic title>) — translation

Source: [[<English title> (<Arabic title>)]]. Meter <meter>, rhyme <letter>, <n> verses. Working files in this folder: `parse.json`, `gloss.json`.

## Literal translation

1. "Allah" — say! and leave existence and what it contained, if you are seeking the reaching of perfection.
2. …

## Word by word

Sources: <where the technical senses and word senses come from>

Conventions: [ ] supplied for English · { } technical sense · / alternatives · (?) uncertain

### Verse 1

> [!arabic]
> اللهَ قُلْ وَذَرِ الوُجُودَ وَما حَوَى … إِنْ كُنْتَ مُرْتاداً بُلُوغَ كَمالِ

| # | Arabic | Literal | Grammar |
|---|---|---|---|
| 1 | اللهَ | Allah | object, fronted |
| 2 | قُلْ | say! | imperative |

**Literal:** Allah — say! and leave existence and what it contained, if you are seeking the reaching of perfection.

**Layers:**
- **al-wujud** (الوجود): {all that exists other than God}. Sources: … (insider)
- **Syntax:** …

## Open questions

- <verse, the wording in question, what there is to settle>
```

- The table has exactly one row per parsed word, numbered by `i`, in Arabic order.
- `Grammar` is the short form of `irab`; the full parse stays in `parse.json`.
- Under **Layers**, list each glossed term of the verse with its cited definition, any tawriya, and the syntax note when it changes the English.
