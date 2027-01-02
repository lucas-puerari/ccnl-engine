"""ANASTE Art. 70(2): monthly nurse allowance offsets individual excess."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.individual.allowance.rules import (
    _offset_allowance,
)
from italian_payroll_engine.compensation.models import Allowance

pytestmark = pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")


def test_offset_outside_allowance_validity_keeps_original_series() -> None:
    """Before the EUR 155 allowance starts, no offset creates a payment."""
    allowance = Allowance(
        code="nurse",
        description="Nurse allowance",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2023, 1, 1), valid_until=None, value=Decimal(155)
                ),
            )
        ),
    )
    assert _offset_allowance(allowance, Decimal(60), date(2022, 12, 1)) is allowance
