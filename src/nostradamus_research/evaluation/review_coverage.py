from __future__ import annotations

import contextlib
import json
from collections import defaultdict
from collections.abc import Sequence
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict

from ..config import ReviewConfig
from ..models.enums import ReviewerProvenance, ReviewJudgement
from ..models.review import HumanReview

_INDEPENDENCE_LIMITATION = (
    "Reviewer independence (no coordination, no conflict of interest) cannot be automatically "
    "verified from submission metadata alone. Items at EVALUATION_ACCEPTED require human "
    "attestation of reviewer independence before milestone R7 can pass.",
)


class ReviewCoverageStatus(StrEnum):
    SUBMITTED = "submitted"
    INSUFFICIENT_COVERAGE = "insufficient_coverage"
    COVERAGE_COMPLETE = "coverage_complete"
    ADJUDICATION_REQUIRED = "adjudication_required"
    EVALUATION_ACCEPTED = "evaluation_accepted"


class ItemCoverageResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    item_id: str
    status: ReviewCoverageStatus
    n_expert_fr: int
    n_expert_en: int
    n_qualified_fr: int
    n_qualified_en: int
    reviewer_ids_expert: tuple[str, ...]
    reviewer_ids_qualified: tuple[str, ...]
    has_conflict_fr: bool
    has_conflict_en: bool
    notes: tuple[str, ...]


class ReviewCoverageSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: tuple[ItemCoverageResult, ...]
    min_reviewers_required: int
    n_items_total: int
    n_submitted: int
    n_insufficient_coverage: int
    n_coverage_complete: int
    n_adjudication_required: int
    n_evaluation_accepted: int
    limitations: tuple[str, ...]


def _has_fr(r: HumanReview) -> bool:
    return r.judgement_fr is not None


def _has_en(r: HumanReview) -> bool:
    return r.judgement_en is not None


def _conflicts(judgements: list[ReviewJudgement]) -> bool:
    non_unres = [j for j in judgements if j != ReviewJudgement.UNRESOLVABLE]
    return ReviewJudgement.ACCEPTABLE in non_unres and ReviewJudgement.UNACCEPTABLE in non_unres


def _empty_item(item_id: str) -> ItemCoverageResult:
    return ItemCoverageResult(
        item_id=item_id,
        status=ReviewCoverageStatus.INSUFFICIENT_COVERAGE,
        n_expert_fr=0,
        n_expert_en=0,
        n_qualified_fr=0,
        n_qualified_en=0,
        reviewer_ids_expert=(),
        reviewer_ids_qualified=(),
        has_conflict_fr=False,
        has_conflict_en=False,
        notes=("no review submissions received for this output",),
    )


