"""Chimica, the Abrasivi: the hourly pay over 173 (art. 20 punto 4).

CNEL 579, art. 20 punto 4: "La retribuzione oraria si ottiene dividendo la
retribuzione mensile per 175", and for the sector: "Specificità settoriali:
Ceramica e Abrasivi La retribuzione oraria si ottiene dividendo la
retribuzione di fatto per 173".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.subsector.own.rules import own_parameters
from italian_payroll_engine.working_time.subsector.rules import with_subsector

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.validity.rules import TimeSeries


@pytest.mark.parametrize(
    ("subsector", "category", "divisor"),
    [
        ("abrasivi", WorkerCategory.OPERAIO, "173"),
        ("abrasivi", WorkerCategory.IMPIEGATO, "173"),
        ("abrasivi", WorkerCategory.QUADRO, "173"),
        ("abrasivi", None, "173"),
        (None, WorkerCategory.OPERAIO, "175"),
        (None, None, "175"),
    ],
)
def test_the_abrasivi_divide_by_173(
    subsector: str | None, category: WorkerCategory | None, divisor: str
) -> None:
    """Every category of the Abrasivi; the other sectors keep 175."""
    ccnl, _ = with_subsector(
        load_ccnl("chimica-farmaceutica-federchimica"),
        subsector,
        category,
        level_code="D1",
    )
    assert ccnl.parameters.hourly_divisor.value_at(date(2026, 3, 1)) == Decimal(divisor)


def _own(changes: dict[WorkerCategory, TimeSeries | None]) -> object:
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.subsector_rules["abrasivi"]
    divisors = {**rules.hourly_divisor_by_category, **changes}
    kept = {c: d for c, d in divisors.items() if d is not None}
    own = own_parameters(
        ccnl.parameters,
        rules.model_copy(update={"hourly_divisor_by_category": kept}),
        None,
    )
    return own.get("hourly_divisor")


def _divided_by(value: int) -> TimeSeries:
    divisor = load_ccnl("chimica-farmaceutica-federchimica").parameters.hourly_divisor
    period = divisor.periods[0].model_copy(update={"value": Decimal(value)})
    return divisor.model_copy(update={"periods": (period,)})


@pytest.mark.parametrize("category", [c for c in WorkerCategory if c != "dirigente"])
def test_an_unstated_category_takes_a_divisor_all_share(
    category: WorkerCategory,
) -> None:
    """None when a category has another divisor, or none of its own."""
    assert _own({}) is not None
    assert _own({category: None}) is None
    assert _own({category: _divided_by(190)}) is None
