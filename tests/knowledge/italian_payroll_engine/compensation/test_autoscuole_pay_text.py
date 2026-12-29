"""Autoscuole UNASCA, the elements of the monthly pay on the signed text of 2023.

Read on the page images of the CCNL of 28 February 2023 and of the
rectification of 14 March 2023, before the renewal of 1 November 2026.

- Minimi of the rectification, contingenza (art. 13 c. 4, p. 17) and EDR
  10.33: the printed totals are 2,040.34 for the quadri (2,066.16 with the
  function allowance of 25.82 of art. 6), 1,684.04, 1,509.81, 1,437.20,
  1,388.57 and 1,236.50.
- Part time (art. 42 c. 13, p. 46), 20 hours of 39 at level 4: 542.09, 226.88
  and 5.30.
- Extra months (arts. 18-19, p. 20), level 4: the 13th on the pay of December
  2026, minimo 1,197.07; the 14th on the pay of June 2026, minimo 1,057.07, for
  the year from 1 July 2025.  A month of more than 15 days counts: hired on 16
  March 10/12 (997.56), on 17 March 9/12 (897.80); hired on 16 January 6/12
  (528.54), on 17 January 5/12 (440.45).
- Supplements (arts. 15 and 16, pp. 17-18) on 1509.81 / 170 = 8.881235 an hour:
  night 20%, 6 h = 10.66; Sunday with a rest on another day 20%, 5 h = 8.88, by
  night 50%, 22.20; holiday within the normal hours 50%, 22.20, by night the
  same, the greater rate absorbing the smaller (art. 16 c. 7).  Overtime of a
  Sunday or a holiday 55%, 2 h = 27.53, by night 80%, 31.97.  The driving
  instructor, level 2, has 10% by night: 1388.57 / 170 x 10% x 6 = 4.90.
- Increments (art. 17, p. 19): one every two years, five at most.  Hired on 2
  January 2020, three in June 2026; a quadro of 2010 has five, 118.80.
- Apprentices (art. 43 c. 5 g, p. 50): two levels below for 16 months, one for
  16, then their level; level 2, 24 months one below; level 1 its own pay.
- Ente bilaterale (art. 2, p. 7): 2 euro a month for the workers past the
  probation.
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
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

_JUNE = PayrollRun.regular(2026, 6)
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)
_FOURTEENTH = PayrollRun.fourteenth(2026, 6)
_HIRED = date(2025, 1, 2)


def _items(
    level: str,
    *events: WorkEvent,
    run: PayrollRun = _JUNE,
    hired: date = _HIRED,
    contract: Permanent | Apprentice | None = None,
    hours: str = "39",
    roles: frozenset[str] = frozenset(),
    probation_until: date | None = None,
) -> dict[str, Decimal]:
    """Run the pay of a worker.

    Returns:
        The amounts by item id, the period taken out of it.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code=level,
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(
                    hired, None, probation_until=probation_until
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
                roles=roles,
            ),
            employer=EmployerProfile(
                headcount=Headcount(10),
                contractual_funds=frozenset({"fondo_est", "ente_bilaterale"}),
            ),
            facts=PeriodFacts(events=events),
        )
    )
    period = f"{run.year}-{run.month:02d}-{run.run_kind.value}"
    return {
        item.item_id.replace(period, "").strip("_").replace("__", "_"): item.amount
        for item in result.pay_items
    }


def _contractual(items: dict[str, Decimal]) -> tuple[Decimal, ...]:
    return tuple(
        amount
        for name, amount in items.items()
        if name.startswith(("base_salary", "allowance"))
    )


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "contingency", "total"),
    [
        ("Q", "452.81", "2066.16"),
        ("5", "445.84", "1684.04"),
        ("4", "442.41", "1509.81"),
        ("3", "439.83", "1437.20"),
        ("2", "439.83", "1388.57"),
        ("1", "437.56", "1236.50"),
    ],
    ids=["Q", "5", "4", "3", "2", "1"],
)
def test_the_month_of_each_level(level: str, contingency: str, total: str) -> None:
    """The contingenza of art. 13 and the totals of the rectification."""
    items = _items(level)
    assert items["allowance_CONTINGENZA"] == Decimal(contingency)
    assert sum(_contractual(items)) == Decimal(total)


@pytest.mark.census("autoscuole-unasca")
def test_the_function_allowance_of_the_quadri() -> None:
    """25.82 for fourteen months, to the quadri alone."""
    paid = [
        _items("Q", run=run)["allowance_IND_FUNZIONE_Q"]
        for run in (_JUNE, _FOURTEENTH, _THIRTEENTH)
    ]
    assert paid == [Decimal("25.82")] * 3
    assert "allowance_IND_FUNZIONE_Q" not in _items("5")


