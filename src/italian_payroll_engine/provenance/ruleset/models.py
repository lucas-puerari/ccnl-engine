"""Shared provenance model for bundled rulesets.

Every ruleset in the knowledge base (a CCNL contract, a tax/INPS year file, a
surtax year file) carries a :class:`RulesetIdentity` that gives it a stable
identity, versioning, validity window and an integrity hash.  The loaders
expose this block so that a payroll result can record
exactly which ruleset versions produced a pay calculation, making the result
reproducible years later.
"""

from __future__ import annotations

import hashlib
import json
from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

#: How a payload is written before hashing: one text for one content.
_CANONICAL_JSON = json.JSONEncoder(
    sort_keys=True, separators=(",", ":"), ensure_ascii=False
)


class VerificationStatus(StrEnum):
    """Whether the record of one rule was checked against its source.

    Attributes:
        VERIFIED: A named reviewer, a person or an AI model, checked the
            key values against the sources and recorded it.
        UNVERIFIED: No review is recorded.
        NEEDS_REVIEW: A review found values to correct or to re-check.
    """

    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    NEEDS_REVIEW = "needs_review"


class SourceType(StrEnum):
    """Origin classification of the data behind a ruleset.

    Values:
        official_primary: Official text published by the signing parties
            or a government body (e.g. CNEL, MEF, INPS circulars).
        contracting_party: Published directly by one of the parties
            (employer federation or union), but not an official consolidated
            text.
        institutional_secondary: Published by a public institution but
            derived from primary sources (e.g. CNEL summaries, INPS guides).
        commercial_secondary: Third-party commercial site or aggregator
            (e.g. lavoro-economia.it, contractivo.it).
        derived: Values computed by back-calculation or inference from other
            known values; no direct source quote.
        estimated: Values approximated without a primary source; confidence
            cannot reach ``high`` without an explicit human review.
    """

    OFFICIAL_PRIMARY = "official_primary"
    CONTRACTING_PARTY = "contracting_party"
    INSTITUTIONAL_SECONDARY = "institutional_secondary"
    COMMERCIAL_SECONDARY = "commercial_secondary"
    DERIVED = "derived"
    ESTIMATED = "estimated"


class RulesetReadiness(StrEnum):
    """Who checked the values of a CCNL ruleset, on one ladder.

    It says who checked, not how much is modelled: that is completeness, and
    a ruleset must be complete before it climbs above ``draft``.

    Values:
        draft: Read from its sources and traced.  Nobody checked the values
            again, or part of the contract is still to be modelled.  Good
            for estimates and for trying the engine.
        ai_verified: The model of the contract is complete, an AI review apart
            from the extraction checked the values on the signed text, and
            at least one payslip was compared with an output the engine did
            not produce.  Payable in ``operational`` mode.
        human_verified: As ``ai_verified``, and a person checked again on the
            signed text every value the AI reviews list.  The review log
            records the role, the day and the values, never the name.
    """

    DRAFT = "draft"
    AI_VERIFIED = "ai_verified"
    HUMAN_VERIFIED = "human_verified"


def source_hash(payload: object) -> str:
    """Return a stable sha256 hex digest of *payload*.

    The payload is serialised with sorted keys, compact separators and
    ``ensure_ascii=False`` so the digest is deterministic across runs,
    platforms and Python versions.

    Any key named ``source_hash`` (typically the nested ``ruleset.source_hash``
    of the very payload being hashed) is stripped recursively before hashing,
    so the recorded digest never depends on itself.

    Args:
        payload: Any JSON-serialisable object (typically the raw ruleset dict).

    Returns:
        A 64-character lowercase hex digest.
    """
    serialised = _CANONICAL_JSON.encode(_strip_hash_fields(payload))
    return hashlib.sha256(serialised.encode()).hexdigest()


def _strip_hash_fields(value: object) -> object:
    """Recursively remove every ``source_hash`` key from *value*.

    Returns:
        *value* with all ``source_hash`` entries removed, ``None`` included.
    """
    if isinstance(value, dict):
        return {
            k: _strip_hash_fields(v) for k, v in value.items() if k != "source_hash"
        }
    if isinstance(value, list):
        return [_strip_hash_fields(v) for v in value]
    return value


class RulesetIdentity(BaseModel):
    """Identity and provenance metadata for a single ruleset.

    Attributes:
        id: Stable identifier for the ruleset
            (e.g. ``"ccnl/metalmeccanico-federmeccanica"`` or
            ``"tax/2026/industria"``).
        version: Dataset version this ruleset ships in
            (e.g. ``"2026.1"`` — the knowledge base ``__version__``).
        effective_from: First date the ruleset is applicable.
        effective_until: Last date the ruleset is applicable. ``None`` when
            the ruleset is still open-ended.
        published_at: Date the data file was published/recorded. Falls back
            to the current date when unknown (backfilled "as of today").
        source: Primary source reference (URL or identifier). ``"unavailable"``
            when no source is recorded.
        source_type: Origin classification of the underlying data.
        source_hash: sha256 hex digest of the underlying data file, used by
            the loaders for fail-hard integrity verification.
        provisional: The sources of the year are not published yet: the
            values are carried over from the year before, pending them.  A
            run that reads a provisional tax or INPS ruleset traverses the
            open engine limitation ``provisional_ruleset``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    version: str
    effective_from: date
    effective_until: date | None = None
    published_at: date
    source: str
    source_type: SourceType
    source_hash: str
    provisional: bool = False

    def __str__(self) -> str:
        """Collapse the identity to a compact ``id@version`` string.

        Returns:
            The ``id@version`` identifier, e.g. ``"tax/2026/industria@2026.1"``.
        """
        return f"{self.id}@{self.version}"
