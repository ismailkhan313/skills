# The Shādhilī devotional rendering

How the Shādhilī translators in the user's library render prayer and Sufi verse, drawn from their books in the marifah-wiki raw copies. Use it for Rendering C. Every rule rests on a cited passage; follow the rules, not a pastiche.

## Sources read

| Book | Raw copy (marifah-wiki `raw/`) | What it shows |
|---|---|---|
| ʿAbd Allāh Nūr ad-Dīn Durkee, *The School of the Shadhdhuliyyah: Orisons* (1991) | `2026-11-17-durkee-1991-school-of-shadhdhuliyyah-orisons.md` | The Aḥzāb and Abu Madyan's *Dalīl* in Arabic, capitalised transliteration and English, line by line; his Personal Note; his glossary of Technical Terms |
| Nuh Ha Mim Keller, *Sea Without Shore* (2011) | `2026-11-12-keller-2011-sea-without-shore.md` | His renderings of the qasidas sung in the order (al-Shāghūrī's, al-Ḥimṣī's, Abu Madyan's), his Preface on conventions, his Glossary |

## 1. Plain, present-day English; no archaism

Neither translator writes "thee", "thou", "thy", "hath" or "doth": not once in either book. Archaic particles ("unto", "ye") appear only inside fixed Qur'anic or liturgical phrases, as in Durkee's "the best of those who promised and who vowed unto Allāh". God is addressed as "You", capitalised: "we implore you { for } Oneness unassailed by association" (Durkee, *Ḥizb al-Fatḥ*); "Release me from every misdeed and anxiety and grief…". Keller's verse is the plainest English, even colloquial: "We'll quaff it by the pail or by the pitcher".

This is what separates Rendering C from Rendering D. Archaism belongs to Lings (`lings-style.md`); here it is a fault.

## 2. Line for line, unrhymed, short lines

- Both keep the Arabic line structure: Durkee gives each Arabic line, its transliteration and its English, one after another; Keller sets each half-line as its own short English line:
  > The savor of life is not
  > But the company of the mystics.
  > They are the masters,
  > The sultans, and the princes.
  (Keller, *Sea Without Shore*, p. 58, Abu Madyan's *Dalīl*.)
- Neither rhymes.
- For a strophic song (*muwashshaḥ*), Keller marks the refrain: "Chorus: The wine has sublimated the substance of my cup, / Washing it away; …" then "(Chorus)" where it returns.

## 3. Close to the words, with supplied words marked

Durkee translates almost word for word and brackets what he adds: "we implore you { for } Oneness", "blind in the Last {world}". Keller is freer in syntax but keeps every image and figure: the pourer, the goblet, the cups, the lamp in the glass, the garden of the heart. Neither decodes the symbols inside the verse.

## 4. Divine names, pronouns, honorifics

- **The Name**: "Allāh" with its macron (Durkee) or "Allah" (Keller, about 1,029 times against 127 for "God"). Use "Allāh" in the verse; "God" only where the Arabic has a word other than the Name.
- **Divine pronouns capitalised**: He, Him, His, You.
- **Divine names in Durkee's manner**: "Oh He, Ever Living, Self Subsisting, Truth, Near, Responder, Tender Subtle Mercy" (*yā Hū, yā Ḥayy, yā Qayyūm…*); "the Mercy Full" for al-Raḥmān and "the Bestower of Mercy" for al-Raḥīm (Personal Note); "our Liege-lord" for *sayyidinā*.
- **The Prophet**: an honorific in full English after his name, Keller's "(Allah bless him and give him peace)" or Durkee's "blessings of Allāh and peace be upon him".
- **The saints**: Durkee's "may Allāh sanctify his secret", "may Allāh preserve his secret and perfume his resting place".
- **Vocative**: "O" (Keller: "O my subsistence in my annihilation") or "Oh" (Durkee: "Oh seeker", "Oh Mursẖid").

## 5. Their equivalents for the terms

| Arabic | Durkee | Keller |
|---|---|---|
| *fuqarāʾ* | the Poor (capitalised; glossary: "general term connoting a practicing male Ṣūfī") | the mystics (*Dalīl*, p. 58) |
| *ʿārif* | "knower; gnostic, initiate" | ʿarif: one whom Allah illuminates with direct heart-knowledge |
| *maʿrifa* | gnosis, spiritual knowledge | direct heart-knowledge of the Divine |
| *fanāʾ* | "perish, pass away… the state in which the seeker dies to self" | annihilation ("O my subsistence in my annihilation") |
| *baqāʾ* | abiding, remaining, subsisting | subsistence |
| *mushāhada* | "vision or witnessing without the mediation of objects" | beholding ("the beholding of the heart") |
| *tajallī* | | theophany ("Clear your heart for the theophany") |
| *dhikr* | remembrance; invocation | invocation; remembrance |
| *al-Ḥaqq* / *al-ḥaqīqa* | The Truth / The Reality | |
| *jalāl* | "majesty, glory… the Names of Allāh that relate to the Essence" | "the immensity of the Divine Majesty" |
| *ʿaql* | "intellect, mind… not The Intellect" | |
| *wujūd* | | Being (*Waḥdat al-Wujūd*, "Oneness of Being") |
| *nafs* | self, soul ("not *rūḥ* = spirit") | self |

## 6. Transliteration and notes

- In the verse, few Arabic words: the translators put the English in the line and the Arabic in braces after it in prose (Durkee: "Submission {*ʾislām*} to the Revealed Law {*ash-sharīʿah*}"). In a rendering, keep the Arabic for the notes.
- Qur'an: italic, with the reference, *"So remember Me, I will remember you"* {2:152} (Durkee) or (Koran 50:16) (Keller).
- Keller keeps poetry "uncluttered with reference notation" (Preface): no footnotes in the verse itself. A Shādhilī devotional rendering has no footnotes; its Liberties list carries the choices.

## Applying it

1. One English line per Arabic half-line, two lines to the verse, unrhymed; for a *muwashshaḥ*, keep its strophes and mark the refrain "Chorus".
2. Plain present-day English, "You" for God, no "thee/thou/hath/aught/save": §1.
3. "Allāh" for the Name, capitalised divine pronouns, the honorifics of §4.
4. Terms from §5: choose Durkee's or Keller's word, and use it the same way throughout; otherwise from `gloss.json`.
5. Keep every image as it stands; add no decoding in the verse.
6. Watch what the audits found in the first Shādhilī devotional rendering: archaism ("aught", "if it be") crept in; "when" replaced "if"; "proof" replaced "reasoning"; "pass away" for the worlds' dissolving blurred it with the gnostics' *fanāʾ* in the next verses. Keep the conditionals and keep each term to one sense.