def _assess_item(
    item_id: str,
    reviews: list[HumanReview],
    min_req: int,
    target: str,
) -> ItemCoverageResult:
    notes: list[str] = []

    # Step 1 — Partition by provenance
    experts = [r for r in reviews if r.reviewer_provenance is ReviewerProvenance.EXPERT]
    qualified = [
        r for r in reviews if r.reviewer_provenance is not ReviewerProvenance.SYNTHETIC_FIXTURE
    ]
    n_synthetic = len(reviews) - len(qualified)
    n_non_expert = len(qualified) - len(experts)

    if n_synthetic > 0:
        notes.append(f"{n_synthetic} synthetic reviewer(s) excluded from coverage count")
    if n_non_expert > 0:
        notes.append(
            f"{n_non_expert} non-expert reviewer(s) counted as supplementary only; "
            "do not satisfy expert minimum for R7"
        )

    # Step 2 — Deduplicate experts by reviewer_id (keep first per ID)
    seen_expert_ids: set[str] = set()
    deduped_experts: list[HumanReview] = []
    n_expert_dropped = 0
    for r in experts:
        if r.reviewer_id in seen_expert_ids:
            n_expert_dropped += 1
        else:
            seen_expert_ids.add(r.reviewer_id)
            deduped_experts.append(r)
    if n_expert_dropped > 0:
        notes.append(f"{n_expert_dropped} duplicate submission(s) by the same reviewer_id dropped")

    # Step 3 — Deduplicate all qualified by reviewer_id (keep first per ID)
    seen_qual_ids: set[str] = set()
    deduped_qual: list[HumanReview] = []
    for r in qualified:
        if r.reviewer_id not in seen_qual_ids:
            seen_qual_ids.add(r.reviewer_id)
            deduped_qual.append(r)

    expert_ids = tuple(r.reviewer_id for r in deduped_experts)
    qualified_ids = tuple(r.reviewer_id for r in deduped_qual)

    # Step 4 — Compute per-language counts
    need_fr = target in ("fr", "both")
    need_en = target in ("en", "both")

    expert_fr = [r for r in deduped_experts if _has_fr(r)]
    expert_en = [r for r in deduped_experts if _has_en(r)]
    qual_fr = [r for r in deduped_qual if _has_fr(r)]
    qual_en = [r for r in deduped_qual if _has_en(r)]

    n_expert_fr = len(expert_fr)
    n_expert_en = len(expert_en)
    n_qual_fr = len(qual_fr)
    n_qual_en = len(qual_en)

    # Step 5 — Conflict detection (expert reviewers only)
    fr_judgements = [r.judgement_fr for r in expert_fr if r.judgement_fr is not None]
    en_judgements = [r.judgement_en for r in expert_en if r.judgement_en is not None]
    has_conflict_fr = _conflicts(fr_judgements)
    has_conflict_en = _conflicts(en_judgements)

    # Step 6 — Status assignment (mutually exclusive, most precise)
    n_total_expert = len(deduped_experts)

    if n_total_expert == 0:
        notes.append("no EXPERT-provenance reviewers found")
        status = ReviewCoverageStatus.INSUFFICIENT_COVERAGE

    elif n_total_expert == 1 and min_req > 1:
        status = ReviewCoverageStatus.SUBMITTED  # first qualifying expert has reviewed

    else:  # n_total_expert >= min_req candidates — check per-language
        fr_ok = not need_fr or n_expert_fr >= min_req
        en_ok = not need_en or n_expert_en >= min_req
        if not fr_ok or not en_ok:
            langs = []
            if not fr_ok:
                langs.append(f"fr ({n_expert_fr}/{min_req})")
            if not en_ok:
                langs.append(f"en ({n_expert_en}/{min_req})")
            notes.append(f"insufficient expert coverage: {', '.join(langs)}")
            status = ReviewCoverageStatus.INSUFFICIENT_COVERAGE
        else:
            # Minimum expert coverage met; check usable signal per language
            usable_fr = [
                r for r in expert_fr if r.judgement_fr not in (None, ReviewJudgement.UNRESOLVABLE)
            ]
            usable_en = [
                r for r in expert_en if r.judgement_en not in (None, ReviewJudgement.UNRESOLVABLE)
            ]
            n_usable_fr = len(usable_fr)
            n_usable_en = len(usable_en)

            # All-unresolvable: no usable signal for any required language
            fr_all_unres = need_fr and n_expert_fr > 0 and n_usable_fr == 0
            en_all_unres = need_en and n_expert_en > 0 and n_usable_en == 0
            all_unres_all_langs = (not need_fr or fr_all_unres) and (not need_en or en_all_unres)

            # Usable signal coverage check
            fr_signal_ok = not need_fr or n_usable_fr >= min_req
            en_signal_ok = not need_en or n_usable_en >= min_req

            if all_unres_all_langs:
                notes.append("all expert judgements are unresolvable for required language(s)")
                notes.append("exclude from correctness/calibration denominators")
                status = ReviewCoverageStatus.COVERAGE_COMPLETE

            elif not fr_signal_ok or not en_signal_ok:
                # Insufficient usable signal (some or all UNRESOLVABLE, but not all-unresolvable
                # across all required languages)
                insufficient_langs = []
                if need_fr and not fr_signal_ok:
                    insufficient_langs.append(f"fr ({n_usable_fr}/{min_req} usable)")
                if need_en and not en_signal_ok:
                    insufficient_langs.append(f"en ({n_usable_en}/{min_req} usable)")
                notes.append(
                    f"insufficient usable expert judgements for language(s): "
                    f"{', '.join(insufficient_langs)}; "
                    f"require ≥{min_req} non-UNRESOLVABLE expert judgements per required language"
                )
                status = ReviewCoverageStatus.ADJUDICATION_REQUIRED

            elif has_conflict_fr or has_conflict_en:
                conflict_langs = []
                if need_fr and has_conflict_fr:
                    conflict_langs.append("fr")
                if need_en and has_conflict_en:
                    conflict_langs.append("en")
                notes.append(f"conflicting judgements for language(s): {', '.join(conflict_langs)}")
                status = ReviewCoverageStatus.ADJUDICATION_REQUIRED

            else:
                notes.append(
                    "expert coverage structurally complete; independence requires human attestation"
                )
                status = ReviewCoverageStatus.EVALUATION_ACCEPTED

    return ItemCoverageResult(
        item_id=item_id,
        status=status,
        n_expert_fr=n_expert_fr,
        n_expert_en=n_expert_en,
        n_qualified_fr=n_qual_fr,
        n_qualified_en=n_qual_en,
        reviewer_ids_expert=expert_ids,
        reviewer_ids_qualified=qualified_ids,
        has_conflict_fr=has_conflict_fr,
        has_conflict_en=has_conflict_en,
        notes=tuple(notes),
    )


