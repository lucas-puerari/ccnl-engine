"""Which bank hours a conditional payout reaches (Enti di ricerca art. 49).

Hours banked in a year are rested by March of the next one; those the service
did not let rest are paid.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import LeaveBalance
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.bank.rules import conditional_payout
from italian_payroll_engine.leave.bank.services import bank_payout
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.settlement.models import (
    LeaveSettlement,
    SettlementTerms,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present

_BANK = LeaveBucket.BANCA_ORE
_RULES = present(present(load_ccnl("enti-ricerca-aran").work_rules).leave_rules)
#: Three hours of 2026, in twelfths.
_LEFT = LeaveAccount((LeaveBalance(_BANK, 2026, Decimal(36), Decimal(0)),))


def _payout(
    month: int,
    hours: str | None,
    year: int = 2027,
    account: LeaveAccount = _LEFT,
    part_time_ratio: Decimal | None = None,
) -> LeaveSettlement | None:
    terms = SettlementTerms(
        leave=LeaveTerms(_RULES, "ccnl/x", "1"),
        monthly_pay=Decimal(1700),
        hourly_divisor=Decimal(170),
        part_time_ratio=part_time_ratio,
        competence_period=CompetencePeriod(year=year, month=month),
        payment_date=date(year, month, 27),
        tag="run",
        resolver=load_policy_resolver(),
        context=PolicyContext(year=year, as_of=date(year, month, 1)),
    )
    bank = present(_RULES.banked_overtime)
    return conditional_payout(
        account,
        terms,
        PeriodId(year, month),
        bank,
        None if hours is None else Decimal(hours),
        Decimal(20),
    )


def test_the_hours_of_a_year_are_due_from_march_of_the_next() -> None:
    """In February 2027 the deadline of 2026 has not passed."""
    assert _payout(2, "2") is None

    older = LeaveBalance(_BANK, 2025, Decimal(12), Decimal(0))
    overdue = _payout(2, "1", account=LeaveAccount((older, *_LEFT.balances)))
    assert overdue is not None
    assert [i.amount for i in overdue.items] == [Decimal("20.00")]
    assert overdue.account.balance(_BANK, 2025).residual_twelfths == Decimal(0)
    assert overdue.account.balance(_BANK, 2026) == _LEFT.balances[0]

    found = _payout(3, "2")

    assert found is not None
    assert [i.amount for i in found.items] == [Decimal("40.00")]
    assert found.account.unsettled()[0].residual_twelfths == Decimal(12)


def test_stated_hourly_pay_is_not_scaled_to_full_time() -> None:
    """Two prevented hours at the stated EUR 20/hour pay EUR 40 at half time."""
    found = _payout(3, "2", part_time_ratio=Decimal("0.5"))

    assert found is not None
    assert [i.amount for i in found.items] == [Decimal("40.00")]


def test_fully_used_bank_needs_no_payout_fact() -> None:
    """An expired balance with all three hours taken has nothing to pay."""
    used = LeaveBalance(_BANK, 2026, Decimal(36), Decimal(36))

    assert _payout(3, None, account=LeaveAccount((used,))) is None


def test_no_prevented_hours_pay_nothing() -> None:
    """All could be rested."""
    assert _payout(3, "0") is None


def test_more_hours_than_the_bank_holds_are_refused() -> None:
    """Three hours are eligible; all three may be paid."""
    assert _payout(3, "3") is not None
    with pytest.raises(InvalidInputError, match="exceed the bank hours") as refused:
        _payout(3, "3.01")
    assert refused.value.field == "EmployerProfile.bank_service_lapsed_hours"
    assert refused.value.feature == "leave"


def test_the_payout_of_the_bank_follows_the_condition() -> None:
    """``bank_payout`` asks the facts of the conditional clause."""
    terms = SettlementTerms(
        leave=LeaveTerms(_RULES, "ccnl/x", "1"),
        monthly_pay=Decimal(1700),
        hourly_divisor=Decimal(170),
        part_time_ratio=None,
        competence_period=CompetencePeriod(year=2027, month=3),
        payment_date=date(2027, 3, 27),
        tag="run",
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2027, as_of=date(2027, 3, 1)),
    )

    found = bank_payout(_LEFT, terms, PeriodId(2027, 3), Decimal(2), Decimal(20))

    assert found is not None
    assert [i.amount for i in found.items] == [Decimal("40.00")]
