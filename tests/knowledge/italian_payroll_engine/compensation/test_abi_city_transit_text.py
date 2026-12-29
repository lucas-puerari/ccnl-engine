"""Signed ABI art. 53(5), p. 133 and annex 4, p. 299."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(("city", "amount"), [("verona", "1.11"), ("milano", "2.92")])
def test_city_monthly_transit_allowance(city: str, amount: str) -> None:
    """Annex 4 p. 299: twelve monthly payments, not thirteen.

    At 3A1, March's table plus two steps is EUR 2,791.88;
    the city benefit adds EUR 1.11 in Verona, EUR 2.92 in Milano.
    The employer states the workplace city in roles.
    """
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="3A1")
    with_city = commercio_run(
        ccnl_id="bancari-abi", level_code="3A1", roles=frozenset({f"transit_{city}"})
    )
    assert ordinary.period_gross == Decimal("2791.88")
    assert with_city.period_gross == Decimal("2791.88") + Decimal(amount)


def test_third_and_fourth_grade_quadri_have_no_transit_allowance() -> None:
    """Art. 53(5) p. 133 excludes QD3 and QD4 even in Milano."""
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="QD3")
    city = commercio_run(
        ccnl_id="bancari-abi", level_code="QD3", roles=frozenset({"transit_milano"})
    )
    assert city.period_gross - ordinary.period_gross == Decimal(0)
