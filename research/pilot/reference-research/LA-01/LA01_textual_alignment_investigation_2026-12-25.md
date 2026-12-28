# LA-01 — Textual alignment investigation (research working paper)

**Project:** Nostradamus Research — Milestone 1 historical translation calibration  
**Passage:** `PSG-LP-0001`; witness: `SRC-ERASMUS-MORIAE-1512-SCHURER`  
**Investigation date:** 2026-12-25 (Australia/Sydney)  
**Witness:** Erasmus, *Moriae Encomium*, Strasbourg: Matthias Schürer, October 1512; Zentralbibliothek Zürich, III M 81,2; signature Aa iiij recto.  
**Facsimile:** https://www.e-rara.ch/i3f/v20/17496718/full/full/0/default.jpg  
**Status:** RESEARCH COMPARISON ONLY — **NOT** human-approved translation ground truth; no change to transcription review status or Milestone 1 DEFER gate.

## 1. Method and constraints

I compared the five-line **user-confirmed 1512 transcription** with directly accessible translation passages and an online normalised Latin text. This is *passage/semantic alignment*, not an authenticated collation of the Latin base editions of each translator. The user has completed the **first** human transcription check; the second independent checker has not completed their work. This report is an AI-assisted analytical document; it does not count as human review.

The modern scholarly translations are cited using links and short identifying anchors, not transcribed in full. The exact 1512 diplomatic text and its fixed SHA-256 remain in the project's existing passage record and are not modified here. The 1512 facsimile is reported as PDM in the project's source registry; each modern translation has separate rights.

## 2. Alignment by source unit

The physical five lines do not correspond to five complete semantic clauses; use the following five **semantic units** for comparing translations across edition typography and different sentence boundaries.

| Unit | 1512 witness anchor | Semantic content that must be preserved | Main risks |
|---|---|---|---|
| U1 | `Tametſi quorſum tandem attinet` | Rhetorical question about the point of defining Folly | Reduced question force; introductory connective lost |
| U2 | `mei velut vmbram atqꝫ imaginem finitione repræſenta` + `re` | A definition would represent only her shadow/image | Omitting the paired imagery; treating *finitio* as an endpoint rather than definition |
| U3 | `cum ipſam me coram præſentes præſentem oculis intueamini` | Audience directly sees Folly present in person | Losing the emphatic repetition of presence and direct sight |
| U4 | `Sum etenim vti videtis, vera illa largitrix ἐάων` | Folly calls herself a genuine dispenser of **good things/benefits** | Narrowing *good things* to *happiness* or *wealth*; not preserving Greek insertion |
| U5 | `quam Latini ſtulticiam, Græci μωρίαν appellant` | Latin/Greek naming of Folly, with Latin name before Greek | Reversing language order; replacing period spelling as if it were transcription; deleting Greek code-switching |

**Important textual detail:** The approved *first-pass draft*, and the image supplied in the research conversation, read **`ſtulticiam`** (with `c`) on the 1512 page. Some modern normalised Latin versions print **`stultitiam`** (with `t`), a common Latin spelling. The spelling `stulticia` is also attested historically; therefore this difference is a candidate orthographic variant, **not proof of a printing mistake**. Preserve the witness spelling and annotate the equivalence rather than silently replacing it. The full human collation is not yet complete.

## 3. Candidate translation alignment findings

### FR-NOLHAC — Pierre de Nolhac
- **Located at:** *Éloge de la folie*, section IV, Garnier-Flammarion 1964, pp. 18–19, on French Wikisource.
- **Direct evidence:** https://fr.wikisource.org/wiki/Éloge_de_la_folie_(Nolhac)/IV
- **Alignment:** U1–U5 are represented in order; definition + visual presence + self-identification are identifiable.
- **Semantic shift:** renders the object of Folly's generosity as **bonheur** ('happiness'), a narrower choice than Greek `ἐάων` ('good things'). Also streamlines the paired *shadow/image* idea into an explanatory formulation.
- **Limit:** historical base Latin edition, exact token-level agreement with Schürer 1512, and project reuse rights not established.
- **Provisional use:** comparison and training-set analysis only (after rights check); **not** reference ground truth.

