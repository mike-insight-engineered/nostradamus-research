"""MQM-style error taxonomy, automated metrics, blinded human review and agreement."""

from .review_coverage import (
    CoverageEligibilityError,
    ItemCoverageResult,
    ReviewCoverageStatus,
    ReviewCoverageSummary,
    assert_eligible_for_calibration,
    validate_coverage_for_outputs,
    validate_review_coverage,
)

__all__ = [
    "CoverageEligibilityError",
    "ItemCoverageResult",
    "ReviewCoverageStatus",
    "ReviewCoverageSummary",
    "assert_eligible_for_calibration",
    "validate_coverage_for_outputs",
    "validate_review_coverage",
]
