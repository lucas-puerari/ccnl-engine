"""Directly validate lost TFR remuneration supplied with period facts."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.facts.inputs import PeriodFacts


@pytest.mark.parametrize(
    "wrong",
    ["1", object(), [], 1.5, True, Decimal("NaN"), datetime(2026, 1, 1, tzinfo=UTC)],
)
def test_lost_pay_rejects_non_decimal(wrong: object) -> None:
    """The lost pay is a finite Decimal, not a coerced float or boolean."""
    with pytest.raises(
        InvalidInputError, match=r"PeriodFacts\.solidarity_lost_tfr_pay"
    ):
        PeriodFacts(solidarity_lost_tfr_pay=cast("Decimal", wrong))


def test_lost_pay_defaults_to_absent() -> None:
    """None means no solidarity pay to accrue this month."""
    assert PeriodFacts().solidarity_lost_tfr_pay is None
    assert PeriodFacts(
        solidarity_lost_tfr_pay=Decimal("12.50")
    ).solidarity_lost_tfr_pay == Decimal("12.50")
