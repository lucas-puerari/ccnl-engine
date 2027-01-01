"""Notices of a TFR advance beyond the clause: the share and the second advance."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.severance.advance.models import TfrAdvanceRule
from italian_payroll_engine.severance.advance.notice.rules import (
    beyond_clause,
    unchecked,
)
from italian_payroll_engine.severance.settlement.gap.models import (
    _FUND_UNKNOWN,
    _PERIOD_UNKNOWN,
    _Gap,
)

_D = Decimal


def _rule(once_a_year: bool) -> TfrAdvanceRule:
    """Return an advance rule of 70 per cent of the accrued TFR, no clause section.

    Returns:
        The rule, its provenance carrying no location.
    """
    return TfrAdvanceRule(
        max_share=_D("0.70"),
        once_a_year=once_a_year,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )


def test_advance_above_the_share_of_the_accrued_tfr_is_a_notice() -> None:
    """70 per cent of 10,000 of TFR is 7,000: an advance of 7,500 is above it."""
    issues = beyond_clause(_rule(once_a_year=False), _D(7500), _D(10000), _D(0))
    assert [issue.code for issue in issues] == ["tfr_advance_above_share"]
    (issue,) = issues
    assert issue.blocks is False


@pytest.mark.parametrize("amount", [_D(6000), _D(7000)])
def test_advance_within_the_share_and_the_year_is_no_notice(amount: Decimal) -> None:
    """6,000 and exactly 7,000 are within 70% of 10,000, with no prior advance."""
    assert beyond_clause(_rule(once_a_year=True), amount, _D(10000), _D(0)) == ()


def test_second_advance_of_the_year_is_a_notice() -> None:
    """Once a year: an advance of 2,000 after 1,000 already paid is a second one."""
    work = load_ccnl("lavoro-domestico-convivente").work_rules
    assert work is not None
    rule = work.tfr_advance
    assert rule is not None

    issues = beyond_clause(rule, _D(2000), _D(10000), _D(1000))

    assert [issue.code for issue in issues] == ["tfr_advance_second_of_year"]
    (issue,) = issues
    assert (
        "(CCNL Art. 41 c. 2 - Trattamento di fine rapporto (T.F.R.))" in issue.message
    )


def test_no_once_a_year_limit_allows_a_second_advance() -> None:
    """Without the once-a-year limit, advances already paid raise no notice."""
    assert beyond_clause(_rule(once_a_year=False), _D(2000), _D(10000), _D(1000)) == ()


@pytest.mark.parametrize(
    ("gap", "fact", "cause"),
    [
        (_FUND_UNKNOWN, "tfr_fund", IssueCause.FACT),
        (_PERIOD_UNKNOWN, None, IssueCause.CONDITION),
    ],
)
def test_unchecked_advance_reports_the_accrual_gap(
    gap: _Gap, fact: str | None, cause: IssueCause
) -> None:
    """The TFR blocker names a missing accrual fact or retains the gap's cause."""
    issue = unchecked(gap)

    assert issue.code == "tfr_advance_required_fact_missing"
    assert issue.capability == "termination_tfr"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == fact
    assert issue.cause is cause
