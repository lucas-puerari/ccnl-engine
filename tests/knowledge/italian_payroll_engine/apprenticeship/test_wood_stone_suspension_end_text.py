"""2018 Art. 56(7), PDF pp. 5-6: extension without delaying wage steps.

Wood D March 2026 base EUR 1,639.71: the pay calendar has reached its
100% final band even if the contract end is extended. Forty-four plus sixteen
days qualify; fifteen plus forty-five do not (only episodes over fifteen count).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.completion import training_end
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _base(suspensions: tuple[int, ...]) -> Decimal:
    run = march_run(
        "legno-lapidei-artigianato-confartigianato",
        "D",
        WorkerCategory.OPERAIO,
        period=EmploymentPeriod(date(2021, 3, 1)),
        contract=Apprentice(60, track="gruppo_2_legno", suspension_days=suspensions),
    )
    return sum(
        (
            item.amount
            for item in run.pay_items
            if item.item_id.startswith("base_salary")
        ),
        Decimal(0),
    )


def test_sixty_qualifying_days_extend_training_not_salary_steps() -> None:
    """Sixty days from two episodes longer than fifteen extend the end."""
    ccnl = load_ccnl("legno-lapidei-artigianato-confartigianato")
    level = next(level for level in ccnl.levels if level.code == "D")
    hired = date(2021, 3, 1)

    def end(suspensions: tuple[int, ...]) -> date | None:
        return training_end(
            ccnl,
            level,
            Apprentice(60, track="gruppo_2_legno", suspension_days=suspensions),
            hired,
        )

    assert end((16, 44)) == date(2026, 4, 29)
    assert end((15, 45)) == date(2026, 2, 28)
    assert end((59,)) == date(2026, 2, 28)
    assert _base((16, 44)) == Decimal("1590.05")  # Full final band reaches the cap.
    assert _base((15, 45)) == Decimal(
        "1579.87"
    )  # Qualified, still on reduced contributions.