def _build_summary(item_results: list[ItemCoverageResult], min_req: int) -> ReviewCoverageSummary:
    counts: dict[ReviewCoverageStatus, int] = defaultdict(int)
    for ir in item_results:
        counts[ir.status] += 1
    return ReviewCoverageSummary(
        items=tuple(item_results),
        min_reviewers_required=min_req,
        n_items_total=len(item_results),
        n_submitted=counts[ReviewCoverageStatus.SUBMITTED],
        n_insufficient_coverage=counts[ReviewCoverageStatus.INSUFFICIENT_COVERAGE],
        n_coverage_complete=counts[ReviewCoverageStatus.COVERAGE_COMPLETE],
        n_adjudication_required=counts[ReviewCoverageStatus.ADJUDICATION_REQUIRED],
        n_evaluation_accepted=counts[ReviewCoverageStatus.EVALUATION_ACCEPTED],
        limitations=_INDEPENDENCE_LIMITATION,
    )


def validate_review_coverage(
    reviews: Sequence[HumanReview],
    review_cfg: ReviewConfig,
    target: str = "both",
    *,
    expected_item_ids: frozenset[str] | None = None,
) -> ReviewCoverageSummary:
    min_req = review_cfg.min_reviewers_per_item

    if not reviews and not expected_item_ids:
        return ReviewCoverageSummary(
            items=(),
            min_reviewers_required=min_req,
            n_items_total=0,
            n_submitted=0,
            n_insufficient_coverage=0,
            n_coverage_complete=0,
            n_adjudication_required=0,
            n_evaluation_accepted=0,
            limitations=_INDEPENDENCE_LIMITATION,
        )

    by_item: dict[str, list[HumanReview]] = defaultdict(list)
    for r in reviews:
        by_item[r.review_item_id].append(r)

    item_results: list[ItemCoverageResult] = []

    # Items in expected_item_ids with no reviews get _empty_item entries
    if expected_item_ids:
        for item_id in sorted(expected_item_ids - set(by_item)):
            item_results.append(_empty_item(item_id))

    for item_id, item_reviews in by_item.items():
        item_results.append(_assess_item(item_id, item_reviews, min_req, target))

    return _build_summary(item_results, min_req)


def validate_coverage_for_outputs(
    linked_reviews: Sequence[Any],  # LinkedReview objects: .review: HumanReview, .result_id: str
    expected_result_ids: frozenset[str],
    review_cfg: ReviewConfig,
    target: str = "both",
) -> ReviewCoverageSummary:
    """Coverage validation keyed by result_id, for use by the milestone gate.

    Items in expected_result_ids with no linked reviews get INSUFFICIENT_COVERAGE.
    Items with reviews are assessed using the same expert-only logic.
    """
    by_result: dict[str, list[HumanReview]] = defaultdict(list)
    for lr in linked_reviews:
        by_result[lr.result_id].append(lr.review)

    min_req = review_cfg.min_reviewers_per_item
    item_results: list[ItemCoverageResult] = []

    for result_id in sorted(expected_result_ids - set(by_result)):
        item_results.append(_empty_item(result_id))

    for result_id, reviews_for_item in by_result.items():
        item_results.append(_assess_item(result_id, reviews_for_item, min_req, target))

    return _build_summary(item_results, min_req)


class CoverageEligibilityError(ValueError):
    """Raised when reviewed items are not all at EVALUATION_ACCEPTED."""


def assert_eligible_for_calibration(summary: ReviewCoverageSummary) -> None:
    """Raise CoverageEligibilityError if any items are not at EVALUATION_ACCEPTED.

    Items at COVERAGE_COMPLETE, ADJUDICATION_REQUIRED, INSUFFICIENT_COVERAGE or
    SUBMITTED must be excluded from correctness and calibration analyses.
    """
    ineligible = summary.n_items_total - summary.n_evaluation_accepted
    if ineligible == 0:
        return
    details: list[str] = []
    if summary.n_insufficient_coverage:
        details.append(f"{summary.n_insufficient_coverage} insufficient_coverage")
    if summary.n_submitted:
        details.append(f"{summary.n_submitted} submitted")
    if summary.n_coverage_complete:
        details.append(f"{summary.n_coverage_complete} coverage_complete (all unresolvable)")
    if summary.n_adjudication_required:
        details.append(
            f"{summary.n_adjudication_required} adjudication_required (partial/conflicting)"
        )
    raise CoverageEligibilityError(
        f"{ineligible} of {summary.n_items_total} items are not eligible for calibration: "
        + "; ".join(details)
    )


