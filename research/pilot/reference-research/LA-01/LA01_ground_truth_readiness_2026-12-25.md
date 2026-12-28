# LA-01 — Ground-truth readiness: editorial-basis and lexical audit

**Nostradamus Research / M1 Historical Translation Calibration**  
**Date:** 2026-12-25 (Australia/Sydney)  
**Passage:** PSG-LP-0001 | **Witness:** SRC-ERASMUS-MORIAE-1512-SCHURER | **Copy:** Zentralbibliothek Zürich, III M 81,2; signature Aa iiij recto  
**Research status:** AI-assisted source comparison, **NOT translation ground truth**, **NOT an independent human check**. Do not promote `transcription_verified`, attach approved references, or run held-out benchmarks on the basis of this memo. The project lead checked all five main lines, but the required second human reviewer is outstanding.

## Executive determination

**There is still no approved French or English calibration reference for LA-01.** The 1512 historical witness has reached `provenance_checked`, and its first human transcription check was documented. The following facts narrow the remaining work considerably:

1. Clarence H. Miller's 1979 ASD IV/3 is a critical edition of the *Moriae Encomium*. Yale identifies Miller's English translation as based on the definitive Latin text. Miller's own published explanation, discoverable in a searchable copy but not independently collated here against the 1512 leaf, describes a Latin text based on a collation of 36 lifetime editions and incorporating the last stage of revision. Therefore **do not assign it a 1512 base witness**; classify as `critical_edition_later_state__passage_uncollated`. The early Strasbourg 1512 printing is **not** the same as the later Strasbourg 1514 Schürer revised edition, or the 1512 Paris Badius edition.
2. Claude Blum's translation is attributed to Robert Laffont (1992), reused with permission in Diane de Selliers (2013/2018). The accessible publisher sample establishes the exact French passage at printed p. 55, and explicitly explains its Greek typography. It **does not identify the Latin base witness**. The publisher's statement that Holbein drawings came from a 1516 Basel edition **does not establish** that Blum translated from 1516.
3. A freely accessible normalised Latin transcription (The Latin Library) contains all five major semantic units from the 1512 witness. The primary visible differences in these units are spelling, abbreviation-expansion, script/typographic presentation and punctuation. **This is not a critical-edition collation**: no claim yet of full textual identity with ASD or of absence of substantive authorial revisions.
4. A reliable Greek lexical reference (LSJ, via Scaife ATLAS) explains **ἐάων** as an irregular genitive plural, including 'good things' and 'good fortune'. Therefore translating this merely as material 'wealth' is a narrower interpretation. Whether 'happiness' is appropriate depends on contextual justification; it is not the only sense.
5. The 1512 witness has the spelling **ſtulticiam** in the main line; the online normalised Latin comparator prints **STVLTITIAM**. Treat this as a **witness/form difference**, not a proven error by the 1512 printer. Scholarly references to ASD also preserve `stulticia` in other passages, so the change to `stultitia` must not be enforced globally.

## Source hierarchy and evidence status

| ID | Source | What was established | What remains unresolved | Calibration use |
|---|---|---|---|---|
| W1512 | e-rara facsimile, Aa iiij r | Specific print witness and page confirmed by project lead; first line-by-line human check complete | Independent second transcription check; margin-gloss full reading | Source of target text once QC1 passes |
| ASD-IV3 | Clarence H. Miller (ed.), *Opera omnia*, IV/3, 1979 | Scholarly critical edition identified; informed by multiple historical editions | Obtain and inspect exact passage, apparatus, and sigla for 1512 | **Editorial comparator, not presumed 1512 copy** |
| EN-MILLER | Miller (trans.), Yale, 1979; 2003 second ed. | Translation's critical-text basis documented at work-level | Obtain authorised passage; review phrase-level and edition-level correspondence; rights | Scholarly English comparator; NOT reference yet |
| FR-BLUM | Blum (trans.), Laffont 1992; Diane de Selliers 2013/2018 | Corresponding French passage visible, publisher credits and typographic policy verified | Latin base edition, permission, line-level alignment | Scholarly French comparator; NOT reference yet |
| NORM-LAT | The Latin Library, Erasmus section 4 | Readable normalised Latin comparator; five corresponding clauses | Editorial sources and manuscript/edition lineage unspecified | Heuristic comparison only |
| LSJ | Scaife ATLAS, LSJ entry `ἐΰς` | Lexical range of Greek `ἐάων` established | Exact printed Greek accents remain subject to independent human transcription check | Source-supported lexical annotation |

## Five-unit alignment — expert-review targets

| Unit | 1512 anchor (short) | Required semantic proposition | Documented risk | Status |
|---|---|---|---|---|
| U1 | `Tametſi quorſum tandem attinet` | Rhetorical question introduced by a concessive connective ('yet/although') | Treating as an affirmative statement | Semantic requirement **proposed**, not expert-approved |
| U2 | `mei velut vmbram atqꝫ imaginem finitione ...` | Definition would give only an image / shadow of the speaker | Deleting figurative doubling or confusing `finitio` with 'end' | Proposed |
| U3 | `cum ipſam me coram præſentes præſentem ...` | Speaker is visibly present in person; repetition of 'present' is emphatic | Omitting direct-person and deictic emphasis | Proposed |
| U4 | `vera illa largitrix ἐάων` | Speaker claims to dispense good things / good fortune | Narrowing uncritically to money, wealth, or exclusive emotional happiness | Lexical range supported by LSJ; translation choice requires expert |
| U5 | `quam Latini ſtulticiam, Græci μωρίαν appellant` | Name rendered first in Latin then Greek; Greek code-switching is a meaningful source feature | Suppressing Greek / imposing 1512 spelling on a modern normalisation | Proposed |

