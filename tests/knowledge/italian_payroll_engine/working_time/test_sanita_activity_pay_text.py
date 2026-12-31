"""Fixed activity rates: 2022–2024 Art. 32 c. 2 and 2019–2021 Art. 66 c. 17."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SeparateWorkEvent, SeparateWorkKind
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.sanita_cases import run

pytestmark = pytest.mark.census("sanita-aran")


@pytest.mark.parametrize(
    ("activity", "amount"),
    [
        (SeparateWorkKind.ADDITIONAL_SERVICE, "150.00"),
        (SeparateWorkKind.TEACHING_OUTSIDE_HOURS, "77.46"),
        (SeparateWorkKind.TEACHING_INSIDE_HOURS, "15.49"),
    ],
    ids=["additional-service", "teaching-outside", "teaching-inside"],
)
def test_three_approved_activity_hours(activity: SeparateWorkKind, amount: str) -> None:
    """PDF pp. 49 and 96: three hours at 50, 25.82, or 20% of 25.82."""
    event = SeparateWorkEvent(date(2026, 3, 2), Decimal(3), activity)

    assert paid(run(3, event), f"_evt0_{activity}") == Decimal(amount)
