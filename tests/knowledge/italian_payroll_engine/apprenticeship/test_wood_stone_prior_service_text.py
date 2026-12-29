"""2018 Art. 56(5),(7), PDF pp. 5-6: earlier service and suspensions.

Wood D March 2026 base EUR 1,639.71: 70% = EUR 1,147.80;
75% = EUR 1,229.78. Credited months include documented prior service
in the same duties, with no more than twelve months between employers.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _base(contract: Apprentice) -> Decimal:
    run = march_run(
        "legno-lapidei-artigianato-confartigianato",
        "D",
        WorkerCategory.OPERAIO,
        contract=contract,
    )
    return sum(
        (
            item.amount
            for item in run.pay_items
            if item.item_id.startswith("base_salary")
        ),
        Decimal(0),
    )


def test_documented_prior_service_starts_in_credited_semester() -> None:
    """Twelve earlier months already earned: 75%, not first-year 70%."""
    first = Apprentice(0, track="gruppo_2_legno")
    credited = Apprentice(12, track="gruppo_2_legno")
    assert _base(first) == Decimal("1147.80")
    assert _base(credited) == Decimal("1229.78")


def test_suspension_months_remain_useful_for_pay_progression() -> None:
    """Art. 56(7): sixty suspended days must not delay the 75% step."""
    suspended = Apprentice(
        11,
        track="gruppo_2_legno",
        months_as_of=date(2026, 2, 1),
        suspension_days=(60,),
    )
    assert _base(suspended) == Decimal("1229.78")