### FR-LEJEAL — Gustave Lejeal (1899)
- **Located at:** *Éloge de la folie*, early speech, immediately after the rejection of definitions, French Wikisource (1899 printing).
- **Direct evidence:** https://fr.wikisource.org/wiki/Éloge_de_la_folie_(Lejeal)/Éloge_de_la_Folie
- **Alignment:** U1–U5 all recognisable; the shadow/copy opposition and audience presence are explicit.
- **Semantic shift:** expands/rephrases 'benefits' as **tous biens** ('all good things'), and more strongly rewrites the rhetoric for 19th-century French readers. Adds an explicit 'Folie' identification.
- **Limit:** base Latin edition unknown; 1899 French is itself historical rather than contemporary 2026 French.
- **Provisional use:** independent comparative reading; **not** modern-French gold standard without expert review.

### FR-BLUM — Claude Blum (newly identified direct passage)
- **Located at:** *Éloge de la folie*, section 4, p. 55 in a publisher-hosted illustrated sample. First illustrated publication confirmed by BnF catalogue in 2013; a 2018 paperback edition is also documented. Do **not** label the translation as first published in 2023 merely because the sample PDF is hosted under a 2023 path.
- **Direct evidence:** https://editionsdianedeselliers.com/wp-content/uploads/2023/03/Eloge-de-la-folie-extrait.pdf (PDF printed p. 55, PDF page index 10)
- **Publisher/edition:** https://catalogue.bnf.fr/ark:/12148/cb437224510
- **Alignment:** U1–U5 closely identifiable. Notable attention to the *shadow/image* theme and to the audience's seeing Folly present. Retains the Latin and Greek **names** in the modern French, unlike paraphrases which replace both with 'Folie'.
- **Semantic shift:** chooses **biens** ('goods/benefits') as the object of Folly's generosity, a strong semantic fit for Greek `ἐάων`, but renders the Greek word by meaning rather than reproducing its original script.
- **Limit:** copyright protected; no rights to include full translation in repository or to use as machine ground truth. Latin base edition remains unverified.
- **Provisional use:** **highest-priority French scholarly comparator for close review**, NOT approved calibration reference.

### EN-WILSON — John Wilson (1668; Gutenberg #9371)
- **Located at:** *The Praise of Folly*, opening speech, immediately after the critique of rhetoricians' definitions.
- **Direct evidence:** https://www.gutenberg.org/cache/epub/9371/pg9371-images.html
- **Alignment:** U1–U5 are conceptually present, but U2 compresses or omits the explicit **shadow + image** pair and U5 reverses Latin/Greek order, plus adds an English 'Folly' gloss.
- **Semantic shift:** translates the Greek gift as **wealth**, which is notably more restrictive and potentially misleading than 'good things'. Also adds *only* in the expression about the giver.
- **Limit:** seventeenth-century English, not a modern target-language reference; precise Latin base unknown. Its presence on Gutenberg does not by itself establish 1512-witness equivalence.
- **Provisional use:** historical English comparator and controlled example of semantic drift.

### EN-1876 — *In Praise of Folly*, 1876 Reeves & Turner edition (Gutenberg #30201)
- **Located at:** early speech, around the definition/self-presence paragraph.
- **Direct evidence:** https://www.gutenberg.org/cache/epub/30201/pg30201-images.html
- **Alignment:** U1–U5 are recognisable, with U2 imagery paraphrased as a faint resemblance/shadow. Latin/Greek naming order is reversed; English formulation adds explanation not directly lexicalised in 1512.
- **Limit:** publisher and 1876 edition visible; the sample reviewed does not establish the translator's identity or Latin base. Do not assume this is a separate author or fully independent translation without bibliographic checking.
- **Provisional use:** optional additional English comparator, NOT modern-English gold standard.

### EN-MILLER — Clarence H. Miller (1979 translation; 2003 second edition)
- **Publisher:** https://yalebooks.yale.edu/book/9780300097344/the-praise-of-folly/
- **Confirmed:** publisher identifies Miller as translator and says the translation follows a definitive critical Latin text.
- **Unresolved:** the exact five-line passage was **not inspected in an accessible authorised copy**. No segment-by-segment claim is made, and no reproduction rights are assumed. His critical Latin text cannot be presumed identical with Schürer 1512.
- **Provisional use:** high-priority English scholarly source **to acquire and verify**, not aligned yet.

## 4. Cross-version alignment verdict

