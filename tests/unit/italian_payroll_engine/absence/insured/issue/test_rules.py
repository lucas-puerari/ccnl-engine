"""The two issues every insured absence shares."""

from __future__ import annotations

from italian_payroll_engine.absence.insured.issue.rules import no_quota, not_modelled
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)


def test_an_absence_without_ccnl_treatment_is_provisional() -> None:
    """The run pays the statutory amounts and says so."""
    assert not_modelled("maternity_leave") == CalculationIssue(
        code="insured_absence_ccnl_not_modelled",
        message=(
            "the bundle holds no CCNL treatment of this absence: the run pays "
            "the statutory amounts only, without the CCNL top-up"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability="maternity_leave",
        cause=IssueCause.RULE,
    )


def test_an_absence_without_a_daily_quota_posts_nothing() -> None:
    """The days have no price: the result is incomplete, without an item."""
    effect = no_quota("workplace_injury")
    assert not effect.items
    assert effect.issues == [
        CalculationIssue(
            code="insured_absence_without_daily_quota",
            message=(
                "the CCNL has no daily quota the days of the absence are "
                "deducted with: nothing is posted"
            ),
            status=CalculationStatus.INCOMPLETE,
            capability="workplace_injury",
            cause=IssueCause.RULE,
        )
    ]
