"""A week divisor of some categories only.

Grafica Parte terza art. 3 (p. 96): the impiegati divide by 156 "per
l'orario collegato al turno notturno", the 36-hour third shift; the operai
keep 173 on any week (Parte seconda art. 3, p. 84).
"""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.working_time.models import TimeSupplements
from italian_payroll_engine.working_time.week.rules import with_week_divisor

_GRAFICA = load_ccnl("grafica-editoria-aieg")
_WEEK = WeeklyHours(Decimal(36))


def _divisor(category: WorkerCategory | None) -> Decimal | None:
    ccnl = with_week_divisor(_GRAFICA, _WEEK, category)
    return ccnl.parameters.hourly_divisor.periods[-1].value


@pytest.mark.parametrize(
    ("category", "divisor"),
    [
        (WorkerCategory.IMPIEGATO, Decimal(156)),
        (WorkerCategory.OPERAIO, Decimal(173)),
    ],
)
def test_the_week_divisor_of_the_category(
    category: WorkerCategory, divisor: Decimal
) -> None:
    """The impiegato on 36 hours takes 156, the operaio 173."""
    assert _divisor(category) == divisor


def test_a_worker_of_another_category_keeps_the_ccnl_divisor() -> None:
    """No divisor of the week reaches a quadro or an unstated category."""
    unchanged = _GRAFICA.parameters.hourly_divisor
    assert with_week_divisor(_GRAFICA, _WEEK, WorkerCategory.QUADRO) is _GRAFICA
    assert with_week_divisor(_GRAFICA, _WEEK) is _GRAFICA
    assert _GRAFICA.parameters.hourly_divisor == unchanged


def _rules(*categories: frozenset[WorkerCategory] | None) -> dict[str, object]:
    assert _GRAFICA.work_rules is not None
    supplements = _GRAFICA.work_rules.time_supplements
    assert supplements is not None
    week = supplements.week_divisors[0]
    data = supplements.model_dump()
    data["week_divisors"] = [
        week.model_copy(update={"categories": c}).model_dump() for c in categories
    ]
    return data


@pytest.mark.parametrize(
    "categories",
    [
        (frozenset({WorkerCategory.IMPIEGATO}), frozenset({WorkerCategory.OPERAIO})),
    ],
)
def test_disjoint_categories_may_share_a_week(
    categories: tuple[frozenset[WorkerCategory], ...],
) -> None:
    """The same week twice, for different workers, is accepted."""
    TimeSupplements.model_validate(_rules(*categories))


@pytest.mark.parametrize(
    "categories",
    [
        (frozenset({WorkerCategory.IMPIEGATO}), frozenset({WorkerCategory.IMPIEGATO})),
        (None, frozenset({WorkerCategory.OPERAIO})),
        (frozenset({WorkerCategory.OPERAIO}), None),
    ],
    ids=["same-category", "all-then-one", "one-then-all"],
)
def test_a_week_twice_for_the_same_worker_is_refused(
    categories: tuple[frozenset[WorkerCategory] | None, ...],
) -> None:
    """Two divisors of one week reaching the same worker are refused."""
    with pytest.raises(ValidationError, match="each week other than"):
        TimeSupplements.model_validate(_rules(*categories))
