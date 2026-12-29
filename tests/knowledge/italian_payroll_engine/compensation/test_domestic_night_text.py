"""Night care, relief carers, transfers and hourly holidays of domestic work.

CCNL lavoro domestico of 28 October 2025, arts. 10, 11, 14, 16 and 32, with
the table in force from 1 January 2026 (Tabelle C, D, E, F and G).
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import NightShiftEvent, TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"
_FULL = {_LIVE_IN: 54, _REDUCED: 30, _HOURLY: 40}
_DAY = date(2026, 3, 10)


def _month(
    ccnl_id: str,
    level: str,
    *events: WorkEvent,
    month: int = 3,
    hours: int | None = None,
    full: int | None = None,
    seniority: int = 0,
    pattern: WorkPattern | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    """Return a run of 2026 of a worker hired on 1 January 2025.

    Returns:
        The result of ``run``, by default the regular one of ``month``.
    """
    week = Decimal(_FULL[ccnl_id] if hours is None else hours)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                weekly_hours=WeeklyHours(week),
                full_time_weekly_hours=(
                    None if full is None else WeeklyHours(Decimal(full))
                ),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                roles=frozenset(),
                seniority=SeniorityFact(
                    seniority, date(2026, 1, 1), SenioritySource.PAYSLIP
                ),
                work_pattern=pattern,
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(
                contributable_hours=ContributableHours(week * 52 / 12), events=events
            ),
        )
    )


def _paid(result: PeriodResult, kind: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


_NIGHT = [
    ("BS_NOTTE", 48, "1211.38", "48.46", "1411.18", "104.53"),
    ("CS_NOTTE", 48, "1372.91", "54.92", "1572.71", "116.50"),
    ("DS_NOTTE", 48, "1695.99", "67.84", "1895.79", "140.43"),
]


@pytest.mark.parametrize(
    ("ccnl_id", "level", "hours", "minimum", "step", "global_pay", "tfr"),
    [
        *((_LIVE_IN, *row) for row in _NIGHT),
        *((_HOURLY, *row) for row in _NIGHT),
        (_LIVE_IN, "PRESENZA_NOTTE", 30, "811.09", "32.44", "1010.89", "74.88"),
        (_HOURLY, "PRESENZA_NOTTE", 30, "811.09", "32.44", "811.09", "60.08"),
    ],
)
@pytest.mark.census("lavoro-domestico-convivente")
@pytest.mark.census("lavoro-domestico-non-convivente")
def test_the_night_care_is_paid_by_the_month(
    ccnl_id: str,
    level: str,
    hours: int,
    minimum: str,
    step: str,
    global_pay: str,
    tfr: str,
) -> None:
    """Arts. 10 and 11, Tabelle D and E: the whole value for the month.

    The conventional hours are eight a day of assistance and five of presence,
    48 and 30 a week.  An increment is 4% of the minimum (art. 37): 1211.38 x
    4% = 48.46.  The tredicesima and the TFR base count the board and lodging,
    1211.38 + 199.80 = 1411.18, / 13.5 = 104.53; of a worker who does not live
    in, those art. 10 c. 1 owes on the nights of assistance, none for the
    presence.
    """
    month = _month(ccnl_id, level, hours=hours, seniority=24)
    first = _month(ccnl_id, level, hours=hours)
    extra = _month(
        ccnl_id, level, hours=hours, month=12, run=PayrollRun.thirteenth(2026, 12)
    )

    assert _paid(month, "base_salary_earning") == Decimal(minimum)
    assert _paid(month, "seniority_earning") == Decimal(step)
    assert first.period_gross == Decimal(minimum)
    assert _paid(first, "tfr_accrual_item") == Decimal(tfr)
    assert extra.period_gross == Decimal(global_pay)
    assert "full_time_hours_unknown" not in _codes(first)


@pytest.mark.parametrize("ccnl_id", [_LIVE_IN, _HOURLY])
@pytest.mark.census("lavoro-domestico-convivente")
@pytest.mark.census("lavoro-domestico-non-convivente")
def test_the_night_care_has_no_night_supplement(ccnl_id: str) -> None:
    """Art. 14 c. 6: "Salvo quanto previsto per i rapporti di cui agli artt. 10 e 11".

    Two hours at night of level C super add 20%, those of the night care none.
    """
    night = NightShiftEvent(event_date=_DAY, hours=Decimal(2))

    assert _paid(_month(ccnl_id, "CS", night), "night_holiday_shift_earning") > 0
    for level, hours in (("CS_NOTTE", 48), ("PRESENZA_NOTTE", 30)):
        with pytest.raises(MissingRuleError, match="no night supplement band"):
            _month(ccnl_id, level, night, hours=hours)


@pytest.mark.parametrize("ccnl_id", [_LIVE_IN, _HOURLY])
def test_more_than_the_conventional_hours_are_refused(ccnl_id: str) -> None:
    """Art. 11 c. 3: the presence is of five hours a day, 30 a week."""
    with pytest.raises(InvalidInputError, match="up to 30 weekly hours"):
        _month(ccnl_id, "PRESENZA_NOTTE", hours=31)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "hours", "pay"),
    [
        (_LIVE_IN, "CS_RIPOSI", 16, "617.76"),
        (_LIVE_IN, "DS_RIPOSI", 16, "745.33"),
        (_HOURLY, "CS_RIPOSI", 16, "617.76"),
        (_HOURLY, "DS_RIPOSI", 16, "745.33"),
        (_HOURLY, "CS_RIPOSI", 40, "1544.40"),
        (_HOURLY, "DS_RIPOSI", 40, "1863.33"),
    ],
)
@pytest.mark.census("lavoro-domestico-convivente")
@pytest.mark.census("lavoro-domestico-non-convivente")
def test_the_relief_carer_is_paid_by_the_hour(
    ccnl_id: str, level: str, hours: int, pay: str
) -> None:
    """Art. 14 c. 9, Tabella G: 8.91 and 10.75 an hour.

    Sixteen hours a week on the rest days of the carer: 8.91 x 16 x 52 / 12 =
    617.76; 10.75 x 16 x 52 / 12 = 745.33.
    """
    result = _month(ccnl_id, level, hours=hours, full=_FULL[ccnl_id])

    assert _paid(result, "base_salary_earning") == Decimal(pay)


@pytest.mark.parametrize(
    ("ccnl_id", "days", "diaria"),
    [
        (_LIVE_IN, 15, "125.32"),
        (_REDUCED, 15, "93.72"),
        (_HOURLY, 15, "129.13"),
        (_LIVE_IN, 16, "125.32"),
        (_REDUCED, 7, "43.74"),
        (_HOURLY, 7, "60.26"),
    ],
)
@pytest.mark.census("lavoro-domestico-convivente")
@pytest.mark.census("lavoro-domestico-non-convivente")
@pytest.mark.census("lavoro-domestico-convivente-orario-ridotto")
def test_a_transfer_pays_a_fifth_of_its_first_fifteen_days(
    ccnl_id: str, days: int, diaria: str
) -> None:
    """Art. 32 c. 2: 20% of the "retribuzione globale di fatto" of the period.

    Level BS live-in: (1053.39 + 199.80) x 20% x 15 / 30 = 125.32, no more
    past the 15th day; the days are thirtieths (chiarimento 2).
    """
    move = TravelAllowanceEvent(
        event_date=_DAY,
        days=days,
        outside_municipality=True,
        meals_lodging="none",
        relocation=True,
    )
    result = _month(ccnl_id, "BS", move)

    assert _paid(result, "travel_allowance_item") == Decimal(diaria)


@pytest.mark.parametrize("ccnl_id", [_REDUCED, _HOURLY])
def test_a_trasferta_needs_its_amount_outside_tabella_a(ccnl_id: str) -> None:
    """Art. 33 c. 2 pays the trasferta of Tabella A; other trips state one."""
    trip = TravelAllowanceEvent(
        event_date=_DAY, days=1, outside_municipality=True, meals_lodging="none"
    )
    with pytest.raises(MissingRuleError, match="diaria of transfers alone"):
        _month(ccnl_id, "BS", trip)

    stated = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        daily_amount=Decimal(20),
    )
    assert _paid(_month(ccnl_id, "BS", stated), "travel_allowance_item") == Decimal(20)


@pytest.mark.parametrize("ccnl_id", [_LIVE_IN, _HOURLY])
@pytest.mark.parametrize(
    "level",
    ["BS_NOTTE", "CS_NOTTE", "DS_NOTTE", "PRESENZA_NOTTE", "CS_RIPOSI", "DS_RIPOSI"],
)
def test_the_night_levels_have_the_notice_of_the_others(
    ccnl_id: str, level: str
) -> None:
    """Art. 40 cc. 1 and 3 name no level: every band holds those of the night.

    A worker housed apart has 30 days, or 60 past a year of service.
    """
    rules = present(present(load_ccnl(ccnl_id).work_rules).notice)

    assert all(level in band.levels for band in (*rules.bands, *rules.housed_bands))
    housed = {band.days for band in rules.housed_bands if level in band.levels}
    assert housed == {30, 60}


def _week(*hours: int) -> WorkPattern:
    return WorkPattern(tuple(Decimal(h) for h in hours))


@pytest.mark.parametrize(
    ("ccnl_id", "level", "month", "days", "pay"),
    [
        (_HOURLY, "BS", 4, (8, 8, 8, 8, 8, 0, 0), "49.67"),
        (_HOURLY, "BS", 6, (8, 8, 8, 8, 8, 0, 0), "0"),
        (_HOURLY, "BS", 3, (8, 8, 8, 8, 8, 0, 0), "0"),
        (_HOURLY, "BS", 4, (0, 4, 0, 4, 4, 0, 0), "29.80"),
        (_LIVE_IN, "CS_RIPOSI", 4, (0, 0, 0, 0, 0, 8, 0), "19.56"),
    ],
)
@pytest.mark.census("lavoro-domestico-non-convivente")
def test_the_hourly_worker_is_paid_the_holidays_without_hours(
    ccnl_id: str, level: str, month: int, days: tuple[int, ...], pay: str
) -> None:
    """Art. 16 c. 2: a sixth of the weekly hours, "indipendentemente" of the day.

    April 2026: 25 April is a Saturday, 40 / 6 x 7.45 = 49.67 for a week from
    Monday to Friday, whose Easter Monday is in the pay of the month.  A
    worker of 12 hours on Tuesday, Thursday and Friday is owed both, 2 x 12 /
    6 x 7.45 = 29.80.  2 June is a Tuesday.  The live-in relief carer of a
    Saturday of 8 hours is owed Easter Monday alone, (8.91 x 8 x 52 / 12 +
    199.80) / 26 = 19.56, board and lodging included.
    """
    result = _month(
        ccnl_id,
        level,
        month=month,
        hours=sum(days),
        full=_FULL[ccnl_id],
        pattern=_week(*days),
    )

    assert _paid(result, "fixed_allowance_earning") == Decimal(pay)
    assert "holiday_weekdays_unknown" not in _codes(result)


def test_a_missing_week_is_a_notice() -> None:
    """Without the hours of each day the holidays count as worked."""
    april = _month(_HOURLY, "BS", month=4)
    (issue,) = (i for i in april.issues if i.code == "holiday_weekdays_unknown")

    assert issue.fact == "work_pattern"
    assert issue.blocks is False
    assert "2026-04-06, 2026-04-25" in issue.message
    assert _paid(april, "fixed_allowance_earning") == Decimal(0)
    assert "holiday_weekdays_unknown" not in _codes(_month(_HOURLY, "BS"))
    assert "holiday_weekdays_unknown" not in _codes(_month(_LIVE_IN, "BS", month=4))
