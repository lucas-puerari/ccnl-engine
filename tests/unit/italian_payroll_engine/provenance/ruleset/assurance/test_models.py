"""Assurance of one ruleset and its readiness."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.provenance.ruleset.assurance.models import RulesetKind
from italian_payroll_engine.provenance.ruleset.models import RulesetReadiness
from tests.unit.italian_payroll_engine.provenance.ruleset.builders import (
    ccnl_ruleset,
    ruleset_identity,
    tax_ruleset,
)

_DRAFT = RulesetReadiness.DRAFT
_AI_VERIFIED = RulesetReadiness.AI_VERIFIED
_HUMAN_VERIFIED = RulesetReadiness.HUMAN_VERIFIED


def test_a_kind_without_tier_reports_no_readiness() -> None:
    """Tax, INPS and surtax rulesets track no tier: none is invented."""
    ruleset = tax_ruleset("tax/2026/industria")

    assert ruleset.kind is RulesetKind.TAX
    assert ruleset.readiness is None
    assert not ruleset.readiness_tracked
    assert not ruleset.is_verified


def test_identity_fields_are_exposed() -> None:
    """Id, hash and the id@version form come from the identity."""
    identity = ruleset_identity("ccnl/x")
    ruleset = ccnl_ruleset(_DRAFT)

    assert ruleset.identity == identity
    assert ruleset.id == "ccnl/x"
    assert ruleset.source_hash == identity.source_hash
    assert str(ruleset) == "ccnl/x@2026.1"
    assert ruleset.readiness_tracked


@pytest.mark.parametrize(
    ("readiness", "verified"),
    [(_DRAFT, False), (_AI_VERIFIED, True), (_HUMAN_VERIFIED, True)],
)
def test_verified_tiers(readiness: RulesetReadiness, verified: bool) -> None:
    """Only AI-checked and person-checked rulesets are verified."""
    assert ccnl_ruleset(readiness).is_verified is verified


@pytest.mark.parametrize(
    ("on", "overdue"),
    [(date(2027, 1, 30), False), (date(2027, 1, 31), False), (date(2027, 2, 1), True)],
)
def test_a_review_is_overdue_only_after_its_due_day(on: date, overdue: bool) -> None:
    """The due day is still in time; the day after is not."""
    ruleset = ccnl_ruleset(_AI_VERIFIED, review_due=date(2027, 1, 31))

    assert ruleset.review_overdue(on) is overdue


def test_a_ruleset_without_review_date_is_never_overdue() -> None:
    """Tax rulesets record no review date: nothing can fall due."""
    assert tax_ruleset("tax/2026/industria").review_due is None
    assert not tax_ruleset("tax/2026/industria").review_overdue(date(2099, 1, 1))
