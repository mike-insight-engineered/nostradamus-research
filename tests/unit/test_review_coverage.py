from __future__ import annotations

from datetime import date

import pytest

from nostradamus_research.config import ReviewConfig
from nostradamus_research.evaluation.review_coverage import (
    ReviewCoverageStatus,
    validate_review_coverage,
)
from nostradamus_research.models.enums import ReviewerProvenance, ReviewJudgement
from nostradamus_research.models.review import HumanReview
from nostradamus_research.reporting.milestone_gate import evaluate_gate

_TODAY = date(2026, 1, 1)
_PKG = "PKG-TEST"


def _make_review(
    reviewer_id: str,
    item_id: str = "ITEM-001",
    *,
    provenance: ReviewerProvenance = ReviewerProvenance.EXPERT,
    judgement_fr: ReviewJudgement | None = ReviewJudgement.ACCEPTABLE,
    judgement_en: ReviewJudgement | None = ReviewJudgement.ACCEPTABLE,
    unresolvable: bool = False,
    review_id: str | None = None,
) -> HumanReview:
    rid = review_id or f"R:{item_id}:{reviewer_id}"
    return HumanReview(
        review_id=rid,
        review_item_id=item_id,
        package_id=_PKG,
        reviewer_id=reviewer_id,
        reviewer_provenance=provenance,
        reviewed_on=_TODAY,
        judgement_fr=judgement_fr,
        judgement_en=judgement_en,
        unresolvable=unresolvable,
    )


def _cfg(min_reviewers: int = 2) -> ReviewConfig:
    return ReviewConfig(min_reviewers_per_item=min_reviewers)


# ---------------------------------------------------------------------------
# Core coverage tests
# ---------------------------------------------------------------------------


def test_zero_reviews_returns_empty_summary():
    summary = validate_review_coverage([], _cfg())
    assert summary.n_items_total == 0
    assert summary.n_submitted == 0
    assert summary.n_insufficient_coverage == 0
    assert summary.n_coverage_complete == 0
    assert summary.n_adjudication_required == 0
    assert summary.n_evaluation_accepted == 0


def test_single_review_is_submitted():
    reviews = [_make_review("alice")]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_items_total == 1
    assert summary.n_submitted == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.SUBMITTED


