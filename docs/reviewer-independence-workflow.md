# Reviewer independence workflow

This document specifies the human workflow for documenting reviewer qualification and independence
before expert review results can satisfy the milestone R7 acceptance criterion.

## Why this matters

The machine can verify that review records were submitted and that reviewer IDs are distinct. It
cannot verify that a reviewer is genuinely qualified, that they had no prior exposure to the outputs
they judged, or that they have no conflict of interest. These are human attestations. Without them,
review coverage is *structurally complete* but not *epistemically accepted*.

## Who may serve as an expert reviewer

A reviewer qualifies as `EXPERT` (see `ReviewerProvenance`) when:

1. They have documented scholarly competence in sixteenth-century French **or** Renaissance Latin
   (as appropriate to the passages being judged) — peer-reviewed publications, postgraduate
   specialisation, or equivalent professional track record.
2. They have read and confirmed understanding of the [human review guidelines](human-review-guidelines.md)
   before beginning.
3. Their qualification has been verified by the project lead.

A reviewer who does not meet criterion 1 may submit reviews as `NON_EXPERT` (supplementary, does
not count toward the expert minimum).

## Pre-registration

Before a reviewer receives a package:

1. The project lead verifies the reviewer's qualification (CV, publication list, or equivalent).
2. The reviewer declares in writing that they:
   - have no authorship or close affiliation with any AI system being evaluated;
   - have not previously seen the translation outputs in the package;
   - have no financial, personal or institutional conflict of interest in the evaluation outcome.
3. The project lead records `reviewer_id`, the method used to verify independence
   (`how_independence_verified`), and the qualification basis (`qualification`) in a private file
   kept outside this repository (see below).

## Blinding confirmation

Before the reviewer opens a package, confirm that:

- Package filenames and reviewer-facing content contain no model or provider names.
- The reviewer has not participated in the translation runs being evaluated.
- Reviewers in the same batch are not in contact about specific items until all have submitted.

## What goes in the repository

The file `data/annotations/reviewer_attestations.json` holds a **project-lead attestation** that
all named reviewers satisfy the independence requirements. This file must contain:

```json
{
  "attested_by": "<project lead name>",
  "attested_on": "<ISO date>",
  "reviewers": [
    {
      "reviewer_id": "<id as used in HumanReview records>",
      "independence_confirmed": true,
      "qualification": "<one-line summary: e.g. 'postdoctoral researcher in 16th-c. French literature'>",
      "how_independence_verified": "<what documentary or procedural step confirmed independence>"
    }
  ]
}
```

The project lead signs this file. Without it — or with any expert reviewer missing
`independence_confirmed`, `qualification` or `how_independence_verified` — R7 cannot pass.

## What stays outside the repository

The following are **not** committed and should be stored privately:

- Full names, institutional affiliations, and contact details of reviewers.
- Signed declarations of independence and conflict-of-interest forms.
- Correspondence relating to reviewer recruitment or package delivery.
- Any identifying information linking `reviewer_id` to a named person.

Use a private file (e.g., `data/raw/reviewer-register.csv`, which is git-ignored) or an
institutional records system.

## Handling a conflict discovered after submission

If a conflict of interest is discovered after a reviewer has submitted:

1. Flag the reviewer's submissions with a note in the review records.
2. Remove the reviewer from `reviewer_attestations.json`.
3. The affected items will drop from `evaluation_accepted` to `adjudication_required` or below.
4. Seek a replacement review from an independent expert.
5. Record the incident in `docs/project/progress-log.md`.

## Reference

- Attestation schema: `data/annotations/reviewer_attestations.json` (created by project lead).
- Coverage enforcement: `src/nostradamus_research/evaluation/review_coverage.py`, `_evaluate_r7()`.
- Reviewer provenance enum: `ReviewerProvenance` in `src/nostradamus_research/models/enums.py`.
