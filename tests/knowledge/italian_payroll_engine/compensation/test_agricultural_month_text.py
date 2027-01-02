"""Operai agricoli e florovivaisti: the month, the hour and the extra months.

R is the renewal of 28 May 2026, C the CCNL of 23 May 2022 (PDF pages).

- Art. 50 (R p. 29-30): the salario contrattuale is of the contratto provinciale;
  a day is a 26th of the month and an hour a 169th; the provincial wages rise by
  3.4% on 1 June 2026.  Allegato 1 (R p. 52): the minimi di area.
- Art. 52 (C p. 54-55): the 13th at the pay of December; "la frazione di mese
  superiore ai quindici giorni" is a month.  Art. 53 (C p. 55): the 14th on 30
  April, at the pay of that day.  Art. 54 (C p. 55-56): the increments.
- Arts. 41 and 42 (R p. 25-28): "una giornata di paga ordinaria" more for the work
  of San Giuseppe, Ascensione, Corpus Domini and SS. Pietro e Paolo.
- Art. 17 (R p. 10-11): the part time in proportion.

Area 2, hired in January 2020, March 2026: 1,330.25 + three increments of 11.36 =
1,364.33; / 26 = 52.474 a day.  Florovivaisti 8.09 x 169 = 1,367.21.  From June
1,398.09 and 8.50259 x 169 = 1,436.94.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun, PeriodFacts
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.extra_month.schedule.rules import extra_payment_date
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    AGRI,
    FLOWERS,
    PART_TIME,
    agri_run,
    posted,
    provincial,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import SecondLevelElement

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_JUNE = date(2026, 6, 1)


@pytest.mark.parametrize(
    ("month", "element", "paid"),
    [
        (3, provincial("269.75"), "1600.00"),
        (6, provincial("256.31", _JUNE), "1654.40"),
        (12, provincial("256.31", _JUNE), "1654.40"),
    ],
    ids=["march", "june-3-4-per-cent", "december"],
)
def test_the_wage_of_the_province(
    month: int, element: SecondLevelElement, paid: str
) -> None:
    """1,600.00 a month: 269.75 over the minimo; x 1.034 = 1,654.40, 256.31 over it."""
    result = posted(agri_run(month=month, element=element))

    assert result["base_salary"] + result["allowance_contratto_provinciale"] == D(paid)


def test_the_wage_of_the_seat_of_a_landscaping_firm() -> None:
    """Allegato 2 art. 4 (R p. 56-57): the province of the seat, stated the same way."""
    result = agri_run(sector=FLOWERS, element=provincial("100.00"))

    assert posted(result)["allowance_contratto_provinciale"] == D("100.00")


@pytest.mark.parametrize(
    ("level", "roles", "increments"),
    [
        ("Area1", frozenset[str](), "37.50"),
        ("Area1", frozenset({"specialized_super"}), "38.34"),
        ("Area2", frozenset[str](), "34.08"),
        ("Area2", frozenset({"qualified_super"}), "35.79"),
        ("Area3", frozenset[str](), "29.67"),
    ],
    ids=["specialized", "specialized-super", "qualified", "qualified-super", "common"],
)
def test_three_increments(level: str, roles: frozenset[str], increments: str) -> None:
    """Hired in January 2020: three times 12.50, 12.78, 11.36, 11.93 and 9.89."""
    assert posted(agri_run(level=level, roles=roles))["seniority"] == D(increments)


@pytest.mark.parametrize(
    ("month", "days", "paid"),
    [(3, 1, "52.47"), (4, 0, "0"), (5, 1, "52.47"), (6, 2, "110.17")],
    ids=["san-giuseppe", "april", "ascension", "corpus-domini-and-29-june"],
)
@pytest.mark.parametrize("sector", ["agricoli", FLOWERS])
def test_the_abolished_holidays(sector: str, month: int, days: int, paid: str) -> None:
    """A 26th of 1,364.33 in spring and of 1,432.17 in June; florovivaisti theirs."""
    flowers = {0: "0", 1: "53.90", 2: "113.16"}
    result = posted(agri_run(sector=sector, month=month))

    expected = paid if sector == "agricoli" else flowers[days]
    assert result.get("further_holiday", D(0)) == D(expected)


def test_an_abolished_holiday_rested_instead() -> None:
    """Letter a) of the agreement of the parties: a rest day in place of the pay."""
    facts = PeriodFacts(holidays_as_permit=("03-19",))

    assert "further_holiday" not in posted(agri_run(facts=facts))


@pytest.mark.parametrize(
    ("hired", "months", "paid"),
    [
        (date(2026, 2, 1), 11, "1281.58"),
        (date(2026, 3, 16), 10, "1165.08"),
        (date(2026, 3, 17), 9, "1048.57"),
    ],
    ids=["february", "sixteen-days-of-march", "fifteen-days-of-march"],
)
def test_the_thirteenth(hired: date, months: int, paid: str) -> None:
    """Twelfths of 1,398.09, the pay of December, for the months of the year."""
    result = agri_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(hired),
    )

    assert (
        posted(result)["base_salary"] == D(paid) == round(D("1398.09") * months / 12, 2)
    )


@pytest.mark.parametrize(
    ("hired", "months", "paid"),
    [(date(2020, 1, 1), 12, "1330.25"), (date(2026, 2, 1), 3, "332.56")],
    ids=["whole", "february"],
)
def test_the_fourteenth_of_april(hired: date, months: int, paid: str) -> None:
    """Twelfths of 1,330.25, the pay of 30 April, for the months from May to April."""
    result = agri_run(
        month=4,
        run=PayrollRun.fourteenth(2026, 4),
        employment_period=EmploymentPeriod(hired),
    )

    assert (
        posted(result)["base_salary"] == D(paid) == round(D("1330.25") * months / 12, 2)
    )


def test_the_twelfths_of_who_leaves() -> None:
    """Dismissed on 30 June 2026: six twelfths of 1,398.09 and those of May and June."""
    period = EmploymentPeriod(
        date(2025, 8, 1),
        date(2026, 6, 30),
        ended_by=TerminationCause.DISMISSAL,
        just_cause=False,
    )
    result = posted(agri_run(month=6, employment_period=period))

    assert result["extra_month_thirteenth"] == D("699.05")
    assert result["extra_month_fourteenth"] == D("233.02")


def test_the_days_of_the_extra_months() -> None:
    """Art. 55 (C p. 56): by 23 December; on 30 April, with the payslips of April."""
    ccnl = load_ccnl(AGRI)

    assert extra_payment_date(ccnl, "thirteenth", 2026, 12, 27) == date(2026, 12, 23)
    assert extra_payment_date(ccnl, "fourteenth", 2026, 4, 30) == date(2026, 4, 30)


def test_a_part_time() -> None:
    """24 hours of 39: 818.62 and 20.97, 34.08 in proportion."""
    result = posted(agri_run(**PART_TIME))

    assert (result["base_salary"], result["seniority"]) == (D("818.62"), D("20.97"))


def test_ten_days_at_a_higher_area() -> None:
    """Arts. 32 and 33 (C p. 37-38): the higher pay "per tutto il periodo".

    Area 1 from 10 to 20 March: 1,330.25 x 7 / 26 + 1,458.61 x 10 / 26 +
    1,330.25 x 9 / 26 = 358.14 + 561.00 + 460.47.
    """
    segments = tuple(
        MonthSegment(date(2026, 3, day), level)
        for day, level in ((1, "Area2"), (10, "Area1"), (21, "Area2"))
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10), subsector="agricoli"),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=AGRI,
            level_code="Area2",
            opening_state=PeriodState.zero(),
            month_segments=segments,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert posted(result)["base_salary"] == D("1379.61")


@pytest.mark.parametrize(
    ("sector", "level", "month", "paid"),
    [
        ("agricoli", "Area1", 5, "1458.61"),
        ("agricoli", "Area2", 5, "1330.25"),
        ("agricoli", "Area3", 5, "991.85"),
        ("agricoli", "Area1", 6, "1533.00"),
        ("agricoli", "Area2", 6, "1398.09"),
        ("agricoli", "Area3", 6, "1042.43"),
        (FLOWERS, "Area1", 5, "1492.27"),
        (FLOWERS, "Area2", 5, "1367.21"),
        (FLOWERS, "Area3", 5, "1284.40"),
        (FLOWERS, "Area1", 6, "1568.38"),
        (FLOWERS, "Area2", 6, "1436.94"),
        (FLOWERS, "Area3", 6, "1349.90"),
    ],
    ids=[
        f"{sector}-{area}-{table}"
        for sector in ("agricoli", "florovivaisti")
        for table in ("2025-table", "2026-table")
        for area in ("Area1", "Area2", "Area3")
    ],
)
def test_the_minimo_of_the_area(sector: str, level: str, month: int, paid: str) -> None:
    """The month of a permanent worker at the minimo, May and June 2026.

    Agreement of 27 October 2023, p. 4 and 6: 1,389.15, 1,266.90 and 944.62 raised
    by 5% are 1,458.61, 1,330.25 and 991.85; the hours of the florovivaisti 8.83,
    8.09 and 7.60.  Renewal, Allegato 1 (p. 52): 1,532.999, 1,398.093, 1,042.434
    and 9.28033, 8.50259, 7.9876 an hour.  An hour is a 169th (Art. 50).
    """
    result = posted(agri_run(sector=sector, level=level, month=month))

    assert result["base_salary"] == D(paid)


@pytest.mark.parametrize(
    ("year", "month"),
    [(2026, 10), (2026, 11), (2027, 8)],
    ids=["4-october-2026", "4-november-2026", "15-august-2027"],
)
def test_a_holiday_on_a_sunday(year: int, month: int) -> None:
    """Art. 41 (R p. 25-26): one more 26th, (1,398.09 + 34.08) / 26 = 55.08."""
    result = agri_run(
        run=PayrollRun.regular(year, month), payment_date=date(year, month, 27)
    )
    paid = [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("sunday_holiday")
    ]

    assert paid == [D("55.08")]
