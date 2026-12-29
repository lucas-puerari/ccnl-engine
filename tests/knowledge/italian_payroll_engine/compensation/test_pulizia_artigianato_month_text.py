"""Pulizia artigianato: tabellare, increments, tredicesima, holidays, absences.

- Renewal of 17 December 2025, pp. 7-9: the tabellare of every level at each of
  the seven dates.
- CCNL of 18 September 2014: art. 39 (pp. 22-23), five increments of two years,
  from the month after the two years, whole at the new level after a promotion,
  and one at once for the worker taken over with a contract who shows two years
  in the trade; art. 38 (p. 22), the tredicesima "entro il 20 dicembre", of which
  the special allowance is no part (art. 37); art. 23 (p. 13), a daily quota for
  a holiday on the rest day, the patron saint included; art. 34 (p. 19), a 22nd
  or a 26th; art. 16 (p. 10), nine months at level 6 and the pay of the higher
  duties; art. 62 (p. 36), 3% and 5% of the tabellare.
- Renewal of 27 October 2022, p. 8: a part time has every element in proportion.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_ID = "pulizia-artigianato-confartigianato"
_DATES = (date(2026, 1, 1), date(2026, 7, 1), date(2027, 2, 1), date(2027, 7, 1))
_AGREED = date(2029, 12, 1)
_SUPERMINIMO = (
    IndividualElement(
        "superminimo", Decimal(100), absorbable=False, as_of=date(2026, 1, 1)
    ),
)


def _run(*events: WorkEvent, level: str = "5", **worker: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(*events, ccnl_id=_ID, level_code=level, **worker)


@pytest.mark.parametrize(
    ("level", "before", "increase", "tranches"),
    [
        ("1", "1611.06", "273.82", ("1662.00", "1693.84", "1725.68", "1770.26")),
        ("2", "1476.82", "251.01", ("1523.52", "1552.71", "1581.90", "1622.76")),
        ("3S", "1431.41", "243.29", ("1476.67", "1504.96", "1533.25", "1572.86")),
        ("3", "1382.38", "234.95", ("1426.09", "1453.41", "1480.73", "1518.98")),
        ("4", "1306.78", "222.11", ("1348.10", "1373.93", "1399.76", "1435.92")),
        ("5", "1264.97", "215.00", ("1304.97", "1329.97", "1354.97", "1389.97")),
        ("6", "1218.54", "207.10", ("1257.07", "1281.15", "1305.23", "1338.95")),
    ],
)
def test_the_tabellare_of_the_renewal(
    level: str, before: str, increase: str, tranches: tuple[str, ...]
) -> None:
    """The printed amounts of 2026 and 2027, and the whole increase in the end."""
    base = load_ccnl(_ID).level_by_code(level).base_salary

    assert base.value_at(date(2025, 12, 31)) == Decimal(before)
    assert [base.value_at(day) for day in _DATES] == [Decimal(t) for t in tranches]
    assert base.value_at(_AGREED) == Decimal(before) + Decimal(increase)


@pytest.mark.parametrize(
    ("level", "hired", "paid"),
    [
        ("1", date(2020, 1, 1), "91.41"),
        ("2", date(2020, 1, 1), "80.55"),
        ("3S", date(2020, 1, 1), "71.28"),
        ("3", date(2020, 1, 1), "63.51"),
        ("4", date(2020, 1, 1), "55.77"),
        ("5", date(2020, 1, 1), "51.12"),
        ("6", date(2020, 1, 1), "46.47"),
        ("5", date(2010, 1, 1), "85.20"),
        ("5", date(2024, 3, 1), "17.04"),
        ("5", date(2024, 3, 2), None),
    ],
)
def test_the_increments_of_the_service(
    level: str, hired: date, paid: str | None
) -> None:
    """March 2026: three, five at most, one from the month after the two years."""
    result = _run(level=level, employment_period=EmploymentPeriod(hired))

    found = [a for a in amounts(result, "seniority") if a]
    assert found == ([] if paid is None else [Decimal(paid)])


def test_the_increments_after_a_promotion() -> None:
    """Three of level 6 at 15.49 become three of level 5 at 17.04."""
    hired = date(2020, 1, 1)
    fact = SeniorityFact(
        74,
        date(2026, 3, 1),
        SenioritySource.EMPLOYER_RECORDS,
        promotion=SeniorityPromotion(date(2026, 2, 1), "6"),
    )
    result = _run(seniority=fact, employment_period=EmploymentPeriod(hired))

    assert amounts(result, "seniority") == [Decimal("51.12")]


@pytest.mark.parametrize(
    ("taken_over", "paid"),
    [
        (date(2026, 3, 1), "17.04"),
        (date(2024, 3, 1), "34.08"),
        (date(2016, 3, 1), "85.20"),
    ],
    ids=["at-once", "two-years-later", "ten-years-later"],
)
def test_the_increment_of_a_worker_taken_over(taken_over: date, paid: str) -> None:
    """One for the two years shown, then one every two years up to five.

    The caller states the 24 months the worker showed on the day of the change.
    """
    fact = SeniorityFact(24, taken_over, SenioritySource.EMPLOYER_RECORDS)
    result = _run(seniority=fact, employment_period=EmploymentPeriod(taken_over))

    assert amounts(result, "seniority") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("worker", "paid"),
    [
        ({}, "1381.09"),
        ({"individual_elements": _SUPERMINIMO}, "1481.09"),
        (
            {"level": "1", "category": WorkerCategory.QUADRO},
            "1811.07",
        ),
        (
            {
                "weekly_hours": WeeklyHours(Decimal(20)),
                "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            },
            "690.55",
        ),
    ],
    ids=["level-5", "superminimo", "quadro", "half-time"],
)
def test_the_tredicesima(worker: dict[str, Any], paid: str) -> None:
    """December 2026: 1,329.97 + 51.12, without the 88.17 of art. 37.

    A quadro: 1,693.84 + 91.41 + 25.82, the allowance being "da computarsi su
    tutti gli istituti contrattuali" (p. 10).
    """
    result = _run(run=PayrollRun.thirteenth(2026, 12), month=12, **worker)

    assert result.period_gross == Decimal(paid)


def test_the_tredicesima_of_two_schedules() -> None:
    """Renewal of 2022, p. 11: "nei due distinti periodi".

    Hired on 1 January, full time to March and half from April: 3/12 of 1,329.97
    and 9/12 of 664.99.
    """
    state = fresh_tax_year(2026)
    runs = [(m, PayrollRun.regular(2026, m)) for m in range(1, 13)]
    runs.append((12, PayrollRun.thirteenth(2026, 12)))
    for month, run in runs:
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=run,
                payment_date=date(2026, month, 20),
                employment=Employment(
                    ccnl_id=_ID,
                    level_code="5",
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(date(2026, 1, 1)),
                    weekly_hours=WeeklyHours(Decimal(40 if month < 4 else 20)),
                    full_time_weekly_hours=WeeklyHours(Decimal(40)),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                    roles=frozenset(),
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                opening_state=state,
            )
        )
        state = result.closing_state

    assert result.period_gross == Decimal("831.24")


@pytest.mark.parametrize(
    ("hired", "twelfths"), [(date(2026, 3, 16), 1), (date(2026, 3, 17), 0)]
)
def test_the_first_twelfth(hired: date, twelfths: int) -> None:
    """Sixteen days of March count, fifteen do not: 1,304.97 / 12 = 108.75."""
    period = EmploymentPeriod(hired, date(2026, 3, 31), TerminationCause.RESIGNATION)
    result = _run(employment_period=period)

    found = [a for a in amounts(result, "extra_month_thirteenth") if a]
    assert found == [Decimal("108.75")] * twelfths


def test_the_tredicesima_paid_after_the_twentieth() -> None:
    """The date of the clause is in the data for the run to check."""
    day = load_ccnl(_ID).parameters.thirteenth_payment_day

    assert day is not None
    assert (day.month, day.day) == (12, 20)


@pytest.mark.parametrize(
    ("days", "absent"), [(5, "65.65"), (6, "55.55")], ids=["five-days", "six-days"]
)
def test_the_day_of_the_month(days: int, absent: str) -> None:
    """1,444.26 / 22 and / 26: a day not worked, and a holiday on the rest day.

    22 March 2026 is a Sunday: the patron saint of the place of work.
    """
    day = AbsenceEvent(date(2026, 3, 10), Decimal(8), working_days=1)
    unpaid = _run(day, full_time_week_days=days)
    patron = _run(
        full_time_week_days=days,
        employer=EmployerProfile(headcount=Headcount(20), patron_saint_day="03-22"),
    )

    assert amounts(unpaid, "2026-03-regular_evt0") == [Decimal(absent)]
    assert patron.period_gross - Decimal("1444.26") == Decimal(absent)


def test_the_holidays_that_fall_on_a_sunday() -> None:
    """November 2026: Ognissanti and 4 November, kept on Sunday the first.

    1,469.26 x 2 / 22 = 133.57.
    """
    result = _run(month=11, full_time_week_days=5)

    assert result.period_gross == Decimal("1469.26") + Decimal("133.57")


def test_a_part_timer() -> None:
    """Half of 1,444.26, the increments and the special allowance included."""
    result = _run(
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert result.period_gross == Decimal("722.14")


@pytest.mark.parametrize(
    ("role", "paid"),
    [("maneggio_denaro", "39.15"), ("riscossione", "65.25")],
    ids=["cash", "collection"],
)
def test_the_allowances_on_the_tabellare(role: str, paid: str) -> None:
    """3% and 5% of 1,304.97, not of the increments nor of the allowance."""
    result = _run(roles=frozenset({role}))

    assert result.period_gross - Decimal("1444.26") == Decimal(paid)


@pytest.mark.parametrize(
    ("hired", "reached"),
    [(date(2025, 7, 1), False), (date(2025, 6, 1), True)],
    ids=["ninth-month", "after-nine-months"],
)
def test_the_nine_months_at_level_six(hired: date, *, reached: bool) -> None:
    """A notice names the passage to level 5; the level is the caller's."""
    result = _run(level="6", employment_period=EmploymentPeriod(hired))
    codes = {i.code for i in result.issues}

    assert ("level_passage_reached" in codes) is reached
