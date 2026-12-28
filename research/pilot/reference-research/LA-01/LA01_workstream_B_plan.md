# LA-01 — Workstream B execution plan (translation references)

**Date:** 2026-12-25; **research status:** preparation only, `DEFER`.

## Scope

Produce two independent, expert-origin **literal** reference translations directly from the historical Latin/Greek of `PSG-LP-0001`: one into present-day French (`fr`) and one into present-day English (`en`). Keep source verification (QC1), reference production (QC2 reference preparation), and later blinded AI-output evaluation (QC2 model benchmarking) distinct.

## Canonical input and dependencies

- Witness: `SRC-ERASMUS-MORIAE-1512-SCHURER`, Strasbourg, Matthias Schürer, October 1512; Zentralbibliothek Zürich, III M 81,2.
- Page: printed signature **Aa iiij recto**, e-rara canvas **17496718**; [holding catalogue / scan](https://doi.org/10.3931/e-rara-64232).
- Existing diplomatic text is only **first-pass human checked**. A different human must independently check it, discrepancies must be reconciled, and a final immutable transcription hash recorded **before translating**.
- The excerpt begins partway through a printed line. Translation packet must identify exact extent and optionally give adjacent context separately and clearly labelled **not to translate**.
- The marginal note beside the final printed line is not part of the canonical main text and is under investigation. Do not quietly treat its disputed expansion as source evidence.

## Independence and exclusion controls

- The FR and EN references must each be translated **directly from the verified 1512 source**, not by translating the other modern reference.
- One qualified Renaissance Latin/Greek expert per target language; preferably separate people. The reviewer must be a different human from the translator, with independent relevant credentials.
- The initial translation stage may use consulted period dictionaries and scholarly grammars with precise citations, but may **not** rely on AI, machine translation, existing Erasmus translations, the project's Miller/Blum/Nolhac comparisons, or its U1–U5 adjudication matrix.
- A signed declaration is required for translator independence, exact source used, access date, consulted references and rights. If an unavoidable prior familiarity or publication exposure exists, record it transparently rather than falsely claiming perfect blinding.
- The public GitHub repository already contains preliminary comparisons; a public folder is **not** a blind-review barrier. Curated private distribution and declarations reduce, but cannot eliminate, leakage.

## Handoff and gating

| Gate | Evidence required | Current |
|---|---|---|
| G0 source lock | second independent human check; reconciled transcription, hash, exact extent | BLOCKED |
| G1 translation independence | expert translator identity, qualifications, language, sworn process declaration | NOT STARTED |
| G2 independent FR and EN renderings | complete source-locked modern FR and EN texts, alternatives, notes and citations | NOT STARTED |
| G3 separate fidelity review | reviewer for each language, blinded initial judgment, logged MQM-style issues | NOT STARTED |
| G4 adjudication | variants and alternatives resolved/retained with documented rationale; independent adjudicator if material disagreement | NOT STARTED |
| G5 acceptance | no unresolved major/critical errors; clear publication/evaluation rights; reproducible provenance | NOT STARTED |

No `ReferenceTranslation` object with `human_expert` status is to be imported as an approved benchmark solely because a translation is submitted; evidence and rights are prerequisite. `HumanReview` records in the application are **model-output evaluation** records and should not be used prematurely to represent reference-translation adjudication.

## Existing source documents

- `docs/translation-protocol.md`
- `docs/human-review-guidelines.md`
- `docs/evaluation-framework.md`
- `docs/transcription-verification-protocol.md`
- `research/pilot/translation-assignments/LA-01.md` (pre-existing unissued brief)
- `research/pilot/reference-research/LA-01/LA01_independent_translator_instructions.md`
- `schemas/reference_translation.schema.json`

Do not distribute the project lead's detailed collation, adjudication matrix, or earlier translations as initial translator instructions. Reviewer rubrics and filled forms stay in a controlled private research area until initial submissions are locked.
