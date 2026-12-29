"""University AOU art. 64 cc. 1-3, 6-7 (2008), pp. 48-49.

The position band is assigned by the AOU using the SSN equivalence table.
Its difference above university salary is financed by the local equalisation
allowance, not a euro amount in the national table. Previously acquired
personal benefits persist until any subsequent absorption. The caller states
both actual monthly amounts: the illustrative EUR 100 difference and EUR 20
non-absorbed protected balance are facts, not rates from the agreement.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("universita-aran")


def test_agency_performance_amount_set_by_supplementary_bargaining() -> None:
    """2024 art. 106(4), p. 127: the agency worker shares accessory pay.

    The supplementary agreement determines the amount. An illustrative
    EUR 75 awarded for March is paid in full as the caller's bonus event.
    """
    result = march_run(
        "universita-aran",
        "COLLABORATORE",
        WorkerCategory.IMPIEGATO,
        BonusEvent(date(2026, 3, 10), Decimal("75.00")),
    )
    ordinary = march_run("universita-aran", "COLLABORATORE", WorkerCategory.IMPIEGATO)
    assert result.period_gross - ordinary.period_gross == Decimal("75.00")


def test_aou_local_band_difference_and_retained_personal_pay() -> None:
    """Art. 64(3), p. 49: university base plus the AOU-funded difference.

    Art. 64(6-7), p. 49: a preserved personal amount remains payable
    unless the caller reports that it has been absorbed.
    """
    result = march_run(
        "universita-aran",
        "COLLABORATORE",
        WorkerCategory.IMPIEGATO,
        elements=(
            IndividualElement(
                "aou_equalisation", Decimal("100.00"), extra_months=False
            ),
            IndividualElement(
                "aou_retained_personal",
                Decimal("20.00"),
                absorbable=False,
                as_of=date(2008, 10, 16),
                extra_months=False,
            ),
        ),
    )
    assert [
        item.amount for item in result.pay_items if "aou_equalisation" in item.item_id
    ] == [Decimal("100.00")]
    assert [
        item.amount
        for item in result.pay_items
        if "aou_retained_personal" in item.item_id
    ] == [Decimal("20.00")]