@pytest.mark.census("autoscuole-unasca")
def test_a_part_time_month() -> None:
    """Every element at 20/39 of its full-time amount."""
    assert _contractual(_items("4", hours="20")) == (
        Decimal("542.09"),
        Decimal("226.88"),
        Decimal("5.30"),
    )


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("run", "hired", "minimo"),
    [
        (_THIRTEENTH, _HIRED, "1197.07"),
        (_THIRTEENTH, date(2026, 3, 16), "997.56"),
        (_THIRTEENTH, date(2026, 3, 17), "897.80"),
        (_FOURTEENTH, _HIRED, "1057.07"),
        (_FOURTEENTH, date(2026, 1, 16), "528.54"),
        (_FOURTEENTH, date(2026, 1, 17), "440.45"),
    ],
    ids=[
        "13th-full",
        "13th-16-days",
        "13th-15-days",
        "14th-full",
        "14th-16-days",
        "14th-15-days",
    ],
)
def test_the_extra_months(run: PayrollRun, hired: date, minimo: str) -> None:
    """A twelfth of the month for each month of more than 15 days."""
    assert _items("4", run=run, hired=hired)["base_salary"] == Decimal(minimo)


def _overtime(kind: OvertimeKind) -> OvertimeEvent:
    return OvertimeEvent(date(2026, 6, 7), Decimal(2), kind=kind)


def _holiday(kind: HolidayWorkKind) -> HolidayWorkEvent:
    return HolidayWorkEvent(date(2026, 6, 7), hours=Decimal(5), kind=kind)


_NIGHT = NightShiftEvent(date(2026, 6, 9), hours=Decimal(6))


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "roles", "event", "amount"),
    [
        ("4", frozenset(), _NIGHT, "10.66"),
        ("2", frozenset({"istruttore_guida"}), _NIGHT, "4.90"),
        ("4", frozenset(), _holiday(HolidayWorkKind.SUNDAY), "8.88"),
        ("4", frozenset(), _holiday(HolidayWorkKind.NIGHT_SUNDAY), "22.20"),
        ("4", frozenset(), _holiday(HolidayWorkKind.HOLIDAY), "22.20"),
        ("4", frozenset(), _holiday(HolidayWorkKind.NIGHT_HOLIDAY), "22.20"),
        ("4", frozenset(), _overtime(OvertimeKind.HOLIDAY), "27.53"),
        ("4", frozenset(), _overtime(OvertimeKind.NIGHT_HOLIDAY), "31.97"),
        ("4", frozenset(), _overtime(OvertimeKind.SUNDAY), "27.53"),
        ("4", frozenset(), _overtime(OvertimeKind.NIGHT_SUNDAY), "31.97"),
    ],
    ids=[
        "night",
        "night-instructor",
        "sunday-rest",
        "sunday-night",
        "holiday",
        "holiday-night",
        "overtime-holiday",
        "overtime-holiday-night",
        "overtime-sunday",
        "overtime-sunday-night",
    ],
)
def test_the_supplements(
    level: str, roles: frozenset[str], event: WorkEvent, amount: str
) -> None:
    """The rates of arts. 15 and 16 on the hourly pay over 170."""
    assert _items(level, event, roles=roles)["evt0"] == Decimal(amount)


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("Q", date(2010, 1, 4), "118.80"),
        ("5", date(2020, 1, 2), "55.77"),
        ("4", date(2020, 1, 2), "48.03"),
        ("3", date(2020, 1, 2), "44.94"),
        ("2", date(2020, 1, 2), "43.38"),
        ("1", date(2020, 1, 2), "37.17"),
    ],
    ids=["Q-max", "5-three", "4-three", "3-three", "2-three", "1-three"],
)
def test_the_increments_of_art_17(level: str, hired: date, amount: str) -> None:
    """The amount of the level for each period of two years, five at most."""
    assert _items(level, hired=hired)["seniority"] == Decimal(amount)


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "months", "minimo"),
    [
        ("1", 0, "788.61"),
        ("2", 0, "788.61"),
        ("2", 24, "938.41"),
        ("3", 0, "788.61"),
        ("3", 16, "938.41"),
        ("3", 32, "987.04"),
        ("4", 16, "987.04"),
        ("5", 0, "987.04"),
        ("5", 32, "1227.87"),
    ],
    ids=["1-0", "2-0", "2-24", "3-0", "3-16", "3-32", "4-16", "5-0", "5-32"],
)
def test_the_level_of_an_apprentice(level: str, months: int, minimo: str) -> None:
    """The minimo of the level of the period, by the table of art. 43."""
    items = _items(level, contract=Apprentice(months))
    assert items["base_salary"] == Decimal(minimo)


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("probation_until", "amount"),
    [(date(2026, 5, 31), "2.00"), (date(2026, 6, 30), "0")],
    ids=["confirmed", "on-probation"],
)
def test_the_ente_bilaterale(probation_until: date, amount: str) -> None:
    """2 euro of the employer from the month after the probation."""
    items = _items("4", hired=date(2026, 3, 2), probation_until=probation_until)
    assert items.get("ente_bilaterale_er", Decimal(0)) == Decimal(amount)
