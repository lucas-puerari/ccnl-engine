"""Artisan bakeries and food crafts: maternity, marriage, violence, paid permits.

Signed text of 6 June 2024, Part I, PDF pages of the FLAI print.

- Art. 47 (p. 100): for the five months of maternity "un'integrazione [...] fino a
  garantire il 100% della retribuzione di fatto netta mensile".
- Art. 50 (p. 102): "15 giorni consecutivi di calendario" for the marriage; the
  operai have their pay "in via anticipata", the INPS allowance included.
- Art. 68 (p. 132): "ulteriori 3 mesi di aspettativa", two of them with "30% della
  retribuzione tabellare".
- Arts. 8, 44 and 45 (pp. 35, 97): paid hours for the assembly and the first days at
  nursery, three paid days for a bereavement.

May 2026: A2 1,926.17, B2 1,779.52, food level 4 1,741.84.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InsuredPermitKind,
    MaternityLeaveEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("panificazione-artigianato-confartigianato")

_ITEM = "2026-05-regular_evt0"


def _may(
    level: str,
    event: WorkEvent,
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> PeriodResult:
    return run(
        "regular",
        5,
        ccnl="panificazione-artigianato-confartigianato",
        hired=date(2026, 1, 1),
        events=(event,),
        employment={"level_code": level, "category": category},
        employer={"subsector": "alimentazione" if level == "4" else None},
    )


def test_the_maternity_is_brought_to_the_net_pay() -> None:
    """B2, the whole of May: INPS 1,779.52 x 13/12 / 30 x 80% x 31 = 1,593.66.

    Free of the worker's 9.44% it stands for 1,593.66 / 0.9056 = 1,759.78 of pay:
    the firm adds 19.74.
    """
    result = _may("B2", MaternityLeaveEvent(date(2026, 5, 1), date(2026, 5, 31)))

    assert amounts(result, f"{_ITEM}_abs") == [Decimal("1779.52")]
    assert amounts(result, f"{_ITEM}_inps") == [Decimal("1593.66")]
    assert amounts(result, f"{_ITEM}_intg") == [Decimal("19.74")]


@pytest.mark.parametrize(
    ("category", "allowance"),
    [
        pytest.param(WorkerCategory.OPERAIO, ["518.58"], id="operaio"),
        pytest.param(WorkerCategory.IMPIEGATO, [], id="impiegato"),
    ],
)
def test_the_marriage_leave_leaves_the_pay_as_it_is(
    category: WorkerCategory, allowance: list[str]
) -> None:
    """4 to 18 May: seven days of 1,926.17 / 26 are of INPS, which the firm advances."""
    days = tuple(date(2026, 5, d) for d in (4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 18))
    leave = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)
    result = _may("A2", leave, category)

    assert amounts(result, f"{_ITEM}_abs") == [Decimal(a) for a in allowance]
    assert amounts(result, f"{_ITEM}_inps") == [Decimal(a) for a in allowance]


def test_the_paid_months_after_those_of_the_law() -> None:
    """Food level 4, five days after the ninety: 30% of 1,741.84 x 6 / 26 = 120.59.

    Monday to Friday is a week of six 26ths.
    """
    days = tuple(date(2026, 5, d) for d in range(4, 9))
    leave = GenderViolenceLeaveEvent(days=days, days_taken_before=Decimal(90))

    assert amounts(_may("4", leave), f"{_ITEM}_own") == [Decimal("120.59")]


@pytest.mark.parametrize(
    ("reason", "hours", "last"),
    [
        pytest.param("bereavement", 16, date(2026, 5, 6), id="bereavement"),
        pytest.param("nursery_settling_in", 8, None, id="nursery"),
        pytest.param("union_assembly", 2, None, id="assembly"),
    ],
)
def test_a_paid_permit_takes_nothing_off(
    reason: str, hours: int, last: date | None
) -> None:
    """The month stays at 1,926.17; the same hours without a reason are taken off."""
    first = date(2026, 5, 5)
    permit = AbsenceEvent(first, Decimal(hours), end_date=last, reason=reason)
    unpaid = AbsenceEvent(first, Decimal(hours), end_date=last)

    assert sum(amounts(_may("A2", permit), _ITEM)) == 0
    assert sum(amounts(_may("A2", unpaid), _ITEM)) == round(
        Decimal("1926.17") / 173 * hours, 2
    )


def test_unpaid_hours_are_taken_off_at_173() -> None:
    """Art. 31 (p. 71), B4, one day of eight hours: 1,589.36 / 173 x 8 = 73.50."""
    day = AbsenceEvent(date(2026, 5, 5), Decimal(8), working_days=1)
    result = _may("B4", day)

    assert sum(amounts(result, _ITEM)) == Decimal("73.50")
    assert "absence_hour_without_clause" not in {i.code for i in result.issues}


def test_the_study_hours_keep_the_month_whole() -> None:
    """Arts. 60 and 64 (pp. 125, 128): 150 hours in three years, one more refused."""
    day, kind = date(2026, 5, 5), StudyPermitKind.RIGHT_TO_STUDY
    taken = StudyPermitEvent(day, kind, Decimal(150))
    over = StudyPermitEvent(day, kind, Decimal(1), hours_taken_before=Decimal(150))

    assert _may("A2", taken).period_gross == Decimal("1926.17")
    with pytest.raises(InvalidInputError, match="0 left of the 150"):
        _may("A2", over)
