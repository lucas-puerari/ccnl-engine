"""Family cash allowance is caller stated, positive and outside salary bases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import BonusEvent


def test_negative_allowance_is_not_a_deduction() -> None:
    """A caller cannot make an awarded allowance reverse a payment."""
    with pytest.raises(InvalidInputError):
        BonusEvent(date(2026, 3, 10), Decimal(-1), kind="family_allowance")