## Open questions for the Latin editor

- Does the ASD IV/3 Latin passage agree with all five 1512 clauses at the level of vocabulary, syntax, and Greek lexical forms? Record the exact page/line numbers and all applicable critical-apparatus witnesses; do not rely on modern web transcriptions.
- Does the ASD apparatus distinguish the October **1512 Strasbourg** Schürer printing from the **1512 Paris** and **1514 Strasbourg** editions? Transcribe sigla from the critical edition accurately.
- Is `ſtulticiam` treated as an orthographic form or textual variant, and does the 1512/ASD difference affect English or French rendering?
- How does the source Greek `ἐάων` function as a genitive after *largitrix*? If necessary distinguish Greek spelling/diacritics from lexical identity.
- Does the marginal annotation `.i.honor...` belong to the main printed text? The first-pass reviewer identified an `h`, but the full reading and its status as printed gloss remain provisional. Exclude from translation source until separately resolved.

## Ground-truth protocol — safe route to QC2

1. **Freeze the 1512 source after the second independent human check.** The project lead's first-pass sign-off alone is not sufficient.
2. **Do not show existing French/English translations, this memo, the alignment matrix, or draft AI translations to the two independent reference translators.** Provide the verified 1512 facsimile, locked diplomatic text, neutral transcription conventions, and a clean blank form. Keep their original independently written responses separately.
3. Ask each qualified translator for (a) literal modern translation, (b) short lexical/syntactic annotations keyed U1–U5, (c) ambiguity alternatives, (d) explicit Greek treatment, (e) assertion of which text they used, (f) date, credentials, name, and output-use permission. Seek one competent expert per target language; a further language specialist can adjudicate independently if possible.
4. Have an independent assessor compare both references to the same source. Reconcile disagreements and preserve admissible alternatives. **Consensus is not proof of originality or authorship.**
5. Hold reference texts away from the tested model's prompts, tuning data, and retrieval index. Use the four pipeline strategies on development data first; use held-out data only under preregistration.
6. Release the first LA-01 record only as `expert_reviewed` after the project's specific source, passage and review status rules are met. Keep M1 at **DEFER** until the 20-passage pilot and the actual evaluation gate are satisfied.

## Recommended next concrete acquisition

- **Priority A:** Obtain a library/OAPEN-hosted authorised copy of ASD IV/3 and inspect the exact LA-01 lines + apparatus; capture edition list and sigla. A bibliographic catalogue indicates OAPEN electronic access, but this research pass could not open the full critical-edition PDF; **do not claim that the apparatus was examined**.
- **Priority B:** Inspect the editorial note and exact passage in Miller's Yale translation in an authorised edition. Its published *Note on the text* (referenced in secondary snippets) supports a comprehensive collation and last-stage revisions, but this is insufficient for direct witness collation.
- **Priority C:** Query Laffont / the 1992 scholarly volume (or editor's notes) for Blum's base Latin edition. The later 2018 publisher sample identifies the translation and Greek presentation policy, **not the precise Latin basis**.

## Sources consulted (stable/public where available)

- e-rara 1512 facsimile: https://doi.org/10.3931/e-rara-64232
- e-rara page image: https://www.e-rara.ch/i3f/v20/17496718/full/full/0/default.jpg
- Leiden University ASD volume inventory: https://let.leidenuniv.nl/Dutch/Latijn/ErasmusAmsterdam.html
- Yale University Press, Miller (2003): https://yalebooks.yale.edu/book/9780300157239/the-praise-of-folly/
- Brill / ASD bibliographic entry: https://books.google.com/books?id=3aw_xgEACAAJ
- Blum, official publisher extract (copyrighted; see PDF printed p. 55 and editorial notes): https://editionsdianedeselliers.com/wp-content/uploads/2023/03/Eloge-de-la-folie-extrait.pdf
- BnF catalogue of 2013 edition: https://catalogue.bnf.fr/ark:/12148/cb437224510
- Latin Library normalised text: https://www.thelatinlibrary.com/erasmus/moriae.shtml
- LSJ `ἐΰς` via Scaife: https://atlas.perseus.tufts.edu/dictionaries/entry/urn:cite2:scaife-viewer:dictionaries.v1:lsj-n45084/
- OAPEN catalogue indication (PDF not directly retrieved): https://oalib-perpustakaan.upi.edu/Record/oapen_2024_20_500_12657_34721

**Licence note:** Historical work and the e-rara facsimile have separate status from all modern translations and editions. Do not add copyrighted translated passages or critical-edition page images to public Git history without a rights basis. The facts, IDs, reviewer instructions and original analytical categories here do not incorporate full passages from modern translations.
