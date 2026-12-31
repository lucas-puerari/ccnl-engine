"""AFAM leave, salaries and accessory pay from the signed contract pages.

AFAM 2005 Art. 9, p. 8 and 2010 Art. 6, p. 5: on five days,
26 ferie days for a new hire and 28 after three years, including
technical-administrative staff; on six days, 30 and 32. Four additional
rest days are separate. A month of more than 15 days accrues a twelfth.
2019-2021 Arts. 162-164, pp. 192-194: models are Assistenti;
lab technicians and accompanists are Funzionari, with ordinary pay.
2025-2027 Table D2 pp. 29-30: Assistenti 0-2 EUR 20,382.19,
Funzionari 0-2 EUR 23,515.01 from 2026. Table D6 p. 31:
Assistenti EUR 126.98 before the 2027 increase.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, LeaveBalance, WeeklyHours
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("afam-aran")


def _run(
    *events: LeaveTakenEvent,
    level_code: str = "ASSISTENTE",
    employment_period: EmploymentPeriod | None = None,
    roles: frozenset[str] = frozenset(),
    full_time_week_days: int | None = None,
    weekly_hours: WeeklyHours | None = None,
    full_time_weekly_hours: WeeklyHours | None = None,
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="afam-aran",
        level_code=level_code,
        employment_period=employment_period or EmploymentPeriod(date(2026, 1, 1)),
        roles=roles,
        full_time_week_days=full_time_week_days,
        weekly_hours=weekly_hours,
        full_time_weekly_hours=full_time_weekly_hours,
    )


def _accrued(result: PeriodResult, bucket: LeaveBucket) -> Decimal:
    return next(b.accrued for b in result.leave_balances if b.bucket == bucket)


@pytest.mark.parametrize(
    ("role", "level", "annual"),
    [
        ("modello_vivente", "ASSISTENTE", "26"),
        ("tecnico_laboratorio", "FUNZIONARIO", "26"),
        ("accompagnatore", "FUNZIONARIO", "26"),
        ("docente", "DOCENTE_PRIMA_FASCIA", "26"),
    ],
)
def test_five_day_leave_for_every_afam_profile(
    role: str, level: str, annual: str
) -> None:
    """The 2010 replacement removes the 2005 technical/admin exception."""
    result = _run(
        level_code=level,
        roles=frozenset({role}),
        full_time_week_days=5,
    )
    assert _accrued(result, LeaveBucket.FERIE) == Decimal(annual) / 12
    assert _accrued(result, LeaveBucket.GIORNATE_PERMESSO) == Decimal(4) / 12


@pytest.mark.parametrize(
    ("started", "week", "days"),
    [
        (date(2026, 1, 1), 6, 30),
        (date(2022, 1, 1), 6, 32),
        (date(2022, 1, 1), 5, 28),
        (date(2026, 1, 1), 5, 26),
    ],
)
def test_seniority_and_workweek_set_five_or_six_day_leave(
    started: date, week: int, days: int
) -> None:
    """Art. 9 cc. 2-5, p. 8: 30/32 on six, 26/28 on five."""
    result = _run(
        employment_period=EmploymentPeriod(started),
        full_time_week_days=week,
    )
    assert _accrued(result, LeaveBucket.FERIE) == Decimal(days) / 12


def test_fifteen_days_do_not_accrue_but_sixteen_do() -> None:
    """Art. 9 c. 6, p. 8: a month fraction greater than 15 earns 26/12 days."""
    short = _run(
        employment_period=EmploymentPeriod(date(2026, 3, 17)), full_time_week_days=5
    )
    long = _run(
        employment_period=EmploymentPeriod(date(2026, 3, 16)), full_time_week_days=5
    )
    assert _accrued(short, LeaveBucket.FERIE) == 0
    assert _accrued(long, LeaveBucket.FERIE) == Decimal(26) / 12


def test_taken_ferie_and_separate_rest_keep_normal_monthly_pay() -> None:
    """Art. 9 cc. 1, 6, p. 8: four rest days are not ferie or pay deductions."""
    ordinary = _run(full_time_week_days=5)
    taken = _run(
        LeaveTakenEvent(date(2026, 3, 5), LeaveBucket.FERIE, Decimal(1)),
        LeaveTakenEvent(date(2026, 3, 6), LeaveBucket.GIORNATE_PERMESSO, Decimal(1)),
        full_time_week_days=5,
    )
    assert taken.pay_items == ordinary.pay_items
    assert _accrued(taken, LeaveBucket.GIORNATE_PERMESSO) == Decimal(4) / 12


@pytest.mark.parametrize(
    ("role", "level", "expected"),
    [
        ("modello_vivente", "ASSISTENTE", "1698.52"),
        ("tecnico_laboratorio", "FUNZIONARIO", "1959.58"),
        ("accompagnatore", "FUNZIONARIO", "1959.58"),
    ],
)
def test_afam_specialists_receive_the_corresponding_technical_salary(
    role: str, level: str, expected: str
) -> None:
    """Arts. 162-164, pp. 192-194: 2026 D2 annual pay divided by twelve."""
    result = _run(roles=frozenset({role}), level_code=level)
    assert amounts(result, "base_salary") == [Decimal(expected)]


def test_progression_keeps_unused_paid_leave() -> None:
    """January 2024 Art. 160(2), p. 193: eight prior days less one leaves seven."""
    previous = LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(8 * 12), Decimal(0))
    result = commercio_run(
        LeaveTakenEvent(date(2026, 3, 5), LeaveBucket.FERIE, Decimal(1)),
        ccnl_id="afam-aran",
        level_code="FUNZIONARIO",
        full_time_week_days=5,
        opening=fresh_tax_year(2026, leave_balances=(previous,)),
    )
    (retained,) = (
        balance
        for balance in result.leave_balances
        if balance.bucket == LeaveBucket.FERIE and balance.year == 2025
    )
    assert retained.residual == Decimal(7)
    assert result.unpaid_absence_deduction == 0


def test_assistant_cia_and_half_time_pay() -> None:
    """Art. 173 c. 1(c), p. 202: CIA 126.98 and 2026 D2 20,382.19/12.

    At half of 36 weekly hours the base is EUR 849.26 and CIA EUR 63.49.
    """
    full = _run(roles=frozenset({"modello_vivente"}))
    half = _run(
        roles=frozenset({"modello_vivente"}),
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert amounts(full, "base_salary") == [Decimal("1698.52")]
    assert amounts(half, "base_salary") == [Decimal("849.26")]
    assert amounts(full, "allowance_CIA") == [Decimal("126.98")]
    assert amounts(half, "allowance_CIA") == [Decimal("63.49")]
