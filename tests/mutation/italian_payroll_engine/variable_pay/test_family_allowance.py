"""Family cash allowance is caller stated, positive and outside salary bases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def test_family_allowance_does_not_change_other_pay() -> None:
    """EUR 40 raises cash by EUR 40 without changing any taxable base."""
    ordinary = commercio_run()
    awarded = commercio_run(
        BonusEvent(date(2026, 3, 10), Decimal(40), kind="family_allowance")
    )
    assert awarded.paid_gross - ordinary.paid_gross == Decimal(40)
    assert awarded.progressives.inps_base == ordinary.progressives.inps_base
    assert awarded.progressives.taxable == ordinary.progressives.taxable
    assert awarded.progressives.tfr_accrued == ordinary.progressives.tfr_accrued
    assert awarded.period_net - ordinary.period_net == Decimal(40)


def test_negative_allowance_is_not_a_deduction() -> None:
    """A caller cannot make an awarded allowance reverse a payment."""
    with pytest.raises(InvalidInputError):
        BonusEvent(date(2026, 3, 10), Decimal(-1), kind="family_allowance")
