"""Guard the sign, factor, deadline and bounds of conditional bank payouts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import LeaveBalance
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.bank.models import OvertimeBank
from italian_payroll_engine.leave.bank.rules import conditional_payout
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.settlement.models import SettlementTerms
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.leave.test_ricerca_bank_text import (
    _bank,
    _cash,
    _run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.period.results import PeriodResult

_BANK = LeaveBucket.BANCA_ORE
_LEFT = LeaveBalance(_BANK, 2026, Decimal(36), Decimal(0))


def test_two_of_three_hours_pay_exactly_twice_the_stated_hourly_amount() -> None:
    """Two of three hours at EUR 17.50 pay EUR 35, leaving one to rest."""
    result = _run(
        2027,
        3,
        balance=_LEFT,
        hours=Decimal(2),
        hourly_amount=Decimal("17.50"),
    )
    assert _cash(result) == [Decimal(35)]
    assert _bank(result).residual == Decimal(1)


def test_deadline_is_not_december_and_facts_are_not_required_before_march() -> None:
    """No premature EUR 35 payout or missing-fact notice in February."""
    result = _run(2027, 2, balance=_LEFT)
    assert _cash(result) == []
    assert "bank_payout_fact_missing" not in {i.code for i in result.issues}


def test_conditional_rule_requires_its_deadline() -> None:
    """A bank without a calendar deadline cannot pay conditional hours."""
    with pytest.raises(ValidationError, match="conditional bank payout"):
        OvertimeBank(bucket=LeaveBucket.ROL, service_conditional_payout=True)


def test_ineligible_hours_and_negative_employer_inputs_are_rejected() -> None:
    """Four hours cannot be paid against three, and negative facts are invalid."""
    with pytest.raises(InvalidInputError, match="exceed the bank hours"):
        _run(2027, 3, balance=_LEFT, hours=Decimal(4), hourly_amount=Decimal(20))
    with pytest.raises(InvalidInputError):
        EmployerProfile(headcount=Headcount(10), bank_service_lapsed_hours=Decimal(-1))
    with pytest.raises(InvalidInputError):
        EmployerProfile(
            headcount=Headcount(10), bank_overtime_hourly_amount=Decimal(-1)
        )


def _rules() -> LeaveRules:
    work = present(load_ccnl("enti-ricerca-aran").work_rules)
    return present(work.leave_rules)


def _notices(result: PeriodResult) -> list[str]:
    return [i.code for i in result.issues if i.code == "bank_payout_fact_missing"]


def test_every_eligible_hour_can_be_paid() -> None:
    """All three hours left at EUR 17.50 pay EUR 52.50."""
    result = _run(
        2027, 3, balance=_LEFT, hours=Decimal(3), hourly_amount=Decimal("17.50")
    )
    assert _cash(result) == [Decimal("52.50")]
    assert _bank(result).residual == 0


def test_no_hours_prevented_asks_for_no_hourly_amount() -> None:
    """Zero hours is an answer: nothing to pay and nothing missing."""
    result = _run(2027, 3, balance=_LEFT, hours=Decimal(0))
    assert _cash(result) == []
    assert _notices(result) == []


def test_a_bank_already_rested_asks_for_no_fact() -> None:
    """Three hours banked and three taken leave nothing to ask about."""
    rested = LeaveBalance(_BANK, 2026, Decimal(36), Decimal(36))
    assert _notices(_run(2027, 3, balance=rested)) == []


def test_hours_past_their_deadline_are_still_due_the_next_february() -> None:
    """The hours of 2025 fell due after March 2026, so also in February 2027."""
    old = LeaveBalance(_BANK, 2025, Decimal(36), Decimal(0))
    result = _run(2027, 2, balance=old, hours=Decimal(1), hourly_amount=Decimal(20))
    assert _cash(result) == [Decimal(20)]


def test_too_many_hours_are_rejected_on_the_employer_fact() -> None:
    """Four hours against three name the input to correct."""
    with pytest.raises(InvalidInputError) as caught:
        _run(2027, 3, balance=_LEFT, hours=Decimal(4), hourly_amount=Decimal(20))
    assert caught.value.field == "EmployerProfile.bank_service_lapsed_hours"
    assert caught.value.feature == "leave"


def test_an_unknown_leave_history_pays_no_bank_hours() -> None:
    """Balances imported without the leave of the previous provider."""
    account = LeaveAccount((_LEFT,), known=False)
    terms = SettlementTerms(
        leave=LeaveTerms(_rules(), "ccnl/x", "1"),
        monthly_pay=Decimal(1700),
        hourly_divisor=Decimal(170),
        part_time_ratio=None,
        competence_period=CompetencePeriod(year=2027, month=3),
        payment_date=date(2027, 3, 27),
        tag="2027-03-regular",
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2027, as_of=date(2027, 3, 1)),
    )
    bank = present(_rules().banked_overtime)
    result = conditional_payout(
        account, terms, PeriodId(2027, 3), bank, Decimal(2), Decimal(20)
    )
    assert result is not None
    assert result.items == ()
    assert [i.code for i in result.issues] == ["leave_history_unknown"]
    assert result.account == account


def _terms() -> SettlementTerms:
    return SettlementTerms(
        leave=LeaveTerms(_rules(), "ccnl/x", "v3"),
        monthly_pay=Decimal(1700),
        hourly_divisor=Decimal(170),
        part_time_ratio=None,
        competence_period=CompetencePeriod(year=2027, month=3),
        payment_date=date(2027, 3, 27),
        tag="2027-03-regular",
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2027, as_of=date(2027, 3, 1)),
    )


@pytest.mark.parametrize(
    ("hours", "fact"),
    [
        (None, "bank_service_lapsed_hours"),
        (Decimal(2), "bank_overtime_hourly_amount"),
    ],
    ids=["hours", "amount"],
)
def test_a_missing_fact_is_asked_and_the_hours_stay(
    hours: Decimal | None, fact: str
) -> None:
    """Without the prevented hours, or their pay, nothing is paid nor blocked."""
    account = LeaveAccount((_LEFT,))
    bank = present(_rules().banked_overtime)
    source = present(bank.year_end).location

    result = conditional_payout(account, _terms(), PeriodId(2027, 3), bank, hours, None)

    assert result is not None
    assert result.account == account
    assert result.items == ()
    assert result.decision == CalculationDecision(
        capability="leave",
        status=CalculationStatus.PROVISIONAL,
        reason_code="bank_payout_fact_missing",
        rule="ccnl/x:work_rules.leave_rules.banked_overtime",
        rule_version="v3",
        source=source,
    )
    (issue,) = result.issues
    assert (issue.code, issue.capability, issue.fact, issue.blocks) == (
        "bank_payout_fact_missing",
        "leave",
        fact,
        False,
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.source == source
    assert f"EmployerProfile.{fact}" in issue.message
