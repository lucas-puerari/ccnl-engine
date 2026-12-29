"""Federmeccanica 22 November 2025: the extra ferie become permits in 2027.

Tit. III art. 10 (PDF p. 124): "fino al 31 dicembre 2026" 21 days of ferie
past 10 years of service and 25 past 18; "le ferie aggiuntive [...] che
maturerebbero a partire dal 1° gennaio 2027 confluiscono nell'istituto dei
Par".  Art. 5 (p. 114): from then "in ragione di anno di servizio o frazione
di esso" 8 hours a year past 10 years and "40 ore complessive" past 18, on top
of the 104 hours, 124 in the steel sector.  A run accrues a twelfth.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_FERIE, _PAR = LeaveBucket.FERIE, LeaveBucket.ROL


def _run(
    year: int,
    month: int,
    hired: date,
    *events: LeaveTakenEvent,
    subsector: str = "general",
    week: tuple[int, int] | None = None,
    opening: PeriodState | None = None,
    ended: date | None = None,
) -> PeriodResult:
    """Calculate a regular run of a C3 operaio, dismissed on ``ended``, if any.

    Returns:
        The payroll result.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-federmeccanica",
                level_code="C3",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO,
                employment_period=EmploymentPeriod(
                    hired,
                    ended,
                    TerminationCause.DISMISSAL if ended else None,
                    just_cause=False if ended else None,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(week[0])) if week else None,
                full_time_weekly_hours=WeeklyHours(Decimal(week[1])) if week else None,
            ),
            employer=EmployerProfile(headcount=Headcount(60), subsector=subsector),
            facts=PeriodFacts(events=events),
            opening_state=opening or PeriodState.zero(),
        )
    )


def _yearly(result: PeriodResult, bucket: LeaveBucket) -> Decimal:
    """Return the yearly amount of the twelfth the run accrued.

    Returns:
        The days or hours of a year.
    """
    return sum(
        (
            b.accrued_twelfths
            for b in result.closing_state.accrual.leave.balances
            if b.bucket is bucket
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("hired", "days_2026", "hours_2027"),
    [
        pytest.param(date(2018, 1, 1), "20", "104", id="nine-years"),
        pytest.param(date(2016, 6, 1), "21", "112", id="ten-years"),
        pytest.param(date(2010, 1, 1), "21", "112", id="seventeen-years"),
        pytest.param(date(2008, 1, 1), "25", "144", id="eighteen-years"),
    ],
)
def test_the_extra_ferie_become_permits(
    hired: date, days_2026: str, hours_2027: str
) -> None:
    """December 2026: 104 hours for all; January 2027: 20 days for all."""
    december, january = _run(2026, 12, hired), _run(2027, 1, hired)

    assert _yearly(december, _FERIE) == Decimal(days_2026)
    assert _yearly(december, _PAR) == Decimal(104)
    assert _yearly(january, _FERIE) == Decimal(20)
    assert _yearly(january, _PAR) == Decimal(hours_2027)


@pytest.mark.parametrize(
    ("years", "before", "after"),
    [pytest.param(10, "104", "112", id="10"), pytest.param(18, "112", "144", id="18")],
)
def test_the_tier_opens_in_the_month_the_service_is_reached(
    years: int, before: str, after: str
) -> None:
    """Hired on 1 July: June 2027 on the lower tier, July on the higher.

    So 10 years reached in July give 6 / 12 x 8 = 4 hours in 2027.
    """
    hired = date(2027 - years, 7, 1)

    assert _yearly(_run(2027, 6, hired), _PAR) == Decimal(before)
    assert _yearly(_run(2027, 7, hired), _PAR) == Decimal(after)


@pytest.mark.parametrize(
    ("subsector", "week", "hours"),
    [
        pytest.param("steel", None, "164", id="steel"),
        pytest.param("general", (20, 40), "72", id="half-time"),
        pytest.param("general", (48, 48), "172.8", id="48-hours"),
        pytest.param("general", (24, 48), "86.4", id="half-of-48"),
    ],
)
def test_the_hours_follow_the_sector_and_the_week(
    subsector: str, week: tuple[int, int] | None, hours: str
) -> None:
    """19 years: 124 + 40 in steel; 144 / 2; 144 x 1.2; half of that."""
    result = _run(2027, 1, date(2008, 1, 1), subsector=subsector, week=week)

    assert _yearly(result, _PAR) == Decimal(hours)


def test_the_ferie_left_from_2026_are_taken_as_ferie() -> None:
    """A day taken in January 2027 comes off the 25 / 12 days of December."""
    hired = date(2008, 1, 1)
    december = _run(2026, 12, hired)
    day = LeaveTakenEvent(date(2027, 1, 11), _FERIE, Decimal(1))

    zero = PeriodState.zero()
    opening = replace(
        zero, accrual=replace(zero.accrual, leave=december.closing_state.accrual.leave)
    )

    january = _run(2027, 1, hired, day, opening=opening)

    old, new = (
        b for b in january.closing_state.accrual.leave.balances if b.bucket is _FERIE
    )
    assert (old.accrued_twelfths, new.accrued_twelfths) == (Decimal(25), Decimal(20))
    assert old.taken == Decimal(1)
    assert new.taken == Decimal(0)


@pytest.mark.parametrize(
    ("year", "ferie", "permits"),
    [
        pytest.param(2026, "227.32", "118.21", id="2026"),
        pytest.param(2027, "186.45", "167.81", id="2027"),
    ],
)
def test_the_end_pays_the_permits_in_place_of_the_ferie(
    year: int, ferie: str, permits: str
) -> None:
    """19 years, dismissed on 30 June: the twelfth of June alone is left.

    Minimo and five scatti: 2,211.43 + 148.20 = 2,359.63 in 2026, 2,271.01 +
    148.20 = 2,419.21 in 2027.
    2026: 25 / 12 days x 2,359.63 / 21.625 = 227.32 and
          104 / 12 hours x 2,359.63 / 173 = 118.21
    2027: 20 / 12 days x 2,419.21 / 21.625 = 186.45 and
          144 / 12 hours x 2,419.21 / 173 = 167.81
    """
    result = _run(year, 6, date(2008, 1, 1), ended=date(year, 6, 30))
    items = {item.item_id: item.amount for item in result.pay_items}

    assert items[f"leave_ferie_{year}-06-regular"] == Decimal(ferie)
    assert items[f"leave_rol_{year}-06-regular"] == Decimal(permits)
