"""Documented mileage amounts are caller facts, not daily travel allowances."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.employment.builders import march_run


def test_refund_is_cash_but_not_taxable_outside_municipality() -> None:
    """EUR 30 refunded outside the comune leaves the taxable bases unchanged."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging="none",
        mileage_reimbursement=Decimal(30),
    )
    paid = march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO, event)
    without = march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO)
    refund = [i for i in paid.pay_items if isinstance(i, TravelAllowanceItem)]
    assert [(i.amount, i.taxable_amount) for i in refund] == [(Decimal(30), Decimal(0))]
    assert paid.period_gross - without.period_gross == Decimal(30)
    assert paid.tax_computation.ordinary_tax == without.tax_computation.ordinary_tax


def test_local_vehicle_refund_is_exempt_too() -> None:
    """Art. 51 c. 5 TUIR from 2025: EUR 30 of documented own-car cost is exempt."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=False,
        meals_lodging="none",
        mileage_reimbursement=Decimal(30),
    )
    paid = march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO, event)
    without = march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO)
    refund = [i for i in paid.pay_items if isinstance(i, TravelAllowanceItem)]
    assert [(i.taxable_amount, i.exempt_amount) for i in refund] == [
        (Decimal(0), Decimal(30))
    ]
    assert paid.tax_computation.ordinary_tax == without.tax_computation.ordinary_tax
    assert paid.progressives.inps_base == without.progressives.inps_base


@pytest.mark.parametrize("amount", [Decimal(0), Decimal(-1)])
def test_refund_must_be_positive(amount: Decimal) -> None:
    """Zero or negative approved costs cannot become a refund."""
    with pytest.raises(InvalidInputError):
        TravelAllowanceEvent(
            date(2026, 3, 10),
            1,
            outside_municipality=True,
            meals_lodging="none",
            mileage_reimbursement=amount,
        )


def test_refund_cannot_be_a_daily_allowance_too() -> None:
    """A refund of EUR 30 cannot be added twice as an allowance of EUR 30."""
    with pytest.raises(InvalidInputError):
        TravelAllowanceEvent(
            date(2026, 3, 10),
            1,
            outside_municipality=True,
            meals_lodging="none",
            daily_amount=Decimal(30),
            mileage_reimbursement=Decimal(30),
        )
