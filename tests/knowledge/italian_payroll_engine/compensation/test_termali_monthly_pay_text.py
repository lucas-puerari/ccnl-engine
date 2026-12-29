"""Terme Federterme arts. 30, 32, 35, 36, 37, 82 and 83: the pay of the month.

CCNL of 8 October 2024 (PDF 5032131e3e37):

- art. 82 (p. 69): the minimi of the nine levels from 1 October 2024, 1 June
  and 1 December 2025, 1 June and 1 December 2026;
- art. 36 1) (pp. 45-46): five increments, one every two years;
- art. 37 I (p. 47): a thirteenth at Christmas and a fourteenth in June, "pari
  alla retribuzione mensile di fatto";
- art. 35 II b) (p. 45): the hours not worked at the monthly pay over 173.33;
- art. 30 IV (p. 42): a holiday on a Sunday pays 1/26 of the month more, and
  art. 32 (p. 43) treats 4 November as one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.inputs import PersonalWithholding

pytestmark = pytest.mark.census("aziende-termali-federterme")

_EDR = Decimal("10.32")
#: Minimo on 1 October 2024, step, contingenza and increment of each level.
_TABLE = {
    "1SA": ("1849.22", "65.63", "531.96", "18.07"),
    "1SB": ("1733.55", "61.52", "531.38", "18.07"),
    "1": ("1571.74", "55.78", "528.99", "16.01"),
    "2": ("1286.66", "45.66", "521.47", "13.68"),
    "3": ("1078.64", "38.28", "516.42", "12.13"),
    "4S": ("1017.02", "36.09", "515.01", "11.62"),
    "4": ("986.20", "35.00", "514.86", "11.62"),
    "5": ("878.13", "31.17", "513.32", "11.36"),
    "6": ("770.60", "27.34", "510.89", "10.58"),
}
#: Art. 15 admits one qualifica alone at these levels; the others take impiegati.
_CATEGORY = {
    "1SA": WorkerCategory.QUADRO,
    "1SB": WorkerCategory.QUADRO,
    "4S": WorkerCategory.OPERAIO,
    "6": WorkerCategory.OPERAIO,
}


def monthly_run(
    level: str,
    run: PayrollRun,
    hired: date = date(2026, 1, 1),
    *events: WorkEvent,
    elements: tuple[IndividualElement, ...] = (),
    withholdings: tuple[PersonalWithholding, ...] = (),
) -> PeriodResult:
    """Return the run of an employee of ``level`` hired on ``hired``.

    Returns:
        The result, with an opening state of a new tax year.
    """
    category = _CATEGORY.get(level, WorkerCategory.IMPIEGATO)
    return ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                individual_elements=elements,
                personal_withholdings=withholdings,
                pension_fund=NoPensionFund(),
                tfr_fund=no_tfr_fund(run.year),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(run.year),
        )
    )


def _due(level: str, steps: int, increments: int) -> Decimal:
    minimo, step, contingenza, increment = map(Decimal, _TABLE[level])
    return minimo + steps * step + contingenza + _EDR + increments * increment


@pytest.mark.parametrize("level", _TABLE)
@pytest.mark.parametrize(
    ("month", "steps"), [(3, 2), (6, 3)], ids=["december-2025", "june-2026"]
)
def test_the_nine_levels(level: str, month: int, steps: int) -> None:
    """The minimo of the date, the contingenza of art. 83 and the EDR."""
    result = monthly_run(level, PayrollRun.regular(2026, month))

    assert result.period_gross == _due(level, steps, 0)


@pytest.mark.parametrize("level", _TABLE)
@pytest.mark.parametrize(
    ("hired", "increments"),
    [
        (date(2024, 4, 1), 0),
        (date(2024, 3, 1), 1),
        (date(2018, 3, 1), 4),
        (date(2016, 3, 1), 5),
        (date(2010, 3, 1), 5),
    ],
    ids=["23-months", "two-years", "eight-years", "ten-years", "sixteen-years"],
)
def test_the_five_increments(level: str, hired: date, increments: int) -> None:
    """One every two years, five at most."""
    result = monthly_run(level, PayrollRun.regular(2026, 3), hired)

    assert result.period_gross == _due(level, 2, increments)


@pytest.mark.parametrize(
    ("run", "due"),
    [
        (PayrollRun.thirteenth(2026, 12), "1571.90"),
        (PayrollRun.fourteenth(2026, 6), "1530.40"),
    ],
    ids=["thirteenth", "fourteenth"],
)
def test_the_extra_months_are_a_month_of_pay(run: PayrollRun, due: str) -> None:
    """Level 5 with four increments of 11.36, the EDR in the thirteenth alone.

    December 1,002.82 ("a regime") + 513.32 + 45.44 + 10.32; June 971.64 +
    513.32 + 45.44.  Art. 83 II pays the EDR "per 13 mensilità".
    """
    result = monthly_run("5", run, date(2018, 3, 1))

    assert result.period_gross == Decimal(due)


def test_the_hours_not_worked_are_off_at_the_hourly_quota() -> None:
    """1,464.11 / 173.33 x 5 = 42.23, taken off the month."""
    absence = AbsenceEvent(date(2026, 3, 11), Decimal(5), suspends_accrual=False)
    result = monthly_run("5", PayrollRun.regular(2026, 3), date(2026, 1, 1), absence)
    taken = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]

    assert taken == [Decimal("42.23")]


@pytest.mark.parametrize(
    ("month", "days"),
    [(3, 0), (10, 1), (11, 2)],
    ids=["march", "san-francesco", "ognissanti-and-4-november"],
)
def test_a_holiday_on_a_sunday_pays_a_quota(month: int, days: int) -> None:
    """In 2026 4 October and 1 November are Sundays; 4 November is one always.

    1,495.28 / 26 = 57.51 for each from June on.
    """
    result = monthly_run("5", PayrollRun.regular(2026, month))
    due = _due("5", 2 if month == 3 else 3, 0)

    assert result.period_gross - due == days * Decimal("57.51")
