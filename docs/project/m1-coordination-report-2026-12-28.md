# M1 coordination and readiness report

**Date:** 2026-12-28
**Branch:** `research/m1-la01-provenance`
**Gate status:** DEFER (software foundation ready; research criteria not yet met)

---

## 1. What is complete

### Software foundation (all software criteria pass)

| Item | Evidence |
|---|---|
| Configuration, CI, documentation | `nr config validate`; tests pass |
| Source registry with status policy | 50 records; `nr sources validate` |
| Pydantic data model and JSON Schemas | Generated; `nr schemas validate` passes |
| Translation pipelines A–D with mock provider | `nr demo` runs end to end |
| Evaluation framework (MQM, chrF, review packages) | Test suite passes |
| Confidence calibration module | Test suite passes |
| Independent-reviewer enforcement (C1b) | `ReviewCoverageStatus`, R7 gate, calibration boundary |
| Provenance consistency audit and rights gate (C1c) | `audit_source_consistency`, `audit_references_for_calibration` |

### Source provenance

One witness has documented provenance:

- **SRC-ERASMUS-MORIAE-1512-SCHURER** — Erasmus, *Moriae Encomium*, Matthias Schürer,
  Strasbourg, October 1512. Zentralbibliothek Zürich, III M 81,2. Catalogue identifier
  VD16 E 3181. `catalogue_record` and `digital_facsimile` evidence recorded 2026-12-25 by
  project lead.
  Outstanding: USTC lookup; independent scholarly examination.

All other witnesses remain at `located` (exemplar found, provenance not yet verified) or
`candidate`.

### QC1 transcription preparation (first human reviews)

Both items below are **first review only**; two-person QC1 verification is not complete for either.

| Slot | Passage | First review | Date | Status |
|---|---|---|---|---|
| LA-01 | PSG-LP-0001 (Erasmus *Moriae* 1512, 5 lines) | Michael Minto | 2026-12-25 | No discrepancies; independent check outstanding |
| FP-05 | (Dentière 1539, 9-line candidate) | Project lead | 2026-12-27 | Corrections/notes in private materials; independent blind check requested, not confirmed |

Neither passage has been imported into the research corpus. Neither is at `transcription_verified`.

---

## 2. Dependencies and blockers

### Critical path to any verified passage

```
provenance_checked (source) ← DONE for LA-01
  → second independent transcription check (QC1)   ← OUTSTANDING for all passages
  → transcription_verified passage imported
  → independent reference translation (FR + EN)     ← OUTSTANDING; no translator assigned
  → rights confirmed on reference                   ← OUTSTANDING
  → blinded expert review of AI outputs             ← OUTSTANDING; no reviewer assigned
  → R7 (reviewer attestation filed)                 ← OUTSTANDING
```

### Specific blockers

| Blocker | Affects | Notes |
|---|---|---|
| Second independent transcription checker needed for LA-01 | QC1, all downstream work | Protocol: `docs/transcription-verification-protocol.md` |
| FP-05 source not yet at `provenance_checked` | FP-05 QC1 completion | Requires catalogue_record evidence by a named person; stated imprint may be fictitious |
| No qualified translator has agreed to contribute | Reference translations (all slots) | Brief prepared; no assignment made |
| No qualified reviewer has agreed to contribute | Expert review (all slots) | Reviewer independence workflow documented: `docs/reviewer-independence-workflow.md` |
| Paid API calls not yet authorised | Benchmarking (CAL-12) | Requires explicit session authorisation + provider enabled in config |
| USTC numbers outstanding for all witnesses | Bibliographic completeness | Low priority relative to QC1; does not block transcription verification |

---

## 3. Academic engagement (public-safe summary)

Introductory enquiries have been sent to relevant specialists in Renaissance Latin/Greek and
sixteenth-century French. The following statuses reflect the situation as of 2026-12-28:

| Role needed | Engagement status |
|---|---|
| Independent transcription checker (LA-01) | Not yet confirmed |
| Qualified translator — Renaissance Latin/French prose | Enquiry sent; awaiting substantive response |
| Qualified translator — sixteenth-century French prose | Enquiry sent; awaiting substantive response |
| Expert reviewer — translation quality | Enquiry sent; methodological questions exchanged with one specialist |

No specialist has agreed to act as a translator, transcription checker or blinded reviewer.
Detailed contact information, correspondence content, fee discussions and scheduling are kept in
private materials outside this repository.

---

## 4. Responsible roles

| Activity | Responsible |
|---|---|
| Source provenance verification | Project lead (Michael Minto) |
| Independent transcription checking (second reviewer) | External specialist (not yet assigned) |
| Reference translation commissioning | Project lead |
| Reference translation (FR) | External specialist (not yet assigned) |
| Reference translation (EN) | External specialist (not yet assigned) |
| Blinded expert review | External specialists (not yet assigned); independence attestation required |
| Reviewer independence attestation | Project lead (after reviewers confirmed) |
| Go/no-go decision (gate) | Project lead |

---

## 5. Next actions

Priority order for unblocking the feasibility gate:

1. **Second transcription check for LA-01** — confirm an independent checker; agree protocol and
   timeline.
2. **FP-05 source verification** — promote `SRC-DENTIERE-EPISTRE-1539` to `provenance_checked`
   once a named person has verified the catalogue record and facsimile (stated imprint uncertainty
   must be noted).
3. **FP-05 QC1 second check** — arrange independent blind check once source is verified.
4. **Reference translator assignment** — issue the translator brief to at least one qualified person
   per target language for LA-01 (and subsequently FP-05 once QC1 is complete).
5. **Advance remaining pilot sources** — provenance-check at least four more witnesses to unblock
   QC1 for FV-01, FP-01, MX-01.

---

## 6. What this report does not contain

- Personal contact details, email text, fee discussions or scheduling information.
- Private correction logs, draft transcriptions or unverified research materials.
- Any claim that QC1 verification, reference translation or expert review is complete.
- Any change to source verification statuses, evidence records, transcription hashes or
  milestone decisions.
