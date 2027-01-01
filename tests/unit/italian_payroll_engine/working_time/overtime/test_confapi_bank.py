"""Immediate bank premium: two hours at EUR 10 pay EUR 24 ordinary, EUR 2 banked.

Art. 29 p. 102: banked overtime pays half the 20% weekday premium,
not the ordinary hour; residual rest credit and its later payout are separate.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import OvertimeEvent


def test_bank_election_is_boolean() -> None:
    """A string election cannot silently turn EUR 24 into EUR 2."""
    with pytest.raises(InvalidInputError, match="banked"):
        OvertimeEvent(date(2026, 3, 10), Decimal(2), Decimal(10), banked="yes")  # type: ignore[arg-type]