def test_two_distinct_reviewers_both_agree_evaluation_accepted():
    reviews = [
        _make_review(
            "alice",
            judgement_fr=ReviewJudgement.ACCEPTABLE,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
        _make_review(
            "bob", judgement_fr=ReviewJudgement.ACCEPTABLE, judgement_en=ReviewJudgement.ACCEPTABLE
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_evaluation_accepted == 1
    assert summary.items[0].status == ReviewCoverageStatus.EVALUATION_ACCEPTED


def test_duplicate_reviewer_id_counts_once_yielding_submitted():
    reviews = [
        _make_review("alice", review_id="R:ITEM-001:alice-1"),
        _make_review("alice", review_id="R:ITEM-001:alice-2"),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_submitted == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.SUBMITTED
    assert any("duplicate" in n for n in item.notes)


def test_synthetic_reviewer_excluded_from_coverage():
    reviews = [
        _make_review(
            "SYNTHETIC-001",
            provenance=ReviewerProvenance.SYNTHETIC_FIXTURE,
        ),
        _make_review("alice"),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_submitted == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.SUBMITTED
    assert len(item.reviewer_ids_qualified) == 1
    assert item.reviewer_ids_qualified[0] == "alice"


def test_all_synthetic_insufficient_coverage():
    reviews = [
        _make_review("SYNTHETIC-A", provenance=ReviewerProvenance.SYNTHETIC_FIXTURE),
        _make_review("SYNTHETIC-B", provenance=ReviewerProvenance.SYNTHETIC_FIXTURE),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_insufficient_coverage == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.INSUFFICIENT_COVERAGE
    assert item.n_qualified_fr == 0
    assert item.n_qualified_en == 0


def test_partial_language_coverage_insufficient():
    # alice reviews FR only, bob reviews EN only → each language has only 1 reviewer
    reviews = [
        _make_review("alice", judgement_fr=ReviewJudgement.ACCEPTABLE, judgement_en=None),
        _make_review("bob", judgement_fr=None, judgement_en=ReviewJudgement.ACCEPTABLE),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2), target="both")
    assert summary.n_insufficient_coverage == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.INSUFFICIENT_COVERAGE
    assert item.n_qualified_fr == 1
    assert item.n_qualified_en == 1


def test_conflicting_fr_judgements_adjudication_required():
    reviews = [
        _make_review(
            "alice",
            judgement_fr=ReviewJudgement.ACCEPTABLE,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
        _make_review(
            "bob",
            judgement_fr=ReviewJudgement.UNACCEPTABLE,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_adjudication_required == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.ADJUDICATION_REQUIRED
    assert item.has_conflict_fr is True
    assert item.has_conflict_en is False


def test_conflicting_en_judgements_adjudication_required():
    reviews = [
        _make_review(
            "alice",
            judgement_fr=ReviewJudgement.ACCEPTABLE,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
        _make_review(
            "bob",
            judgement_fr=ReviewJudgement.ACCEPTABLE,
            judgement_en=ReviewJudgement.UNACCEPTABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_adjudication_required == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.ADJUDICATION_REQUIRED
    assert item.has_conflict_fr is False
    assert item.has_conflict_en is True


def test_all_unresolvable_no_conflict():
    # unresolvable judgements from experts → COVERAGE_COMPLETE (no usable signal; not a conflict)
    reviews = [
        _make_review(
            "alice",
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
        _make_review(
            "bob",
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.COVERAGE_COMPLETE
    # COVERAGE_COMPLETE = min expert coverage met; all judgements unresolvable; exclude from correctness
    assert item.has_conflict_fr is False
    assert item.has_conflict_en is False


def test_non_expert_provenance_supplementary_not_qualifying():
    reviews = [
        _make_review("alice", provenance=ReviewerProvenance.NON_EXPERT),
        _make_review("bob", provenance=ReviewerProvenance.NON_EXPERT),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.INSUFFICIENT_COVERAGE
    assert item.n_expert_fr == 0
    assert item.n_expert_en == 0
    # Qualified (non-synthetic) count still records them as supplementary
    assert item.n_qualified_fr == 2
    assert any("supplementary" in n for n in item.notes)


def test_cross_submission_duplicate_deduplication():
    # alice submits twice (same reviewer_id, different review_ids), bob submits once
    reviews = [
        _make_review("alice", review_id="R:ITEM-001:alice-1"),
        _make_review("alice", review_id="R:ITEM-001:alice-2"),
        _make_review("bob"),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_evaluation_accepted == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.EVALUATION_ACCEPTED
    # alice deduplicated, bob distinct → 2 qualified
    assert len(item.reviewer_ids_qualified) == 2
    assert any("duplicate" in n for n in item.notes)


def test_multiple_items_mixed_states():
    reviews = [
        # item ITEM-001: 2 reviewers agree → EVALUATION_ACCEPTED
        _make_review("alice", item_id="ITEM-001"),
        _make_review("bob", item_id="ITEM-001"),
        # item ITEM-002: 1 reviewer → SUBMITTED
        _make_review("carol", item_id="ITEM-002"),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_items_total == 2
    assert summary.n_evaluation_accepted == 1
    assert summary.n_submitted == 1
    by_id = {ir.item_id: ir for ir in summary.items}
    assert by_id["ITEM-001"].status == ReviewCoverageStatus.EVALUATION_ACCEPTED
    assert by_id["ITEM-002"].status == ReviewCoverageStatus.SUBMITTED


def test_coverage_summary_always_has_limitations():
    # Empty reviews still produce limitations
    summary = validate_review_coverage([], _cfg())
    assert len(summary.limitations) > 0
    assert "independence" in summary.limitations[0].lower()


def test_independence_noted_on_evaluation_accepted():
    reviews = [_make_review("alice"), _make_review("bob")]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.EVALUATION_ACCEPTED
    assert any("independence" in n.lower() for n in item.notes)


def test_target_fr_only_ignores_en_coverage():
    # alice and bob each provide judgement_fr only (judgement_en=None)
    # target="fr" → EN not required → EVALUATION_ACCEPTED
    reviews = [
        _make_review("alice", judgement_fr=ReviewJudgement.ACCEPTABLE, judgement_en=None),
        _make_review("bob", judgement_fr=ReviewJudgement.ACCEPTABLE, judgement_en=None),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2), target="fr")
    assert summary.n_evaluation_accepted == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.EVALUATION_ACCEPTED


def test_target_en_only_ignores_fr_coverage():
    reviews = [
        _make_review("alice", judgement_fr=None, judgement_en=ReviewJudgement.ACCEPTABLE),
        _make_review("bob", judgement_fr=None, judgement_en=ReviewJudgement.ACCEPTABLE),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2), target="en")
    assert summary.n_evaluation_accepted == 1
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.EVALUATION_ACCEPTED


def test_min_reviewers_one_accepts_single_reviewer():
    reviews = [_make_review("alice")]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=1))
    assert summary.n_evaluation_accepted == 1
    item = summary.items[0]
    # min=1 → 1 qualified reviewer is sufficient → not SUBMITTED
    assert item.status == ReviewCoverageStatus.EVALUATION_ACCEPTED


# ---------------------------------------------------------------------------
# Issue 1: Expert-only minimum
# ---------------------------------------------------------------------------


def test_expert_satisfies_minimum():
    reviews = [
        _make_review("alice", provenance=ReviewerProvenance.EXPERT),
        _make_review("bob", provenance=ReviewerProvenance.EXPERT),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.items[0].status == ReviewCoverageStatus.EVALUATION_ACCEPTED
    assert summary.items[0].n_expert_fr == 2
    assert summary.items[0].n_expert_en == 2


def test_one_expert_one_non_expert_is_submitted_not_accepted():
    reviews = [
        _make_review("alice", provenance=ReviewerProvenance.EXPERT),
        _make_review("bob", provenance=ReviewerProvenance.NON_EXPERT),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.SUBMITTED  # only 1 expert
    assert item.n_expert_fr == 1
    assert item.n_qualified_fr == 2  # supplementary count includes non-expert


# ---------------------------------------------------------------------------
# Issue 3: UNRESOLVABLE → COVERAGE_COMPLETE
# ---------------------------------------------------------------------------


def test_all_expert_unresolvable_is_coverage_complete_not_accepted():
    reviews = [
        _make_review(
            "alice",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
        _make_review(
            "bob",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.COVERAGE_COMPLETE
    assert item.has_conflict_fr is False
    assert item.has_conflict_en is False
    assert any("unresolvable" in n.lower() for n in item.notes)
    assert any("exclude" in n.lower() for n in item.notes)


def test_one_expert_acceptable_one_unresolvable_is_adjudication_required():
    # alice gives ACCEPTABLE, bob gives UNRESOLVABLE
    # → 1 usable signal < min_req=2 → ADJUDICATION_REQUIRED (insufficient usable)
    reviews = [
        _make_review("alice", provenance=ReviewerProvenance.EXPERT),
        _make_review(
            "bob",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.ADJUDICATION_REQUIRED
    assert any("insufficient usable" in n for n in item.notes)


def test_unresolvable_fr_acceptable_en_is_adjudication_required():
    # FR all-unresolvable with EN having signal → ADJUDICATION_REQUIRED
    # (FR has 0 usable signals, needs 2; not all-unresolvable across all langs because EN has signal)
    reviews = [
        _make_review(
            "alice",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
        _make_review(
            "bob",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2), target="both")
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.ADJUDICATION_REQUIRED
    assert any("fr" in n.lower() for n in item.notes)


# ---------------------------------------------------------------------------
# Issue 2: Expected items with zero submissions
# ---------------------------------------------------------------------------


def test_expected_item_with_zero_submissions_marked_insufficient():
    reviews = [
        _make_review("alice", item_id="ITEM-001", provenance=ReviewerProvenance.EXPERT),
        _make_review("bob", item_id="ITEM-001", provenance=ReviewerProvenance.EXPERT),
    ]
    summary = validate_review_coverage(
        reviews,
        _cfg(min_reviewers=2),
        expected_item_ids=frozenset({"ITEM-001", "ITEM-002"}),
    )
    assert summary.n_items_total == 2
    by_id = {ir.item_id: ir for ir in summary.items}
    assert by_id["ITEM-001"].status == ReviewCoverageStatus.EVALUATION_ACCEPTED
    assert by_id["ITEM-002"].status == ReviewCoverageStatus.INSUFFICIENT_COVERAGE
    assert any("no review" in n.lower() for n in by_id["ITEM-002"].notes)


def test_validate_coverage_for_outputs_missing_item():
    from nostradamus_research.evaluation.review_coverage import validate_coverage_for_outputs
    from nostradamus_research.evaluation.review_package import LinkedReview

    r1 = _make_review("alice", item_id="ITEM-001", provenance=ReviewerProvenance.EXPERT)
    r2 = _make_review("bob", item_id="ITEM-001", provenance=ReviewerProvenance.EXPERT)
    linked = [
        LinkedReview(r1, "RES-001", "RUN-001", "PSG-001", "A"),
        LinkedReview(r2, "RES-001", "RUN-001", "PSG-001", "A"),
    ]
    summary = validate_coverage_for_outputs(
        linked,
        frozenset({"RES-001", "RES-002"}),
        _cfg(min_reviewers=2),
    )
    assert summary.n_items_total == 2
    by_id = {ir.item_id: ir for ir in summary.items}
    assert by_id["RES-001"].status == ReviewCoverageStatus.EVALUATION_ACCEPTED
    assert by_id["RES-002"].status == ReviewCoverageStatus.INSUFFICIENT_COVERAGE


# ---------------------------------------------------------------------------
# Issue 5: Deduplication scope
# ---------------------------------------------------------------------------


def test_same_reviewer_across_different_items_both_credited():
    # alice reviews ITEM-001 and ITEM-002; dedup is per-item, not global
    reviews = [
        _make_review("alice", item_id="ITEM-001", provenance=ReviewerProvenance.EXPERT),
        _make_review("bob", item_id="ITEM-001", provenance=ReviewerProvenance.EXPERT),
        _make_review("alice", item_id="ITEM-002", provenance=ReviewerProvenance.EXPERT),
        _make_review("carol", item_id="ITEM-002", provenance=ReviewerProvenance.EXPERT),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.n_evaluation_accepted == 2
    by_id = {ir.item_id: ir for ir in summary.items}
    assert by_id["ITEM-001"].status == ReviewCoverageStatus.EVALUATION_ACCEPTED
    assert by_id["ITEM-002"].status == ReviewCoverageStatus.EVALUATION_ACCEPTED
    assert "alice" in by_id["ITEM-001"].reviewer_ids_expert
    assert "alice" in by_id["ITEM-002"].reviewer_ids_expert


def test_cross_import_same_item_same_reviewer_deduplication():
    # alice submits ITEM-001 twice (different review_ids, same reviewer_id), plus bob once
    reviews = [
        _make_review(
            "alice", review_id="R:ITEM-001:alice-pkg1", provenance=ReviewerProvenance.EXPERT
        ),
        _make_review(
            "alice", review_id="R:ITEM-001:alice-pkg2", provenance=ReviewerProvenance.EXPERT
        ),
        _make_review("bob", provenance=ReviewerProvenance.EXPERT),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.EVALUATION_ACCEPTED
    assert len(item.reviewer_ids_expert) == 2  # alice deduped + bob
    assert any("duplicate" in n for n in item.notes)


def test_language_specific_expert_coverage():
    # alice reviews FR only, bob reviews EN only → each language has only 1 expert
    reviews = [
        _make_review(
            "alice",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.ACCEPTABLE,
            judgement_en=None,
        ),
        _make_review(
            "bob",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=None,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2), target="both")
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.INSUFFICIENT_COVERAGE
    assert item.n_expert_fr == 1
    assert item.n_expert_en == 1


# ---------------------------------------------------------------------------
# R7 regression tests
# ---------------------------------------------------------------------------


def test_r7_fails_without_reviews(cfg):
    gate = evaluate_gate(cfg, schemas_current=True)
    by_id = {c.cid: c for c in gate.criteria}
    r7 = by_id["R7"]
    # R6 is not_evaluated (no non-mock runs), so R7 must also be not_evaluated
    # However if R6 is somehow evaluated and passing, R7 would fail.
    # On the current empty repo, R6 is not_evaluated so R7 is not_evaluated.
    assert r7.status in ("failed", "not_evaluated")


def test_r7_still_produces_defer_on_current_repo(cfg):
    gate = evaluate_gate(cfg, schemas_current=True)
    # The current repo has no real passages, so the recommendation must be "defer"
    assert gate.recommendation == "defer"


# ---------------------------------------------------------------------------
# Issue 1: boundary cases for usable signal threshold
# ---------------------------------------------------------------------------


def test_two_usable_signals_evaluation_accepted():
    # Both experts give ACCEPTABLE (2 usable ≥ min_req=2)
    reviews = [
        _make_review("alice", provenance=ReviewerProvenance.EXPERT),
        _make_review("bob", provenance=ReviewerProvenance.EXPERT),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert summary.items[0].status == ReviewCoverageStatus.EVALUATION_ACCEPTED


def test_one_usable_one_unresolvable_is_adjudication_not_accepted():
    # Exactly the boundary: 1 usable signal when 2 are required
    reviews = [
        _make_review(
            "alice",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.ACCEPTABLE,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
        _make_review(
            "bob",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.ADJUDICATION_REQUIRED
    # Note must mention insufficient usable signals, not conflict
    assert any("insufficient usable" in n for n in item.notes)
    # has_conflict must be False — this is not a disagreement, it's an absence of signal
    assert item.has_conflict_fr is False
    assert item.has_conflict_en is False


def test_fully_unresolvable_is_coverage_complete_not_adjudication():
    # Both unresolvable: a different state from partial-signal adjudication
    reviews = [
        _make_review(
            "alice",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
        _make_review(
            "bob",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    item = summary.items[0]
    assert item.status == ReviewCoverageStatus.COVERAGE_COMPLETE  # not ADJUDICATION_REQUIRED
    assert any("exclude" in n.lower() for n in item.notes)


# ---------------------------------------------------------------------------
# Issue 2: eligibility check
# ---------------------------------------------------------------------------


def test_assert_eligible_raises_for_coverage_complete():
    from nostradamus_research.evaluation.review_coverage import (
        CoverageEligibilityError,
        assert_eligible_for_calibration,
    )

    reviews = [
        _make_review(
            "alice",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
        _make_review(
            "bob",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNRESOLVABLE,
            judgement_en=ReviewJudgement.UNRESOLVABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    with pytest.raises(CoverageEligibilityError, match="coverage_complete"):
        assert_eligible_for_calibration(summary)


def test_assert_eligible_raises_for_insufficient_coverage():
    from nostradamus_research.evaluation.review_coverage import (
        CoverageEligibilityError,
        assert_eligible_for_calibration,
    )

    reviews = [_make_review("alice", provenance=ReviewerProvenance.EXPERT)]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    with pytest.raises(CoverageEligibilityError, match=r"insufficient_coverage|submitted"):
        assert_eligible_for_calibration(summary)


def test_assert_eligible_raises_for_adjudication_required():
    from nostradamus_research.evaluation.review_coverage import (
        CoverageEligibilityError,
        assert_eligible_for_calibration,
    )

    reviews = [
        _make_review(
            "alice",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.ACCEPTABLE,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
        _make_review(
            "bob",
            provenance=ReviewerProvenance.EXPERT,
            judgement_fr=ReviewJudgement.UNACCEPTABLE,
            judgement_en=ReviewJudgement.ACCEPTABLE,
        ),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    with pytest.raises(CoverageEligibilityError, match="adjudication"):
        assert_eligible_for_calibration(summary)


def test_assert_eligible_passes_for_evaluation_accepted():
    from nostradamus_research.evaluation.review_coverage import (
        assert_eligible_for_calibration,
    )

    reviews = [
        _make_review("alice", provenance=ReviewerProvenance.EXPERT),
        _make_review("bob", provenance=ReviewerProvenance.EXPERT),
    ]
    summary = validate_review_coverage(reviews, _cfg(min_reviewers=2))
    assert_eligible_for_calibration(summary)  # must not raise


# ---------------------------------------------------------------------------
# Issue 5: end-to-end R7 test
# ---------------------------------------------------------------------------


def test_r7_end_to_end(tmp_path, cfg):
    """
    Full R7 signal path using _evaluate_r7 with temporary files.
    Verifies: missing expected output → fail; full expert coverage + attestation → pass.
    """
    import json as _json

    from nostradamus_research.evaluation.review_coverage import _evaluate_r7
    from nostradamus_research.evaluation.review_package import LinkedReview, write_linked_reviews
    from nostradamus_research.models.enums import PipelineId

    runs_dir = tmp_path / "experiments" / "runs"
    reviews_dir = tmp_path / "data" / "annotations" / "reviews"
    attest_path = tmp_path / "data" / "annotations" / "reviewer_attestations.json"
    runs_dir.mkdir(parents=True)
    reviews_dir.mkdir(parents=True)
    attest_path.parent.mkdir(parents=True, exist_ok=True)

    # Create a minimal manifest for one completed non-mock run
    run_dir = runs_dir / "run_e2e_001"
    run_dir.mkdir()
    manifest = {
        "run_id": "run_e2e_001",
        "status": "completed",
        "is_mock": False,
        "evidence_level": "human_non_expert",  # not synthetic
        "pipeline": str(PipelineId.A_DIRECT),
        "provider": "mock",
        "model": "mock",
        "created_at": "2026-12-01T00:00:00Z",
        "description": "e2e test run",
        "provider_params": {},
        "prompt_templates": [],
        "dataset_path": "data/processed/passages.jsonl",
        "dataset_sha256": "abc",
        "passage_ids": ["PSG-E2E-001", "PSG-E2E-002"],
        "splits_included": [],
        "test_split_accessed": False,
        "test_access_reason": None,
        "data_origin_counts": {},
        "config_sha256": {},
        "git_commit": "deadbeef",
        "git_dirty": False,
        "package_version": "0.1",
        "python_version": "3.12",
        "dependency_lock_sha256": None,
        "retrieval_store_sha256": None,
        "n_results": 2,
        "n_failed": 0,
        "total_input_tokens": 0,
        "total_output_tokens": 0,
        "total_cost_usd": 0.0,
        "cost_note": "",
        "runtime_seconds": 1.0,
        "notes": [],
    }
    (run_dir / "manifest.json").write_text(_json.dumps(manifest), encoding="utf-8")

    # Create results.jsonl with two result IDs
    results_rows = [
        {
            "result_id": "RES-E2E-001",
            "is_mock": False,
            "data_origin": "historical_source",
            "run_id": "run_e2e_001",
            "passage_id": "PSG-E2E-001",
            "pipeline": str(PipelineId.A_DIRECT),
        },
        {
            "result_id": "RES-E2E-002",
            "is_mock": False,
            "data_origin": "historical_source",
            "run_id": "run_e2e_001",
            "passage_id": "PSG-E2E-002",
            "pipeline": str(PipelineId.A_DIRECT),
        },
    ]
    (run_dir / "results.jsonl").write_text(
        "\n".join(_json.dumps(r) for r in results_rows), encoding="utf-8"
    )

    covered = {PipelineId.A_DIRECT}  # R6 has at least pipeline A_DIRECT

    # --- Scenario 1: no reviews at all → fail ---
    status, detail = _evaluate_r7(
        runs_dir,
        reviews_dir,
        attest_path,
        cfg.evaluation.review,
        cfg.evaluation.correctness.target,
        covered,
    )
    assert status == "failed"
    assert (
        "No evaluated outputs" in detail
        or "insufficient" in detail.lower()
        or "No reviews" in detail.lower()
    )

    # --- Scenario 2: only RES-E2E-001 reviewed (RES-E2E-002 missing) → fail ---
    r1 = _make_review(
        "alice-expert", item_id="linked-item-001", provenance=ReviewerProvenance.EXPERT
    )
    r2 = _make_review("bob-expert", item_id="linked-item-001", provenance=ReviewerProvenance.EXPERT)
    linked_partial = [
        LinkedReview(r1, "RES-E2E-001", "run_e2e_001", "PSG-E2E-001", str(PipelineId.A_DIRECT)),
        LinkedReview(r2, "RES-E2E-001", "run_e2e_001", "PSG-E2E-001", str(PipelineId.A_DIRECT)),
    ]
    write_linked_reviews(reviews_dir / "linked_partial.jsonl", linked_partial)
    status, detail = _evaluate_r7(
        runs_dir,
        reviews_dir,
        attest_path,
        cfg.evaluation.review,
        cfg.evaluation.correctness.target,
        covered,
    )
    assert status == "failed"
    assert "insufficient" in detail.lower() or "incomplete" in detail.lower()

    # --- Scenario 3: both outputs reviewed by 2 experts but no attestation → fail ---
    r3 = _make_review(
        "alice-expert", item_id="linked-item-002", provenance=ReviewerProvenance.EXPERT
    )
    r4 = _make_review("bob-expert", item_id="linked-item-002", provenance=ReviewerProvenance.EXPERT)
    linked_full = [
        *linked_partial,
        LinkedReview(r3, "RES-E2E-002", "run_e2e_001", "PSG-E2E-002", str(PipelineId.A_DIRECT)),
        LinkedReview(r4, "RES-E2E-002", "run_e2e_001", "PSG-E2E-002", str(PipelineId.A_DIRECT)),
    ]
    # Remove partial file and write full
    (reviews_dir / "linked_partial.jsonl").unlink()
    write_linked_reviews(reviews_dir / "linked_full.jsonl", linked_full)
    status, detail = _evaluate_r7(
        runs_dir,
        reviews_dir,
        attest_path,
        cfg.evaluation.review,
        cfg.evaluation.correctness.target,
        covered,
    )
    assert status == "failed"
    assert "not attested" in detail.lower() or "attestation" in detail.lower()

    # --- Scenario 4: attestation with missing how_independence_verified → fail ---
    bad_attest = {
        "attested_by": "Test Lead",
        "attested_on": "2026-12-01",
        "reviewers": [
            {
                "reviewer_id": "alice-expert",
                "independence_confirmed": True,
                "qualification": "expert",
            },  # missing how_independence_verified
            {
                "reviewer_id": "bob-expert",
                "independence_confirmed": True,
                "qualification": "expert",
            },  # missing how_independence_verified
        ],
    }
    attest_path.write_text(_json.dumps(bad_attest), encoding="utf-8")
    status, detail = _evaluate_r7(
        runs_dir,
        reviews_dir,
        attest_path,
        cfg.evaluation.review,
        cfg.evaluation.correctness.target,
        covered,
    )
    assert status == "failed"
    # Both reviewers should be unattested (no how_independence_verified)
    assert (
        "alice-expert" in detail
        or "unattested" in detail.lower()
        or "independence" in detail.lower()
    )

    # --- Scenario 5: full valid attestation → pass ---
    good_attest = {
        "attested_by": "Test Lead",
        "attested_on": "2026-12-01",
        "reviewers": [
            {
                "reviewer_id": "alice-expert",
                "independence_confirmed": True,
                "qualification": "expert",
                "how_independence_verified": "signed declaration of no conflict of interest filed",
            },
            {
                "reviewer_id": "bob-expert",
                "independence_confirmed": True,
                "qualification": "expert",
                "how_independence_verified": "signed declaration of no conflict of interest filed",
            },
        ],
    }
    attest_path.write_text(_json.dumps(good_attest), encoding="utf-8")
    status, detail = _evaluate_r7(
        runs_dir,
        reviews_dir,
        attest_path,
        cfg.evaluation.review,
        cfg.evaluation.correctness.target,
        covered,
    )
    assert status == "passed"
    assert "Test Lead" in detail
