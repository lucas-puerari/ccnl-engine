"""Hand oracle: the premiums of the Vigilanza ASSIV servizi fiduciari, level D.

Sezione Servizi Fiduciari of the CCNL 2013-2015 (ANIVP copy, PDF p. 107),
art. 11: weekday overtime 25% up to the 48th weekly hour and 30% after,
Sunday or holiday work 40% by day and 50% at night.  The agreement of 16
February 2024 (PDF p. 3) replaces the Sunday rows: 25/30% from 1 January
2024, 20/25% from 1 July 2024, 15/20% from 1 January 2025.

March 2026, level D: 1262.86 (from 1 December 2025) over 173 (art. 10) =
7.29977 an hour.  8 h x 15% = 8.76; 8 h x 20% = 11.68; 8 h x 40% = 23.36;
8 h x 50% = 29.20.  Overtime of 2 h after 47 worked hours: one hour at 25%
and one at 30%, multiplier 1 + (0.25 + 0.30) / 2 = 1.275, 2 x 7.29977 x
1.275 = 18.61.

Ognissanti 2026 falls on a Sunday, the rest day (art. 18): November 2026,
level D 1281.43 (from 1 April 2026); 1281.43 / 26 = 49.29 on a six-day week
or when the week is not stated, 1281.43 / 22 = 58.25 on a five-day week
(art. 10).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.coverage.basis.models import CapabilityBasisKind
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("vigilanza-privata-assiv-sf")


_SLUG = "vigilanza-privata-assiv-sf"
_HOURS = Decimal(8)


def _run(
    month: int, events: tuple[object, ...] = (), days: int | None = None
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id=_SLUG,
            level_code="D",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=events,  # type: ignore[arg-type]
            full_time_week_days=days,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.parametrize(
    ("event", "band", "amount"),
    [
        (
            HolidayWorkEvent(
                date(2026, 3, 15), hours=_HOURS, kind=HolidayWorkKind.SUNDAY
            ),
            "SF_DOMENICALE_DIURNO",
            "8.76",
        ),
        (
            HolidayWorkEvent(
                date(2026, 3, 22), hours=_HOURS, kind=HolidayWorkKind.NIGHT_SUNDAY
            ),
            "SF_DOMENICALE_NOTTURNO",
            "11.68",
        ),
        (
            HolidayWorkEvent(date(2026, 3, 19), hours=_HOURS),
            "SF_FESTIVO_DIURNO",
            "23.36",
        ),
        (
            HolidayWorkEvent(
                date(2026, 3, 19), hours=_HOURS, kind=HolidayWorkKind.NIGHT_HOLIDAY
            ),
            "SF_FESTIVO_NOTTURNO",
            "29.20",
        ),
    ],
)
def test_the_sunday_and_holiday_premiums(
    event: HolidayWorkEvent, band: str, amount: str
) -> None:
    """The band of each work on the 1262.86 / 173 hour."""
    (decision,) = (
        d
        for d in _run(3, (event,)).decisions
        if d.capability == "holiday_work" and d.reason_code == "ccnl_supplement_applied"
    )

    assert (decision.inputs["band_code"], decision.amount) == (band, Decimal(amount))
    assert decision.inputs["hourly_base_monthly"] == Decimal("1262.86")


def test_the_overtime_beyond_the_48th_hour() -> None:
    """One hour at 25% and one at 30%: 2 x 7.29977 x 1.275."""
    event = OvertimeEvent(
        date(2026, 3, 12),
        hours=Decimal(2),
        kind=OvertimeKind.WEEKDAY,
        weekly_hours_before=Decimal(47),
    )
    (decision,) = (
        d
        for d in _run(3, (event,)).decisions
        if d.reason_code == "ccnl_overtime_band_applied"
    )

    assert decision.inputs["multiplier"] == Decimal("1.275")
    assert decision.amount == Decimal("18.61")


@pytest.mark.parametrize(
    ("days", "amount", "divisor"),
    [(None, "49.29", "26"), (5, "58.25", "22"), (6, "49.29", "26")],
)
def test_ognissanti_on_the_sunday_rest(
    days: int | None, amount: str, divisor: str
) -> None:
    """Art. 18: a daily quota of 1281.43 over 22 or 26 (art. 10)."""
    (decision,) = (
        d
        for d in _run(11, days=days).decisions
        if d.capability == "sunday_holiday" and d.amount
    )

    assert (decision.amount, decision.inputs["divisor"]) == (
        Decimal(amount),
        Decimal(divisor),
    )


@pytest.mark.parametrize(
    ("code", "day", "rate"),
    [
        ("SF_DOMENICALE_DIURNO", date(2023, 12, 31), "0.40"),
        ("SF_DOMENICALE_DIURNO", date(2024, 1, 1), "0.25"),
        ("SF_DOMENICALE_DIURNO", date(2024, 7, 1), "0.20"),
        ("SF_DOMENICALE_DIURNO", date(2025, 1, 1), "0.15"),
        ("SF_DOMENICALE_NOTTURNO", date(2023, 12, 31), "0.50"),
        ("SF_DOMENICALE_NOTTURNO", date(2024, 1, 1), "0.30"),
        ("SF_DOMENICALE_NOTTURNO", date(2024, 7, 1), "0.25"),
        ("SF_DOMENICALE_NOTTURNO", date(2025, 1, 1), "0.20"),
    ],
)
def test_the_sunday_rates_of_the_2024_agreement(
    code: str, day: date, rate: str
) -> None:
    """The 2013 rates until 2023, then the three steps of 16 February 2024."""
    rules = load_ccnl(_SLUG).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    (band,) = (b for b in rules.time_supplements.supplement_bands if b.code == code)

    assert band.rate.value_at(day) == Decimal(rate)


def test_no_premium_for_ordinary_night_and_shift_hours() -> None:
    """Art. 11 pays night hours only as overtime or on Sundays and holidays."""
    rules = load_ccnl(_SLUG).work_rules
    assert rules is not None

    assert {
        feature: rules.capability_basis[feature].kind
        for feature in ("night_work", "shift_work")
    } == dict.fromkeys(("night_work", "shift_work"), CapabilityBasisKind.NONE_IN_CCNL)
