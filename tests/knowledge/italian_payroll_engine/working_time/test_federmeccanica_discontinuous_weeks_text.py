"""Federmeccanica 22 November 2025, Tit. II art. 6 (PDF p. 75), discontinui.

The discontinuous workers are hired for a normal week of 40, 44 or 48 hours;
"le ore prestate oltre la quarantesima ora e fino al normale orario individuale
saranno retribuite senza le maggiorazioni [...] ai fini di tutti gli istituti
contrattuali si applica il principio della proporzionalità diretta".

C3 with one scatto, from June 2026: minimo 2,211.43 and scatto 29.64, 2,241.07.
At 44 hours, times 1.1: 2,432.57 and 32.60, 2,465.17; at 48, times 1.2:
2,653.72 and 35.57, 2,689.29.  The hour is the same: 2,689.29 / 207.6 =
2,241.07 / 173 = 12.954, with 25% 16.19.

The 485 of June (Tit. IV art. 13, p. 138): x 1.1 = 533.50, x 1.2 = 582.00.  A
part time is not cut: the clause cuts it by the months of service only.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    LeaveBucket,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
    SicknessEpisode,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_40, _44, _48 = (40, 40), (44, 44), (48, 48)
_PAY = ("base_salary", "seniority")


def _sum(result: PeriodResult, *parts: str) -> Decimal:
    return sum(
        (
            i.amount
            for i in result.pay_items
            if any(part in i.item_id for part in parts)
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("week", "minimo", "scatto"),
    [
        pytest.param(_40, "2211.43", "29.64", id="40"),
        pytest.param(_44, "2432.57", "32.60", id="44"),
        pytest.param(_48, "2653.72", "35.57", id="48"),
        pytest.param((24, 48), "1326.86", "17.79", id="half-of-48"),
        pytest.param((20, 40), "1105.72", "14.82", id="half-of-40"),
    ],
)
def test_the_month_follows_the_week(
    week: tuple[int, int], minimo: str, scatto: str
) -> None:
    """Minimo and scatto times 44/40 and 48/40; a part time takes its share."""
    result = run(10, week=week)

    assert _sum(result, "base_salary") == Decimal(minimo)
    assert _sum(result, "seniority") == Decimal(scatto)


@pytest.mark.parametrize(
    "week",
    [
        pytest.param(_40, id="40"),
        pytest.param(_44, id="44"),
        pytest.param(_48, id="48"),
    ],
)
def test_the_overtime_hour_is_the_same(week: tuple[int, int]) -> None:
    """An hour past the normal week, 12.954 x 1.25 = 16.19 at every week."""
    hour = OvertimeEvent(date(2026, 10, 6), Decimal(1), kind=OvertimeKind.WEEKDAY)

    assert _sum(run(10, hour, week=week), "_evt0") == Decimal("16.19")


@pytest.mark.parametrize(
    ("week", "hours"),
    [
        pytest.param(_40, "104", id="40"),
        pytest.param(_44, "114.4", id="44"),
        pytest.param(_48, "124.8", id="48"),
        pytest.param((24, 48), "62.4", id="half-of-48"),
    ],
)
def test_the_permits_follow_the_week(week: tuple[int, int], hours: str) -> None:
    """The 104 hours of 40 are 114.4 of 44 and 124.8 of 48; the ferie 20 days."""
    balances = run(10, week=week).closing_state.accrual.leave.balances
    accrued = {b.bucket: b.accrued_twelfths for b in balances}

    assert accrued == {LeaveBucket.FERIE: Decimal(20), LeaveBucket.ROL: Decimal(hours)}


def test_the_thirteenth_follows_the_week() -> None:
    """A whole year at 48 hours: 2,689.29."""
    result = run(12, week=_48, thirteenth=True)

    assert _sum(result, *_PAY) == Decimal("2689.29")


@pytest.mark.parametrize(
    ("week", "amount"),
    [
        pytest.param(_40, "485.00", id="40"),
        pytest.param(_44, "533.50", id="44"),
        pytest.param(_48, "582.00", id="48"),
        pytest.param((24, 48), "582.00", id="half-of-48"),
        pytest.param((20, 40), "485.00", id="20-of-40"),
        pytest.param((24, 40), "485.00", id="24-of-40"),
    ],
)
def test_the_equalising_element_follows_the_week(
    week: tuple[int, int], amount: str
) -> None:
    """The yearly 485 of a firm without company bargaining, paid in June."""
    result = run(6, week=week, company_premium=False)
    without = run(6, week=week, company_premium=True)

    assert result.period_gross - without.period_gross == Decimal(amount)


def test_a_holiday_on_sunday_follows_the_week() -> None:
    """1 and 4 November 2026: twice 2,689.29 / 26 = 206.87."""
    assert _sum(run(11, week=_48), "sunday_holiday") == Decimal("206.87")


def test_the_sickness_follows_the_week() -> None:
    """An impiegato sick from Monday to Friday: 2,689.29 / 26 x 5 = 517.17."""
    ill = SicknessEpisode("e", date(2026, 9, 7), date(2026, 9, 11), hospital_stays=())
    result = run(9, ill, category=IMPIEGATO, probation_until=date(2024, 3, 1), week=_48)

    assert _sum(result, "_abs") == Decimal("517.17")
    assert _sum(result, "_intg", "_crnz") == Decimal("517.17")


def test_the_end_follows_the_week() -> None:
    """Dismissed on 31 October 2026, less than five years of service.

    Notice 1.5 x 2,689.29 x 13 / 12 = 4,370.10; 13th 10/12 = 2,241.08 in its
    two parts, 2,211.43 + 29.64 = 2,241.07; ferie of the month 20 / 12 days x
    2,689.29 / 21.625 = 207.27; permits 124.8 / 12 = 10.4 hours x 12.954 =
    134.72.
    """
    day = date(2026, 10, 31)
    result = run(10, NoticeIndemnityEvent(day), ended=day, week=_48)

    assert _sum(result, "_evt0") == Decimal("4370.10")
    assert _sum(result, "extra_month_thirteenth") == Decimal("2241.07")
    assert _sum(result, "leave_ferie") == Decimal("207.27")
    assert _sum(result, "leave_rol") == Decimal("134.72")