def _evaluate_r7(
    runs_dir: Path,
    reviews_dir: Path,
    attestation_path: Path,
    review_cfg: ReviewConfig,
    target: str,
    covered: set,  # set of pipelines with real runs (from R6)
) -> tuple[str, str]:  # (status, detail) where status ∈ {"passed","failed","not_evaluated"}
    """Extract R7 evaluation for unit testing. Called by evaluate_gate."""
    from ..utils.jsonl import read_jsonl  # local import
    from .review_package import read_linked_reviews  # local import to avoid circular

    if not covered:
        return "not_evaluated", "requires R6 (non-synthetic, non-mock runs)"

    # Collect expected result_ids from runs
    expected: set[str] = set()
    for manifest_path in sorted(runs_dir.glob("*/manifest.json")):
        with contextlib.suppress(Exception):
            m = json.loads(manifest_path.read_text(encoding="utf-8"))
            if m.get("is_mock"):
                continue
            if m.get("evidence_level") == "synthetic_fixture":
                continue
            if m.get("status") not in ("completed", "partial"):
                continue
            results_path = manifest_path.parent / "results.jsonl"
            if not results_path.exists():
                continue
            for _, row in read_jsonl(results_path):
                with contextlib.suppress(Exception):
                    rid = row.get("result_id")
                    if (
                        rid
                        and not row.get("error")
                        and not row.get("is_mock")
                        and row.get("data_origin") != "synthetic_fixture"
                    ):
                        expected.add(rid)

    # Load all linked reviews
    linked: list[Any] = []
    if reviews_dir.exists():
        for lf in sorted(reviews_dir.glob("*.jsonl")):
            with contextlib.suppress(Exception):
                linked.extend(read_linked_reviews(lf))

    min_req = review_cfg.min_reviewers_per_item

    if not expected and not linked:
        return (
            "failed",
            f"No evaluated outputs or reviews found; complete coverage requires "
            f"≥{min_req} distinct expert reviewers per output.",
        )

    summary = validate_coverage_for_outputs(linked, frozenset(expected), review_cfg, target)
    n = summary.n_items_total

    all_accepted = (
        n > 0
        and summary.n_evaluation_accepted == n
        and summary.n_coverage_complete == 0
        and summary.n_adjudication_required == 0
        and summary.n_submitted == 0
        and summary.n_insufficient_coverage == 0
    )

    if not all_accepted:
        parts: list[str] = []
        if summary.n_insufficient_coverage:
            parts.append(f"{summary.n_insufficient_coverage} with no/insufficient expert reviews")
        if summary.n_submitted:
            parts.append(f"{summary.n_submitted} submitted (only 1 expert)")
        if summary.n_coverage_complete:
            parts.append(f"{summary.n_coverage_complete} unresolvable (excluded from correctness)")
        if summary.n_adjudication_required:
            parts.append(f"{summary.n_adjudication_required} adjudication_required")
        detail = (f"{n} items: " + "; ".join(parts)) if parts else f"{n} items; coverage incomplete"
        return "failed", detail

    # All accepted — check independence attestation
    if not attestation_path.exists():
        return (
            "failed",
            f"All {n} items at evaluation_accepted but reviewer independence not attested. "
            "Create data/annotations/reviewer_attestations.json per schema.",
        )

    try:
        attest = json.loads(attestation_path.read_text(encoding="utf-8"))
        if not attest.get("attested_by") or not attest.get("attested_on"):
            return "failed", "Attestation missing required 'attested_by' or 'attested_on'."
        # Require: independence_confirmed + qualification + how_independence_verified
        # Prevents rubber-stamp attestation with empty evidence fields
        attested = {
            r["reviewer_id"]
            for r in attest.get("reviewers", [])
            if (
                r.get("independence_confirmed")
                and r.get("qualification")
                and r.get("how_independence_verified")
            )
        }
        all_expert_ids = {rid for item in summary.items for rid in item.reviewer_ids_expert}
        unattested = all_expert_ids - attested
        if unattested:
            return "failed", f"Independence not attested for reviewer(s): {sorted(unattested)}"
        return (
            "passed",
            f"All {n} items accepted; independence attested by {attest.get('attested_by', 'unknown')}",
        )
    except (json.JSONDecodeError, KeyError, OSError):
        return (
            "failed",
            "Attestation file at data/annotations/reviewer_attestations.json is malformed.",
        )
