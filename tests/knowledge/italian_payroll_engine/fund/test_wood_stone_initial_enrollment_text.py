"""Art. 18 p. 18: the original fixed term decides fund eligibility."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


def _fund_amount(first_end: date, enrolled: bool) -> Decimal:
    """Use the employer-stated first end despite a later December extension.

    Returns:
        The fund contribution or alternative wage element in euros.
    """
    result = commercio_run(
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=3,
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 12, 31)),
        employer=EmployerProfile(
            headcount=Headcount(10),
            contractual_funds=frozenset({"sanarti"}) if enrolled else frozenset(),
        ),
        contract_type=FixedTerm(
            term_ends_on=date(2026, 12, 31), first_term_ends_on=first_end
        ),
    )
    return sum(
        (
            item.amount
            for item in result.pay_items
            if ("sanarti" in item.item_id and item.item_id.endswith("_er"))
            or "sanarti_element" in item.item_id
        ),
        Decimal(0),
    )


def test_original_twelve_month_term_qualifies_but_extension_does_not() -> None:
    """Twelve original months cost EUR 10.42; omission owes EUR 25 gross."""
    short = date(2026, 11, 30)
    twelve = date(2026, 12, 31)
    assert _fund_amount(short, True) == Decimal(0)
    assert _fund_amount(short, False) == Decimal(0)
    assert _fund_amount(twelve, True) == Decimal("10.42")
    assert _fund_amount(twelve, False) == Decimal("25.00")
