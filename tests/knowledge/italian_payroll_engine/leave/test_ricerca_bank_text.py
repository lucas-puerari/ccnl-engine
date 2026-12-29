"""Research bodies, signed 2002 art. 49(1-3), p. 47; 2017 collection p. 34.

Two authorized hours banked in December 2026 are ordinary paid rest. If one
is taken before March 2027, only one is left. If service prevents one hour
from being taken by March, at a caller-stated overtime amount EUR 20/hour,
EUR 20 is due; no divisor or percentage is invented from the clause.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent, OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("enti-ricerca-aran")
_BANK = LeaveBucket.BANCA_ORE
_HIRED = date(2025, 1, 2)


def _run(
    year: int,
    month: int,
    *events: LeaveTakenEvent | OvertimeEvent,
    hours: Decimal | None = None,
    hourly_amount: Decimal | None = None,
    balance: LeaveBalance | None = None,
) -> PeriodResult:
    """Compute one monthly run with explicit bank and employer facts.

    Returns:
        The payroll result for the stated month.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="enti-ricerca-aran",
                level_code="IV",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(10),
                bank_service_lapsed_hours=hours,
                bank_overtime_hourly_amount=hourly_amount,
            ),
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(
                year, leave_balances=() if balance is None else (balance,)
            ),
        )
    )


def _bank(result: PeriodResult) -> LeaveBalance:
    """Return the account for the original bank year.

    Returns:
        The bank balance.
    """
    return next(
        b for b in result.closing_state.accrual.leave.balances if b.bucket is _BANK
    )


def _cash(result: PeriodResult) -> list[Decimal]:
    """Return only payments of the bank.

    Returns:
        Bank settlement amounts.
    """
    return [
        i.amount for i in result.pay_items if i.item_id.startswith("leave_banca_ore")
    ]


def test_two_hours_banked_then_rested_stay_in_ordinary_pay() -> None:
    """Art. 49(1), p. 47: 2 hours banked, 1 rested, 1 remaining; EUR 0 extra."""
    banked = _run(
        2026,
        12,
        OvertimeEvent(
            date(2026, 12, 10),
            Decimal(2),
            banked=True,
            hourly_rate=Decimal(20),
            multiplier=Decimal(1),
        ),
    )
    assert _bank(banked).residual == Decimal(2)
    assert _cash(banked) == []
    assert not [
        i for i in banked.pay_items if i.kind == "overtime_earning" and i.amount
    ]
    rested = _run(
        2027,
        2,
        LeaveTakenEvent(date(2027, 2, 10), _BANK, Decimal(1)),
        balance=LeaveBalance(_BANK, 2026, Decimal(24), Decimal(0)),
    )
    assert _bank(rested).residual == Decimal(1)
    assert _cash(rested) == []


def test_service_prevented_hour_paid_only_after_next_quarter() -> None:
    """Art. 49(2-3), p. 47: 1 hour x EUR 20 = EUR 20, not EUR 40."""
    left = LeaveBalance(_BANK, 2026, Decimal(24), Decimal(12))
    before = _run(2027, 2, hours=Decimal(1), hourly_amount=Decimal(20), balance=left)
    assert _cash(before) == []
    march = _run(2027, 3, hours=Decimal(1), hourly_amount=Decimal(20), balance=left)
    assert _cash(march) == [Decimal(20)]
    assert _bank(march).residual == Decimal(0)


def test_partial_service_prevention_does_not_cash_out_other_hours() -> None:
    """Art. 49(3), p. 47: 1 of 2 hours at EUR 20 = EUR 20; 1 stays."""
    left = LeaveBalance(_BANK, 2026, Decimal(24), Decimal(0))
    partly = _run(2027, 3, balance=left, hours=Decimal(1), hourly_amount=Decimal(20))
    assert _cash(partly) == [Decimal(20)]
    assert _bank(partly).residual == Decimal(1)
    none = _run(2027, 3, balance=left, hours=Decimal(0))
    assert _cash(none) == []
    assert _bank(none).residual == Decimal(2)
    with pytest.raises(InvalidInputError, match="exceed the bank hours"):
        _run(2027, 3, balance=left, hours=Decimal(3), hourly_amount=Decimal(20))


def test_missing_employer_facts_withhold_only_uncertain_amount() -> None:
    """Art. 49(3), p. 47: no service fact, then no amount, EUR 0 bank cash."""
    left = LeaveBalance(_BANK, 2026, Decimal(24), Decimal(0))
    unknown = _run(2027, 3, balance=left)
    assert _cash(unknown) == []
    assert _bank(unknown).residual == Decimal(2)
    assert "bank_service_lapsed_hours" in {i.fact for i in unknown.issues}
    no_rate = _run(2027, 3, balance=left, hours=Decimal(1))
    assert _cash(no_rate) == []
    assert "bank_overtime_hourly_amount" in {i.fact for i in no_rate.issues}