**Passage-level alignment:** directly established for Nolhac, Lejeal, Blum, Wilson, and the 1876 English edition. All refer to the same rhetorical moment in Erasmus's speech.

**Exact Latin-witness alignment:** NOT established for any translator. This requires checking which Latin base edition they translated, and collating the five source units against the 1512 witness. There is only one available modern/normalised Latin comparator, not a verified critical apparatus.

**Most significant translation contrasts:**
1. Greek `ἐάων` → happiness / good things / wealth: materially different degrees of semantic narrowing.
2. `mei velut ... umbram atque imaginem` → pair of shadow/image versus one paraphrased image.
3. Latin-before-Greek order → some English translations reverse the order; this is often harmless semantically but should register as a source-structure change in a fidelity benchmark.
4. Greek script is generally semantically translated or romanised, rather than preserved verbatim; this matters for the project's multilingual evaluation.
5. Printed `ſtulticiam` versus normalised `stultitiam` is a potentially instructive historical orthographic distinction; it is not independently adjudicated.

## 5. Recommended calibration protocol adjustment

Use **two independent scores** for each reference candidate:
- `translation_semantic_alignment`: do the source clauses have faithful counterparts in the translation?
- `latin_base_witness_alignment`: is the exact Latin underlying this translation known and collated against the 1512 leaf?

Only the **first** can be assessed preliminarily for the sources above. Do not infer the second from fluent thematic agreement. Do not assign a numerical MQM score without blinded human review.

Treat Nolhac, Lejeal, Blum, Wilson and the 1876 version as **secondary comparators**. Obtain a separately commissioned, independently verified literal modern French and literal modern English reference **from the verified 1512 page**, including both Greek terms and a controlled normalisation map. Hold out the human references from translation prompts and RAG indices for evaluation. Request publisher permission before copying Blum or Miller beyond the lawful scope of citation.

## 6. Next concrete tasks (no paid APIs)

1. Record this document and `LA01_alignment_matrix.csv` in `research/pilot/reference-research/LA-01/` on the current feature/research branch after local review. Do not merge into the blind checker materials.
2. Add `FR-BLUM` and optionally `EN-1876` candidate entries to the project's source/translation matrix; tag statuses `passage_located_unaligned`, never `verified_reference`.
3. Ask a Latin editor to compare the exact five source units, including Greek diacritics and `stulticiam`, with the critical edition used by Miller; record **textual variants** separately from **translation choices**.
4. Verify the 1512 diplomatic reading with the independent second person before including it as a locked calibration source.
5. Obtain licence/permission where necessary and commission or independently review literal modern FR and EN translations.
6. Keep the Milestone 1 gate at **DEFER**.

## 7. References (links only; no modern full-text reproduction)

- [1512 Schürer facsimile, Aa iiij recto](https://www.e-rara.ch/i3f/v20/17496718/full/full/0/default.jpg)
- [Nolhac, French, section IV](https://fr.wikisource.org/wiki/Éloge_de_la_folie_(Nolhac)/IV)
- [Lejeal, French, 1899](https://fr.wikisource.org/wiki/Éloge_de_la_folie_(Lejeal)/Éloge_de_la_Folie)
- [Blum, publisher sample PDF, p. 55](https://editionsdianedeselliers.com/wp-content/uploads/2023/03/Eloge-de-la-folie-extrait.pdf)
- [Blum, BnF 2013 bibliographic record](https://catalogue.bnf.fr/ark:/12148/cb437224510)
- [Wilson, 1668 English, Gutenberg #9371](https://www.gutenberg.org/ebooks/9371)
- [English 1876 edition, Gutenberg #30201](https://www.gutenberg.org/ebooks/30201)
- [Miller, Yale publisher](https://yalebooks.yale.edu/book/9780300097344/the-praise-of-folly/)
- [Online normalised Latin comparator, not an authenticated 1512 witness](https://www.navymule9.sakura.ne.jp/ERASMUS_MORIAE_ENCOMIUM)
- [Bibliotheca Augustana, Latin text (not verified against 1512)](https://www.tha.de/~harsch/Chronologia/Lspost16/Erasmus/era_enep.html)

**Research integrity note:** Some references are translations of Erasmus but not necessarily independent relative to each other; establish editorial histories before treating them as statistically independent benchmarks.
