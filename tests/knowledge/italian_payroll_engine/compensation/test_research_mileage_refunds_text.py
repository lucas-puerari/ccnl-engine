"""Research mileage, CCNL 1996 Art. 47 cc. 4-5 collection p. 81."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("enti-ricerca-aran")


@pytest.mark.parametrize(
    ("kind", "outside", "taxable"),
    [("inspection", False, "42"), ("remote_shift", True, "0")],
)
def test_employer_stated_km_refund(kind: str, outside: bool, taxable: str) -> None:
    """Art. 47 cc. 4-5 p. 81: employer confirms EUR 42 for 70 km; no rate is inferred.

    Art. 51 c. 5 TUIR: private vehicle refund inside the municipality is
    taxable EUR 42, documented outside-municipality cost is exempt EUR 42.
    """
    trip = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=outside,
        meals_lodging="none",
        distance_km=Decimal(70),
        mileage_reimbursement=Decimal(42),
    )
    result = march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO, trip)
    refund = [
        item for item in result.pay_items if isinstance(item, TravelAllowanceItem)
    ]
    assert [
        (item.amount, item.taxable_amount, item.exempt_amount) for item in refund
    ] == [(Decimal(42), Decimal(taxable), Decimal(42) - Decimal(taxable))], kind
    assert result.period_gross >= Decimal(42)


def test_no_invented_mileage_rate() -> None:
    """Art. 47 cc. 4-5 p. 81: distance alone cannot set an employer rate."""
    trip = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging="none",
        distance_km=Decimal(70),
        tfr_base="none",
    )
    with pytest.raises(MissingRuleError):
        march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO, trip)
