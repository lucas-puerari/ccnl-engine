"""Local Authorities: the pay of the leave not taken and of the ferie.

2022-2024 Art. 28(6), (11) and (18), PDF pp. 39-41; 2019-2021 Art. 74(2)(c),
(4) and (5), p. 95; 2025-2027 Art. 30(1-bis), pp. 39 and 41. The March 2026
Istruttore earns 2,019.63; a day is 2,019.63/26 = 77.678, without the 32.06 of
the compartment allowance.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PayrollRun, PeriodFacts
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    WeeklyHours,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")

_AGREEMENT: dict[str, Any] = {
    "ccnl_id": "funzioni-locali-aran",
    "level_code": "ISTRUTTORI",
}


def _exit(*, eligible: bool = True, **worker: Any) -> list[Decimal]:  # noqa: ANN401
    """Return what a worker of March 2026 alone is paid for the leave left.

    Returns:
        The ferie, then the four days.
    """
    result = commercio_run(
        employment_period=EmploymentPeriod(
            date(2026, 3, 1), date(2026, 3, 31), leave_cashout_eligible=eligible
        ),
        **_AGREEMENT,
        **worker,
    )
    return _settled(result)


def _settled(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == "leave_settlement_item"]


def test_the_day_leaves_the_compartment_allowance_out() -> None:
    """26/12 days of ferie at 77.678 are 168.30; 4/12 of a day, 25.89."""
    assert _exit() == [Decimal("168.30"), Decimal("25.89")]


def test_position_pay_is_in_the_day() -> None:
    """Art. 74(2)(c) names it: 3,019.63/26 x 26/12 = 251.64; x 4/12 = 38.71."""
    held = (IndividualElement("posizione_eq", Decimal(1000)),)
    assert _exit(individual_elements=held) == [Decimal("251.64"), Decimal("38.71")]


def test_a_share_of_the_extended_time_is_out_of_the_day() -> None:
    """The allowance of the nursery staff is not in Art. 74(2)(c)."""
    held = (IndividualElement("tempo_potenziato_ridotto", Decimal("86.08")),)
    assert _exit(individual_elements=held) == [Decimal("168.30"), Decimal("25.89")]


def test_half_time_is_paid_half_a_day() -> None:
    """1,009.82/26 x 26/12 = 84.15; x 4/12 = 12.95."""
    half: dict[str, Any] = {
        "weekly_hours": WeeklyHours(Decimal(18)),
        "full_time_weekly_hours": WeeklyHours(Decimal(36)),
    }
    assert _exit(**half) == [Decimal("84.15"), Decimal("12.95")]


def test_nothing_is_paid_where_the_law_forbids_it() -> None:
    """Art. 28(11), p. 40: paid "nei limiti delle vigenti norme di legge"."""
    assert _exit(eligible=False) == []


@pytest.mark.parametrize(
    ("taken", "paid"), [("0", "310.71"), ("7.2", "233.03")], ids=["four", "three"]
)
def test_the_four_days_of_the_year_are_paid_as_ferie(taken: str, paid: str) -> None:
    """Arts. 28(6) and 74(5): 4 x 77.678 = 310.71 in December, 3 = 233.03."""
    days = LeaveBalance(
        LeaveBucket.EX_FESTIVITA,
        2026,
        accrued_twelfths=Decimal("28.8") * 11,
        taken_twelfths=Decimal(taken) * 12,
    )
    ferie = LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(28 * 11), Decimal(28 * 12))
    result = commercio_run(
        month=12,
        employment_period=EmploymentPeriod(
            date(2020, 1, 1), date(2026, 12, 31), leave_cashout_eligible=True
        ),
        opening=PeriodState(
            accrual=EmploymentAccrualState(leave=LeaveAccount((ferie, days)))
        ),
        **_AGREEMENT,
    )
    assert Decimal(paid) in _settled(result)


def _ferie(total: str | None, days: int, year: int = 2027) -> PeriodResult:
    facts = PeriodFacts(
        prior_year_work_allowances=None if total is None else Decimal(total)
    )
    return commercio_run(
        LeaveTakenEvent(date(year, 3, 1), LeaveBucket.FERIE, Decimal(days)),
        facts=facts,
        run=PayrollRun.regular(year, 3),
        payment_date=date(year, 3, 27),
        **_AGREEMENT,
    )


@pytest.mark.parametrize(
    ("total", "days", "month"),
    [
        ("1200", 10, "2126.38"),
        ("1200", 23, "2176.38"),
        ("936", 10, "2117.92"),
        ("935.99", 10, "2087.92"),
        ("900", 10, "2087.92"),
        ("0", 10, "2087.92"),
    ],
    ids=["ten-days", "a-month", "three-euro", "one-cent-less", "under", "none"],
)
def test_the_ferie_carry_the_allowances_of_the_year_before(
    total: str, days: int, month: str
) -> None:
    """Art. 30(1-bis), p. 39: "diviso per 12 e diviso per 26", from EUR 3 a day.

    The month is 2,055.86 + 32.06 = 2,087.92. 1,200/312 = 3.846: 38.46 for ten
    days, 88.46 for twenty-three. 936/312 is exactly 3 and is paid, 30.00;
    900/312 = 2.88 is not.
    """
    result = _ferie(total, days)
    assert gross_before_public_tfr(result) == Decimal(month)
    assert "prior_year_work_allowances_unknown" not in {n.code for n in result.notices}


def test_the_clause_waits_for_2027_and_asks_for_the_total() -> None:
    """Art. 30(18), p. 41: in force on 1 January 2027; March 2026 pays 2,051.69."""
    before, asked = _ferie("1200", 10, 2026), _ferie(None, 10)
    assert gross_before_public_tfr(before) == Decimal("2051.69")
    assert gross_before_public_tfr(asked) == Decimal("2087.92")
    assert "prior_year_work_allowances_unknown" in {n.code for n in asked.notices}


def test_a_day_of_a_half_timer_is_half_as_long() -> None:
    """The four days of a half-timer are 14.4 hours: one of 3.6 leaves three."""
    result = commercio_run(
        LeaveTakenEvent(date(2026, 3, 2), LeaveBucket.EX_FESTIVITA, Decimal("3.6")),
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        **_AGREEMENT,
    )
    days = result.closing_state.accrual.leave.balance(LeaveBucket.EX_FESTIVITA, 2026)
    assert days.accrued * 12 == Decimal("14.4")
    assert days.accrued * 12 - days.taken == Decimal("3.6") * 3


@pytest.mark.parametrize("total", ["0", "1200"])
def test_the_allowance_of_the_ferie_is_in_no_exit_pay(total: str) -> None:
    """Art. 30(16), p. 41, pays the leave left on Art. 74(2)(c) alone.

    March 2027, one day taken of the 28/12: 4/3 x 2,055.86/26 = 105.43; 4/12
    of a day are 26.36; the thirteenth of the month, 2,055.86 x 31/365 = 174.61.
    """
    result = commercio_run(
        LeaveTakenEvent(date(2027, 3, 1), LeaveBucket.FERIE, Decimal(1)),
        facts=PeriodFacts(prior_year_work_allowances=Decimal(total)),
        run=PayrollRun.regular(2027, 3),
        payment_date=date(2027, 3, 27),
        employment_period=EmploymentPeriod(
            date(2027, 3, 1), date(2027, 3, 31), leave_cashout_eligible=True
        ),
        **_AGREEMENT,
    )
    assert _settled(result) == [Decimal("105.43"), Decimal("26.36")]
    extra = [i.amount for i in result.pay_items if i.kind == "extra_month_earning"]
    assert extra == [Decimal("174.61")]
