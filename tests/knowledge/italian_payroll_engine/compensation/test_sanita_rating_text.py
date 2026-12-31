"""Sanità 2016-2018 Art. 82 cc. 1-3, PDF p. 93: the top-rating floor."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.sanita_cases import run

pytestmark = pytest.mark.census("sanita-aran")


@pytest.mark.parametrize(
    ("local", "amount", "gross"),
    [(80, "450", "2748.21"), (180, "480", "2778.21")],
    ids=["national-floor", "higher-local-award"],
)
def test_top_rating_uplift_uses_the_positive_rating_mean(
    local: int, amount: str, gross: str
) -> None:
    """EUR 300 ordinary award plus max(30% x 500, EUR 80 or EUR 180)."""
    day = date(2026, 3, 10)
    ordinary = run(3, BonusEvent(day, Decimal(300)))
    selected = run(
        3,
        BonusEvent(
            day,
            Decimal(300),
            positive_rating_mean=Decimal(500),
            local_rating_premium=Decimal(local),
        ),
    )

    assert gross_before_public_tfr(ordinary) == Decimal("2598.21")
    assert paid(selected, "_evt0") == Decimal(amount)
    assert gross_before_public_tfr(selected) == Decimal(gross)
    (decision,) = (
        d for d in selected.decisions if d.reason_code == "contractual_rating_premium"
    )
    assert decision.amount == Decimal(amount) - 300
