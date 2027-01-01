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

if TYPE_CHECKING:
    from italian_payroll_engine.leave.models import LeaveRules

_BANK = LeaveBucket.BANCA_ORE
_LEFT = LeaveBalance(_BANK, 2026, Decimal(36), Decimal(0))


def test_conditional_rule_requires_its_deadline() -> None:
    """A bank without a calendar deadline cannot pay conditional hours."""
    with pytest.raises(ValidationError, match="conditional bank payout"):
        OvertimeBank(bucket=LeaveBucket.ROL, service_conditional_payout=True)


def test_negative_employer_inputs_are_rejected() -> None:
    """Negative bank facts of the employer are invalid."""
    with pytest.raises(InvalidInputError):
        EmployerProfile(headcount=Headcount(10), bank_service_lapsed_hours=Decimal(-1))
    with pytest.raises(InvalidInputError):
        EmployerProfile(
            headcount=Headcount(10), bank_overtime_hourly_amount=Decimal(-1)
        )


def _rules() -> LeaveRules:
    work = present(load_ccnl("enti-ricerca-aran").work_rules)
    return present(work.leave_rules)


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
