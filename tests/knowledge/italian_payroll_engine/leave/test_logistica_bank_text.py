"""Logistica: the time bank of art. 13, by hand.

Testo unico of 25 September 2025, pp. 38 to 40: the hours past the 165 of the year
go to the bank "ferma restando [...] la sola corresponsione delle maggiorazioni";
those left on 31 December stay four months more and are paid "con le competenze del
mese di maggio, sulla base della retribuzione al 31 dicembre dell'anno di
maturazione" (Banca ore c. 9).

Staff, level 3: June 2026 (1,916.84 + 30.00) / 168 = 11.588333, two hours at 30%
6.95; ten hours of 2025 at (1,878.05 + 30.00) / 168 = 11.357440 are 113.57, and
115.88 at the pay of 2026.  Drivers, level C3: (1,971.61 + 50.00) / 168 = 12.033393,
7.22; (1,931.46 + 50.00) / 168 = 11.794405, 117.94, and 120.33 at the pay of 2026.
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
from italian_payroll_engine.events import LeaveBucket, OvertimeEvent, WorkEvent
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

_HIRED = date(2025, 1, 2)
_STAFF = "logistica-trasporto-confetra"
_DRIVER = "logistica-trasporto-confetra-viaggiante"
_LEFT = LeaveBalance(LeaveBucket.BANCA_ORE, 2025, Decimal(120), Decimal(0))


def _run(
    ccnl_id: str,
    month: int,
    *events: WorkEvent,
    left: LeaveBalance | None = None,
    ended: date | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="3" if ccnl_id == _STAFF else "C3",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, ended),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(
                2026, leave_balances=() if left is None else (left,)
            ),
        )
    )


def _paid(result: PeriodResult) -> Decimal:
    """Return the banked hours a run pays.

    Returns:
        Their amount, zero when it pays none.
    """
    return sum(
        (i.amount for i in result.pay_items if "banca_ore" in i.item_id), Decimal(0)
    )


def _month_of_overtime(ccnl_id: str) -> tuple[str, str]:
    """Bank two hours of overtime on a Wednesday of June 2026.

    Returns:
        The premium paid and the hours in the bank after the run.
    """
    hours = OvertimeEvent(date(2026, 6, 10), Decimal(2), banked=True)
    june = _run(ccnl_id, 6, hours)
    (premium,) = (i for i in june.pay_items if "evt0" in i.item_id)
    (bank,) = (
        b
        for b in june.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.BANCA_ORE
    )
    return str(premium.amount), str(bank.residual)


def _payments(ccnl_id: str) -> list[str]:
    """Run April, May and June 2026 with ten hours of 2025 left.

    Returns:
        What each run pays of them.
    """
    return [str(_paid(_run(ccnl_id, m, left=_LEFT))) for m in (4, 5, 6)]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_bank_of_the_staff() -> None:
    """Level 3."""
    assert _month_of_overtime(_STAFF) == ("6.95", "2")
    assert _payments(_STAFF) == ["0", "113.57", "113.57"]


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_bank_of_the_driver() -> None:
    """Level C3."""
    assert _month_of_overtime(_DRIVER) == ("7.22", "2")
    assert _payments(_DRIVER) == ["0", "117.94", "117.94"]


def test_a_payment_after_may_is_late() -> None:
    """June pays what May left, with a notice; May gives none."""
    codes = [
        "banked_overtime_paid_late" in {i.code for i in run.issues}
        for run in (_run(_STAFF, 5, left=_LEFT), _run(_STAFF, 6, left=_LEFT))
    ]
    assert codes == [False, True]


def test_the_end_of_the_employment_pays_the_bank() -> None:
    """An end on 31 March pays the ten hours at the pay of the end."""
    march = _run(_STAFF, 3, left=_LEFT, ended=date(2026, 3, 31))
    assert _paid(march) == Decimal("115.88")
