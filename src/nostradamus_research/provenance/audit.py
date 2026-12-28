"""Corpus-level provenance and licensing audit."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from ..models.enums import (
    COMMITTABLE_RIGHTS,
    DataOrigin,
    RecordType,
    TranslatorType,
    VerificationStatus,
    status_rank,
)
from ..models.passage import Passage
from .registry import SourceRegistry

# ---------------------------------------------------------------------------
# Known template phrases used when creating registry records at specific rungs.
# These are TARGETED string checks for a specific, known template phrase —
# not broad pattern-matching rules.  Each tuple is (minimum_status, phrase):
# a warning fires when a source is at or above minimum_status and its
# outstanding_work still contains the phrase.
# ---------------------------------------------------------------------------
_STALE_OW_PHRASES: list[tuple[VerificationStatus, str]] = [
    (VerificationStatus.LOCATED, "Locate a digitised exemplar"),
    (VerificationStatus.PROVENANCE_CHECKED, "to reach provenance_checked"),
]

# Template phrases in uncertainty_notes that become inaccurate once a source
# has been advanced to the named status.
_STALE_UN_PHRASES: list[tuple[VerificationStatus, str]] = [
    (
        VerificationStatus.PROVENANCE_CHECKED,
        "no person has yet compared them with the physical or facsimile title page",
    ),
    (
        VerificationStatus.PROVENANCE_CHECKED,
        "NOT yet checked against a catalogue record",
    ),
]


@dataclass(frozen=True)
class AuditIssue:
    severity: Literal["error", "warning"]
    record_id: str
    code: str
    message: str


@dataclass
class ProvenanceAudit:
    issues: list[AuditIssue] = field(default_factory=list)
    n_sources: int = 0
    n_passages: int = 0

    @property
    def errors(self) -> list[AuditIssue]:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[AuditIssue]:
        return [i for i in self.issues if i.severity == "warning"]

    @property
    def ok(self) -> bool:
        return not self.errors

    def add(self, severity: Literal["error", "warning"], rid: str, code: str, msg: str) -> None:
        self.issues.append(AuditIssue(severity, rid, code, msg))


def audit_corpus(
    registry: SourceRegistry,
    passages: list[Passage],
    *,
    forbid_synthetic: bool = True,
    minimum_status: VerificationStatus = VerificationStatus.TRANSCRIPTION_VERIFIED,
) -> ProvenanceAudit:
    """Cross-check passages against the source registry and rights policy."""
    audit = ProvenanceAudit(n_sources=len(registry), n_passages=len(passages))

    for src in registry:
        if forbid_synthetic and src.data_origin is DataOrigin.SYNTHETIC_FIXTURE:
            audit.add("error", src.source_id, "synthetic_in_registry",
                      "synthetic fixture source present in the research registry")  # fmt: skip
        if src.verification_status is VerificationStatus.CANDIDATE and not src.outstanding_work:
            audit.add("warning", src.source_id, "no_outstanding_work",
                      "candidate source lists no outstanding verification work")  # fmt: skip
        if src.rights_status not in COMMITTABLE_RIGHTS and src.record_type is RecordType.WITNESS:
            audit.add("warning", src.source_id, "rights_unconfirmed",
                      f"rights status '{src.rights_status}': do not commit scans or long extracts")  # fmt: skip

    seen_ids: set[str] = set()
    for p in passages:
        pid = p.passage_id
        if pid in seen_ids:
            audit.add("error", pid, "duplicate_passage_id", "passage_id appears more than once")
        seen_ids.add(pid)
        if forbid_synthetic and p.data_origin is DataOrigin.SYNTHETIC_FIXTURE:
            audit.add("error", pid, "synthetic_in_corpus",
                      "synthetic fixture passage present in the research corpus")  # fmt: skip
        if p.source_id not in registry:
            audit.add("error", pid, "unknown_source", f"source {p.source_id} is not registered")
            continue
        src = registry.get(p.source_id)
        if src.record_type is not RecordType.WITNESS:
            audit.add("error", pid, "source_not_witness",
                      f"passages must cite a witness record, not a {src.record_type}")  # fmt: skip
        if src.verification_status is VerificationStatus.REJECTED:
            audit.add("error", pid, "rejected_source", "cites a rejected source")
        elif status_rank(p.verification_status) > status_rank(
            src.verification_status
        ) and status_rank(p.verification_status) <= status_rank(
            VerificationStatus.PROVENANCE_CHECKED
        ):
            audit.add("error", pid, "status_exceeds_source",
                      f"passage status '{p.verification_status}' exceeds source status "
                      f"'{src.verification_status}'")  # fmt: skip
        if status_rank(p.verification_status) >= status_rank(
            VerificationStatus.TRANSCRIPTION_VERIFIED
        ) and status_rank(src.verification_status) < status_rank(
            VerificationStatus.PROVENANCE_CHECKED
        ):
            audit.add("error", pid, "unauthenticated_witness",
                      "verified transcription from a witness whose provenance is not checked")  # fmt: skip
        if status_rank(p.verification_status) < status_rank(minimum_status):
            audit.add("warning", pid, "below_inclusion_status",
                      f"status '{p.verification_status}' is below the inclusion minimum "
                      f"'{minimum_status}'; excluded from calibration runs")  # fmt: skip
        if src.rights_status not in COMMITTABLE_RIGHTS:
            audit.add("warning", pid, "transcription_rights",
                      f"source rights '{src.rights_status}': confirm the transcription may be "
                      "stored in this repository")  # fmt: skip
        if p.work_id != (src.work_id or p.work_id):
            audit.add("warning", pid, "work_id_mismatch",
                      f"passage work_id '{p.work_id}' differs from source work_id '{src.work_id}'")  # fmt: skip
        if not p.reference_translations:
            audit.add("warning", pid, "no_references", "no reference translations recorded")
        for ref in p.reference_translations:
            if ref.rights_status not in COMMITTABLE_RIGHTS:
                audit.add("warning", ref.reference_id, "reference_rights",
                          f"reference rights '{ref.rights_status}': confirm before committing text")  # fmt: skip
            if not ref.independent_of_evaluated_models:
                audit.add("error", ref.reference_id, "reference_not_independent",
                          "reference translation is not independent of the evaluated models")  # fmt: skip
            if ref.translator_type is TranslatorType.MACHINE:
                audit.add("error", ref.reference_id, "machine_reference",
                          "machine output cannot serve as a calibration reference")  # fmt: skip
    return audit


def audit_source_consistency(registry: SourceRegistry) -> ProvenanceAudit:
    """Warn about cross-field contradictions in source records.

    Issues *warnings* only; never automatically changes evidence or status.
    Checks are based on specific, testable conditions and known template phrases —
    not broad text-matching rules.

    - ``stale_outstanding_work``: an outstanding_work item refers to a task that the
      source's current verification_status implies has already been completed.
    - ``stale_uncertainty_notes``: uncertainty_notes contains boilerplate language that
      was written before verification work was performed.
    """
    audit = ProvenanceAudit(n_sources=len(registry), n_passages=0)
    for src in registry:
        rank = status_rank(src.verification_status)
        for min_status, phrase in _STALE_OW_PHRASES:
            if rank >= status_rank(min_status):
                for item in src.outstanding_work:
                    if phrase in item:
                        audit.add(
                            "warning",
                            src.source_id,
                            "stale_outstanding_work",
                            f"source is at '{src.verification_status}' but outstanding_work "
                            f"item contains '{phrase}'; this item may already be completed",
                        )
        if src.uncertainty_notes:
            for min_status, phrase in _STALE_UN_PHRASES:
                if rank >= status_rank(min_status) and phrase in src.uncertainty_notes:
                    audit.add(
                        "warning",
                        src.source_id,
                        "stale_uncertainty_notes",
                        f"source is at '{src.verification_status}' but uncertainty_notes "
                        f"contains '{phrase}'; this may be outdated boilerplate",
                    )
    return audit


def audit_references_for_calibration(passages: list[Passage]) -> ProvenanceAudit:
    """Return errors for passages whose reference translations have uncleared rights.

    This is an enforceable calibration boundary: a reference translation with
    ``rights_status`` of ``unknown``, ``restricted`` or ``not_permitted`` cannot
    serve as a calibration benchmark.  Call this before ``build_items()`` and abort
    if the returned audit has errors.

    Preserves the ability to store incomplete candidate records: passages with no
    reference translations, or with references whose rights are under investigation,
    simply must not enter the calibration denominator until rights are confirmed.
    """
    audit = ProvenanceAudit(n_sources=0, n_passages=len(passages))
    for p in passages:
        for ref in p.reference_translations:
            if ref.rights_status not in COMMITTABLE_RIGHTS:
                audit.add(
                    "error",
                    ref.reference_id,
                    "reference_rights_uncalibrated",
                    f"reference translation '{ref.reference_id}' on passage '{p.passage_id}' "
                    f"has rights_status '{ref.rights_status}'; references with uncleared rights "
                    "cannot be used as calibration benchmarks",
                )
    return audit
