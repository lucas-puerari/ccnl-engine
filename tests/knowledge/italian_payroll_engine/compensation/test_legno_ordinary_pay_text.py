"""Legno arredamento: the pay of an ordinary month, the steps and the 13th.

Renewal of 3 September 2026, the table of PDF p. 53: the minimum of each level
from 1 January 2025 and from 1 September 2026, contingenza and EDR included.

CCNL of 2010: art. 34 (pp. 89-90) five steps, one every two years, from the month
after; renewal of 2026 (p. 35) the new amounts from 1 January 2027.  Art. 35 (p.
85) 50,000 lire, 25.82 euro, a month to the quadri.  Art. 36 (pp. 85-86) a 13th
month of normal pay by twelfths, a fraction over 15 days as a month; art. 123
(p. 143) the same for the apprentices.  Art. 22 (p. 67) the discontinuous worker:
the base pay over 174 "si moltiplica per l'orario settimanale medio concordato,
moltiplicato per 4,35".  Art. 38 (p. 87) and art. 54 (pp. 97-98): the result
bonus is out of the TFR, the piecework is in.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import (
    BonusEvent,
    OvertimeEvent,
    PieceworkEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.legno_cases import events_paid, month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("legno-arredamento-federlegno")
_IMPIEGATO, _QUADRO = WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO
_DAY = date(2026, 9, 9)
#: Level: minimum from 2025, from September 2026, a step of 2009, one of 2027.
_TABLE = {
    "AD3": ("3078.52", "3227.40", "14.77", "17.72"),
    "AD2": ("3020.46", "3165.80", "14.77", "17.72"),
    "AD1": ("2898.82", "3037.07", "13.92", "16.70"),
    "AC5": ("2778.20", "2909.36", "13.07", "15.68"),
    "AC4": ("2597.38", "2717.90", "11.92", "14.30"),
    "AC3": ("2416.40", "2526.29", "10.79", "12.95"),
    "AC2": ("2416.40", "2526.29", "10.79", "12.95"),
    "AS4": ("2416.40", "2526.29", "10.79", "12.95"),
    "AS3": ("2326.52", "2431.09", "10.22", "12.26"),
    "AC1": ("2234.14", "2333.39", "9.66", "11.59"),
    "AS2": ("2234.14", "2333.39", "9.66", "11.59"),
    "AS1": ("2162.04", "2257.04", "9.09", "10.91"),
    "AE4": ("2162.04", "2257.04", "9.09", "10.91"),
    "AE3": ("2071.80", "2161.48", "8.80", "10.56"),
    "AE2": ("1980.99", "2065.36", "8.53", "10.24"),
    "AE1": ("1753.18", "1824.08", "7.95", "9.54"),
}


def _category(level: str) -> WorkerCategory:
    special = {"AD3": _QUADRO, "AE1": WorkerCategory.OPERAIO}
    return special.get(level, _IMPIEGATO)


def _part(result: PeriodResult, *starts: str) -> Decimal:
    found = [i.amount for i in result.pay_items if i.item_id.startswith(starts)]
    return sum(found, Decimal(0))


_MINIMUM = ("base_salary", "allowance_CONTINGENZA", "allowance_EDR")


@pytest.mark.parametrize("level", list(_TABLE))
def test_the_minimum_of_every_level(level: str) -> None:
    """Paga base, contingenza and EDR: the totals of the table of p. 53."""
    before, after, *_ = _TABLE[level]
    august = month(level, (2026, 8), category=_category(level))
    september = month(level, (2026, 9), category=_category(level))

    assert _part(august, *_MINIMUM) == Decimal(before)
    assert _part(september, *_MINIMUM) == Decimal(after)


@pytest.mark.parametrize("level", list(_TABLE))
def test_five_steps_and_no_sixth(level: str) -> None:
    """Hired in 2015, more than ten years: five steps of the 2009 table."""
    result = month(level, (2026, 9), hired=date(2015, 1, 1), category=_category(level))

    assert _part(result, "seniority") == 5 * Decimal(_TABLE[level][2])


@pytest.mark.parametrize("level", list(_TABLE))
def test_the_first_step_of_2027(level: str) -> None:
    """Hired on 10 January 2025: two years in January, the step in February."""
    hired, category = date(2025, 1, 10), _category(level)
    january = month(level, (2027, 1), hired=hired, category=category)
    february = month(level, (2027, 2), hired=hired, category=category)

    assert _part(january, "seniority") == 0
    assert _part(february, "seniority") == Decimal(_TABLE[level][3])


def test_the_function_allowance_of_the_quadri() -> None:
    """50,000 lire / 1,936.27 = 25.82 a month at AD3, nothing at AD2."""
    quadro = month("AD3", (2026, 9), category=_QUADRO)
    clerk = month("AD2", (2026, 9), category=_IMPIEGATO)

    assert _part(quadro, "allowance_IND_FUNZIONE") == Decimal("25.82")
    assert _part(clerk, "allowance_IND_FUNZIONE") == 0


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        pytest.param(date(2026, 1, 1), "2257.04", id="whole-year"),
        pytest.param(date(2026, 9, 10), "752.35", id="21-days-of-september"),
        pytest.param(date(2026, 9, 20), "564.26", id="11-days-of-september"),
    ],
)
def test_the_thirteenth_by_twelfths(hired: date, paid: str) -> None:
    """AS1: 2,257.04 x 12 / 12, x 4 / 12 = 752.35, x 3 / 12 = 564.26."""
    result = month(
        "AS1",
        (2026, 12),
        hired=hired,
        run=PayrollRun.thirteenth(2026, 12),
        employment={"employment_period": EmploymentPeriod(hired)},
    )

    assert _part(result, *_MINIMUM) == Decimal(paid)


@pytest.mark.parametrize(
    "hired",
    [
        pytest.param(date(2024, 3, 1), id="same-firm"),
        pytest.param(date(2026, 1, 1), id="two-years-in-another-firm"),
    ],
)
@pytest.mark.parametrize("thirteenth", [False, True])
def test_the_step_of_an_apprentice(hired: date, *, thirteenth: bool) -> None:
    """AE4, third period: the midpoint and the step of AE3, its level.

    (2,161.48 + 2,257.04) / 2 = 2,209.26 and 8.80, in December and in the 13th.
    The apprenticeship with another firm counts whole (2016, p. 31: "deve essere
    computato per intero nella nuova azienda").
    """
    result = month(
        "AE4",
        (2026, 12),
        category=_IMPIEGATO,
        run=PayrollRun.thirteenth(2026, 12) if thirteenth else None,
        employment={
            "contract_type": Apprentice(33, hired_on_unemployment_benefit=False),
            "employment_period": EmploymentPeriod(hired),
            "seniority": SeniorityFact(
                33, date(2026, 12, 1), SenioritySource.EMPLOYER_RECORDS
            ),
        },
    )

    assert _part(result, *_MINIMUM) == Decimal("2209.26")
    assert _part(result, "seniority") == Decimal("8.80")


@pytest.mark.parametrize(
    ("hours", "base"), [(45, "2311.91"), (50, "2568.79"), (60, "3082.55")]
)
def test_a_discontinuous_worker(hours: int, base: str) -> None:
    """AE2, 1,540.24 + 514.79 = 2,055.03 for 40 hours: x h / 40."""
    week = WeeklyHours(Decimal(hours))
    result = month(
        "AE2",
        (2026, 9),
        employment={"full_time_weekly_hours": week, "weekly_hours": week},
    )

    assert _part(result, "base_salary", "allowance_CONTINGENZA") == Decimal(base)


def test_the_overtime_of_a_discontinuous_worker() -> None:
    """Beyond 50 hours at AE2: the same hour of the others and 30%.

    (2,568.79 + 12.91) / 217.5 x 4 = 47.48, 2,568.79 / 217.5 x 4 x 30% = 14.17.
    """
    week = WeeklyHours(Decimal(50))
    result = month(
        "AE2",
        (2026, 9),
        OvertimeEvent(_DAY, Decimal(4)),
        employment={"full_time_weekly_hours": week, "weekly_hours": week},
    )

    assert events_paid(result) == [Decimal("61.65")]


@pytest.mark.parametrize(
    ("event", "more"),
    [
        pytest.param(BonusEvent(_DAY, Decimal(250)), "-1.25", id="result-bonus"),
        pytest.param(
            PieceworkEvent(_DAY, Decimal(8), Decimal(100)), "6.91", id="piecework"
        ),
    ],
)
def test_what_enters_the_tfr(event: BonusEvent | PieceworkEvent, more: str) -> None:
    """250.00 of bonus only pays the 0.5% INPS; 100.00 of piecework is pay.

    -250 x 0.5% = -1.25; 100 / 13.5 - 100 x 0.5% = 6.91.
    """
    plain, paid = (month("AE2", (2026, 9), *e) for e in ((), (event,)))

    assert _part(paid, "tfr_") - _part(plain, "tfr_") == Decimal(more)
