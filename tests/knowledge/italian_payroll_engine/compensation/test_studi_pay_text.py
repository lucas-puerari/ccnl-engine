"""Studi professionali: the month, the scatti, the extra months, the holidays.

Testo ufficiale of April 2026 (sha256 35cc1ec44a28...), PDF pages.

- Art. 140 (pp. 125-126): the minimi of four dates, each the minimo before it
  and the increase; the contingenza and the EDR are inside (art. 138, p. 124).
- Art. 141 (p. 127): 42.35, 102.53 and 110.40 for the staff in service before
  2004 under the contract of Confedertecnica.
- Art. 134 (pp. 121-122): eight scatti of three years, 30, 26, 23, 22, 20.
- Art. 137 (p. 122): the day is a twenty-sixth of the month, the hour a 170th.
- Art. 97 (pp. 93-94): a holiday on a Sunday pays a day more; the work on a
  holiday the hours and 30%, on the weekly rest made up for the 30% alone.
- Arts. 142 and 143 (p. 128): two extra months, by twelfths.
- Art. 46 (p. 75): the twelfths of a part time, of the pay of the month.
- Art. 26 (p. 60): in the prova the pay is not under the minimo of the level.
- Arts. 62 and 83 (pp. 82, 89): the same pay in telework and in agile work.

By hand, level 3, hired in January 2020: 1,706.37 + 2 x 22 = 1,750.37 a month;
/ 26 = 67.3219; / 170 = 10.2963.

Art. 56 (p. 40 of the 2024 text): the entry pay is two levels below for the
first 9 months and one for the next 6.  For level 3 that is level 4, 1,595.42,
then level 4S, 1,654.70, then 1,706.37.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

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
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_CCNL = "studi-professionali-confprofessioni"
_HALF: dict[str, Any] = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}
_DAY = date(2026, 3, 10)


def _run(*events: Any, level: str = "3", **facts: Any) -> Any:  # noqa: ANN401
    return commercio_run(*events, ccnl_id=_CCNL, level_code=level, **facts)


def _new(*, month: int = 3, **facts: Any) -> dict[str, Any]:  # noqa: ANN401
    """Return a hiring of January 2026: no scatto in the year.

    Returns:
        The facts of the run.
    """
    return {
        "month": month,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        **facts,
    }


@pytest.mark.parametrize(
    ("level", "before", "steps"),
    [
        ("Q", "2133.31", ("148.20", "63.51", "63.51", "28.23")),
        ("1", "1887.84", ("131.15", "56.20", "56.20", "24.99")),
        ("2", "1644.37", ("114.23", "48.95", "48.95", "21.76")),
        ("3S", "1525.23", ("105.96", "45.41", "45.41", "20.19")),
        ("3", "1511.37", ("105.00", "45.00", "45.00", "20.00")),
        ("4S", "1465.62", ("101.82", "43.63", "43.63", "19.40")),
        ("4", "1413.11", ("98.17", "42.07", "42.07", "18.70")),
        ("5", "1315.12", ("91.36", "39.15", "39.15", "17.41")),
    ],
)
def test_the_four_tranches_of_art_140(
    level: str, before: str, steps: tuple[str, ...]
) -> None:
    """The four original tranches precede the four separately tested renewal ones."""
    periods = load_ccnl(_CCNL).level_by_code(level).base_salary.periods
    expected, total = [], Decimal(before)
    for step in steps:
        total += Decimal(step)
        expected.append(total)

    assert [p.value for p in periods[:4]] == expected
    assert [p.valid_from for p in periods[:4]] == [
        date(2024, 3, 1),
        date(2024, 10, 1),
        date(2025, 10, 1),
        date(2026, 12, 1),
    ]


@pytest.mark.parametrize(
    ("level", "march", "december"),
    [
        ("1", "2131.39", "2156.38"),
        ("2", "1856.50", "1878.26"),
        ("3S", "1722.01", "1742.20"),
        ("3", "1706.37", "1726.37"),
        ("4S", "1654.70", "1674.10"),
        ("4", "1595.42", "1614.12"),
        ("5", "1484.78", "1502.19"),
    ],
)
def test_the_month_is_the_minimo_alone(level: str, march: str, december: str) -> None:
    """No contingenza and no EDR beside it."""
    assert _run(level=level, **_new()).period_gross == Decimal(march)
    assert _run(level=level, **_new(month=12)).period_gross == Decimal(december)


@pytest.mark.parametrize(
    ("level", "element"), [("1", "42.35"), ("2", "102.53"), ("3S", "110.40")]
)
def test_the_element_of_the_staff_of_confedertecnica(level: str, element: str) -> None:
    """In service before 2004, a fact of the caller."""
    roles = frozenset({"confedertecnica_pre_2004"})
    without = _run(level=level).period_gross

    assert _run(level=level, roles=roles).period_gross == without + Decimal(element)


@pytest.mark.parametrize(
    ("level", "hired", "total"),
    [
        ("3", date(2023, 3, 1), "22"),
        ("3", date(2023, 4, 1), None),
        ("5", date(2020, 1, 1), "40"),
        ("4", date(2020, 1, 1), "40"),
        ("4S", date(2020, 1, 1), "40"),
        ("3S", date(2020, 1, 1), "44"),
        ("2", date(2020, 1, 1), "46"),
        ("1", date(2020, 1, 1), "52"),
        ("3", date(2002, 1, 1), "176"),
        ("3", date(1990, 1, 1), "176"),
    ],
)
def test_the_scatti_of_three_years(level: str, hired: date, total: str | None) -> None:
    """From the first of the month after the three years; eight at most."""
    result = _run(level=level, employment_period=EmploymentPeriod(hired))
    found = amounts(result, "seniority")

    assert found == ([] if total is None else [Decimal(total)])


@pytest.mark.parametrize(
    ("week", "holidays"), [({}, "134.64"), (_HALF, "67.32")], ids=["full", "half"]
)
def test_the_holidays_on_a_sunday(week: dict[str, Any], holidays: str) -> None:
    """1 November and the 4th on its first Sunday: 1,750.37 x 2 / 26."""
    result = _run(month=11, **week)

    assert amounts(result, "sunday_holiday") == [Decimal(holidays)]


def test_the_holiday_on_a_sunday_takes_the_superminimo() -> None:
    """(1,750.37 + 200) x 2 / 26: the retribuzione di fatto."""
    extra = IndividualElement(
        "superminimo", Decimal(200), absorbable=False, as_of=date(2026, 1, 1)
    )
    result = _run(month=11, individual_elements=(extra,))

    assert amounts(result, "sunday_holiday") == [Decimal("150.03")]


@pytest.mark.parametrize(
    ("event", "month", "paid"),
    [
        (
            HolidayWorkEvent(date(2026, 4, 6), hours=Decimal(8), regular=True),
            4,
            ["24.71", "82.37"],
        ),
        (
            HolidayWorkEvent(
                date(2026, 3, 8),
                hours=Decimal(8),
                kind=HolidayWorkKind.REST_DAY,
                regular=True,
            ),
            3,
            ["24.71"],
        ),
    ],
    ids=["holiday", "rest-made-up-for"],
)
def test_the_work_of_a_holiday(
    event: HolidayWorkEvent, month: int, paid: list[str]
) -> None:
    """Eight hours at 10.2963 and 30% of them; on the rest the 30% alone."""
    result = _run(event, month=month)
    found = [
        i.amount for i in result.pay_items if i.kind == "night_holiday_shift_earning"
    ]

    assert found == [Decimal(p) for p in paid]


@pytest.mark.parametrize(
    ("run", "facts", "gross"),
    [
        (PayrollRun.thirteenth(2026, 12), {}, "1770.37"),
        (PayrollRun.thirteenth(2026, 12), _HALF, "885.19"),
        (
            PayrollRun.thirteenth(2026, 12),
            {"employment_period": EmploymentPeriod(date(2026, 3, 17))},
            "1438.64",
        ),
        (
            PayrollRun.thirteenth(2026, 12),
            {"employment_period": EmploymentPeriod(date(2026, 3, 18))},
            "1294.78",
        ),
        (
            PayrollRun.fourteenth(2026, 6),
            {"prior_extra_month_amount": Decimal(0)},
            "1750.37",
        ),
        (
            PayrollRun.fourteenth(2026, 6),
            {"prior_extra_month_amount": Decimal(400)},
            "1350.37",
        ),
        (
            PayrollRun.fourteenth(2026, 6),
            _new(prior_extra_month_amount=Decimal(0)),
            "853.19",
        ),
    ],
    ids=[
        "thirteenth",
        "half-time",
        "ten-twelfths",
        "nine-twelfths",
        "fourteenth",
        "less-400-already-had",
        "six-twelfths",
    ],
)
def test_the_two_extra_months(
    run: PayrollRun, facts: dict[str, Any], gross: str
) -> None:
    """1,726.37 + 44 in December, 1,750.37 in June; the new hired by twelfths."""
    result = _run(**{**facts, "run": run, "month": run.month})

    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("week", "month"), [({}, "1750.37"), (_HALF, "875.19")], ids=["full", "half"]
)
def test_the_hour_does_not_change_with_the_week(
    week: dict[str, Any], month: str
) -> None:
    """Art. 45: two hours are 20.59 on any week, and the month is in proportion."""
    hours = AbsenceEvent(_DAY, Decimal(2), no_pay_due=True, suspends_accrual=False)

    assert _run(**week).period_gross == Decimal(month)
    assert amounts(_run(hours, **week), "2026-03-regular_evt0") == [Decimal("20.59")]


@pytest.mark.parametrize(
    ("element", "hour"), [(None, "23.68"), (Decimal(170), "25.98")]
)
def test_the_superminimo_is_in_the_hour(element: Decimal | None, hour: str) -> None:
    """Two hours at 115%: 170 more a month are 1.00 more an hour."""
    elements = (
        ()
        if element is None
        else (
            IndividualElement(
                "superminimo", element, absorbable=False, as_of=date(2026, 1, 1)
            ),
        )
    )
    result = _run(OvertimeEvent(_DAY, Decimal(2)), individual_elements=elements)

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(hour)]


def test_a_promotion_keeps_the_excess_beside_the_scatti() -> None:
    """Art. 133: 100 not absorbable, beside the scatti of the new level."""
    excess = IndividualElement(
        "ad_personam", Decimal(100), absorbable=False, as_of=date(2026, 1, 1)
    )
    result = _run(level="2", individual_elements=(excess,), month=12)

    assert result.period_gross == Decimal("1878.26") + Decimal(46) + Decimal(100)


def test_the_probation_is_paid_at_the_minimo() -> None:
    """The month of a worker still in the prova."""
    period = EmploymentPeriod(date(2026, 2, 2), probation_until=date(2026, 6, 1))

    assert _run(employment_period=period).period_gross == Decimal("1706.37")


def test_a_year_of_two_schedules() -> None:
    """Art. 46: full time to March, half from April; each twelfth at its hours.

    Quattordicesima, 1,706.37: 3/12 whole and 3/12 at half.  Tredicesima,
    1,726.37: 3/12 whole and 9/12 of the 863.19 of the half.
    """
    state = fresh_tax_year(2026)
    paid: list[Decimal] = []
    runs = [(m, PayrollRun.regular(2026, m)) for m in range(1, 13)]
    runs.insert(6, (6, PayrollRun.fourteenth(2026, 6)))
    runs.append((12, PayrollRun.thirteenth(2026, 12)))
    for month, run in runs:
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=run,
                payment_date=date(2026, month, 27),
                employment=Employment(
                    ccnl_id="studi-professionali-confprofessioni",
                    level_code="3",
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(date(2026, 1, 1)),
                    weekly_hours=WeeklyHours(Decimal(40 if month < 4 else 20)),
                    full_time_weekly_hours=WeeklyHours(Decimal(40)),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                    roles=frozenset(),
                    prior_extra_month_amount=Decimal(0),
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                opening_state=state,
            )
        )
        state = result.closing_state
        paid.append(result.period_gross)

    assert (paid[6], paid[-1]) == (Decimal("639.89"), Decimal("1078.99"))


@pytest.mark.parametrize(
    ("hired", "month", "gross"),
    [
        (date(2026, 1, 1), 3, "1595.42"),
        (date(2025, 3, 1), 3, "1654.70"),
        (date(2025, 1, 1), 5, "1706.37"),
    ],
    ids=["two-below", "one-below", "own-level"],
)
def test_the_entry_pay_climbs_to_the_level(
    hired: date, month: int, gross: str
) -> None:
    """The over 50 or long-term unemployed hired with the entry pay."""
    result = _run(
        month=month,
        contract_type=Permanent(entry_pay=True),
        employment_period=EmploymentPeriod(hired),
    )

    assert result.period_gross == Decimal(gross)
