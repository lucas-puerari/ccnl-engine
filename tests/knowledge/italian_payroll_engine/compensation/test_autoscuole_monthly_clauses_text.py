"""Autoscuole UNASCA, clauses of 28 February 2023 that move the monthly pay.

Read on the page images of the signed scan.  Level 4 in 2026 before the
renewal: minimo 1,057.07, contingenza 442.41, EDR 10.33, 1,509.81 in all.

- Art. 16 c. 9 (p. 18): on a five-day week the Saturday is overtime at 40%.
  Four hours: 1509.81 / 170 x 1.40 x 4 = 49.73.
- Art. 11 cc. 1, 2 and 4 (p. 15): a holiday on a Saturday, a Sunday or another
  holiday pays a further day, a 22nd on a five-day week and a 26th on a six-day
  week (art. 13 c. 3, p. 16).  15 August 2026 is a Saturday and 4 October 2026,
  a holiday the law adds from 2026, a Sunday: 1509.81 / 22 = 68.63 and
  1509.81 / 26 = 58.07.  June 2026 has none.
- Art. 12 (p. 16): the workers in service on 3 July 2013 have 3.00 a month at
  level 4 in place of the 4 November holiday, 1,512.81 in all.
- Art. 23 D cc. 1-3 (p. 25): the whole pay for 3 months and half for 5 up to
  five years of service, for 5 months and for 7 beyond, the INAIL share set
  against it over one less the worker's INPS rate (9.19% and a third of 0.80%
  for the FIS, 9.4567%).  Injury of 31 January 2026, a week of 39 hours:

  - March, days 29 to 59: INAIL 1509.81 / 170 x 39 / 6 x 60% x 31 = 1073.74;
    top-up 1509.81 - 1073.74 / 0.905433 = 323.92;
  - June, days 121 to 150, at 75%: INAIL 1298.88; half the pay is below it, no
    top-up;
  - June, over five years of service and three scatti of 16.01, still in full:
    1557.84 a month, INAIL 1340.20, top-up 1557.84 - 1480.18 = 77.66.
- Art. 23 D c. 1: the treatment is of the workers "non in prova".
"""

from __future__ import annotations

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
)
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    SicknessEpisode,
    WorkEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)

_HIRED = date(2025, 1, 2)


def _items(
    month: int,
    *events: WorkEvent,
    hired: date = _HIRED,
    week_days: int = 5,
    probation_until: date | None = None,
) -> dict[str, Decimal]:
    """Run ``month`` of 2026 at level 4.

    Returns:
        The amounts by item id, the period taken out of it.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, None, probation_until=probation_until
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(39)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
                full_time_week_days=week_days,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),
        )
    )
    period = f"2026-{month:02d}-regular"
    return {
        item.item_id.replace(period, "").strip("_"): item.amount
        for item in result.pay_items
    }


@pytest.mark.census("autoscuole-unasca")
def test_saturday_of_a_five_day_week() -> None:
    """Four hours of a Saturday at 40%, whatever the tier of the week."""
    items = _items(
        6, OvertimeEvent(date(2026, 6, 13), Decimal(4), kind=OvertimeKind.SATURDAY)
    )
    assert items["evt0"] == Decimal("49.73")


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("month", "week_days", "amount"),
    [(8, 5, "68.63"), (10, 5, "68.63"), (10, 6, "58.07"), (6, 5, "0")],
    ids=["saturday", "fourth-october", "six-day-week", "no-holiday"],
)
def test_a_holiday_on_a_saturday_or_a_sunday(
    month: int, week_days: int, amount: str
) -> None:
    """A further day of the monthly pay, by the days of the week."""
    items = _items(month, week_days=week_days)
    assert items.get("sunday_holiday", Decimal(0)) == Decimal(amount)


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("hired", "amount"),
    [(date(2013, 7, 3), "3.00"), (date(2013, 7, 4), "0")],
    ids=["in-service", "hired-later"],
)
def test_the_element_of_the_fourth_of_november(hired: date, amount: str) -> None:
    """3.00 a month to the workers in service on 3 July 2013."""
    items = _items(6, hired=hired)
    assert items.get("allowance_EDR_4_NOVEMBRE", Decimal(0)) == Decimal(amount)


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("month", "hired", "inail", "top_up"),
    [
        (3, _HIRED, "1073.74", "323.92"),
        (6, _HIRED, "1298.88", "0"),
        (6, date(2019, 1, 2), "1340.20", "77.66"),
    ],
    ids=["first-month", "fifth-month", "fifth-month-senior"],
)
def test_a_work_injury(month: int, hired: date, inail: str, top_up: str) -> None:
    """The INAIL share topped up to the whole pay, then to half of it."""
    injury = WorkInjuryEvent(date(2026, 1, 31), date(2026, 12, 31))
    items = _items(month, injury, hired=hired)
    assert (items["evt0_inail"], items.get("evt0_intg", Decimal(0))) == (
        Decimal(inail),
        Decimal(top_up),
    )


@pytest.mark.parametrize(
    ("probation_until", "paid"),
    [(date(2026, 6, 30), False), (date(2026, 4, 30), True)],
    ids=["on-probation", "after-it"],
)
def test_sickness_during_the_probation(probation_until: date, *, paid: bool) -> None:
    """The three waiting days are paid only after the probation."""
    sickness = SicknessEpisode("S1", date(2026, 6, 8), date(2026, 6, 10))
    items = _items(6, sickness, probation_until=probation_until)
    assert (items.get("evt0_crnz", Decimal(0)) > 0) is paid
