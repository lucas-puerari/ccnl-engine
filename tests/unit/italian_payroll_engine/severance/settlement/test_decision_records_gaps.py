"""The decisions of a settlement the run cannot complete or does not tax."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import ContributableHours, WeeklyHours
from italian_payroll_engine.severance.settlement.decision.services import (
    _issues,
    _payout_decision,
    _tax_decision,
)
from italian_payroll_engine.severance.settlement.gap.models import (
    _FUND_UNKNOWN,
    _NO_RULES,
)
from italian_payroll_engine.severance.settlement.posting.services import _postings
from italian_payroll_engine.severance.settlement.services import TfrSettlement
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("settlement", "reason"),
    [
        (TfrSettlement(None, _FUND_UNKNOWN), "required_fact_missing"),
        (
            TfrSettlement(
                Decimal(100),
                None,
                revaluation_pending=True,
                inputs={"revaluation": "not_computed"},
            ),
            "revaluation_pending",
        ),
    ],
)
def test_an_incomplete_payout_says_why(settlement: TfrSettlement, reason: str) -> None:
    """The amount is what is known."""
    decision = _payout_decision(settlement_context(), settlement)

    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.INCOMPLETE,
        reason,
        settlement.payout,
    )
    assert decision.inputs == settlement.inputs


@pytest.mark.parametrize(
    "settlement",
    [
        TfrSettlement(Decimal(100), None, tax_gap=_NO_RULES),
        TfrSettlement(None, _NO_RULES),
    ],
    ids=["tax_gap", "payout_gap"],
)
def test_an_incomplete_tax_takes_the_reason_of_the_gap(
    settlement: TfrSettlement,
) -> None:
    """A gap of the payout leaves the tax incomplete too."""
    decision = _tax_decision(settlement_context(), settlement)

    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.INCOMPLETE,
        "rule_not_in_bundle",
        None,
    )


def test_a_household_records_a_nil_tax() -> None:
    """It is not a withholding agent."""
    ctx = settlement_context(
        ccnl_id="lavoro-domestico-convivente",
        level="BS",
        weekly_hours=WeeklyHours(Decimal(54)),
        contributable_hours=ContributableHours(Decimal(234)),
    )
    inputs: dict[str, Decimal | str] = {"fund": Decimal(100)}
    decision = _tax_decision(
        ctx, TfrSettlement(Decimal(100), None, untaxed=True, inputs=inputs)
    )

    assert (decision.reason_code, decision.amount) == (
        "not_withholding_agent",
        Decimal(0),
    )
    assert decision.inputs == inputs


def test_a_revaluation_left_out_is_a_blocking_issue() -> None:
    """The TFR paid lacks it; the tax does not depend on it."""
    (issue,) = _issues(TfrSettlement(Decimal(100), None, revaluation_pending=True))

    assert (issue.code, issue.status, issue.cause, issue.blocks) == (
        "tfr_settlement_revaluation_pending",
        CalculationStatus.INCOMPLETE,
        IssueCause.RULE,
        True,
    )
    assert issue.capability == "termination_tfr"


def test_a_settlement_without_a_payout_posts_nothing() -> None:
    """Neither item nor entry; the context is not read."""
    assert _postings(
        cast("RunContext", None), "event", TfrSettlement(None, _FUND_UNKNOWN)
    ) == ((), ())
