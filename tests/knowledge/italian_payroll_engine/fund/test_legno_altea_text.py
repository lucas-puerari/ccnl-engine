"""Legno arredamento, art. 57 bis (renewal of 2026, PDF p. 39): the ALTEA fund.

"15 euro per 12 mensilità" from 2018 and 18 from 2027, paid by the firm for the
workers enrolled, with the 10% solidarity contribution of the law.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")


@pytest.mark.parametrize(
    ("when", "enrolled", "paid"),
    [
        pytest.param((2026, 12), True, ["1.50", "15.00"], id="2026"),
        pytest.param((2027, 1), True, ["1.80", "18.00"], id="2027"),
        pytest.param((2027, 1), False, [], id="not-enrolled"),
    ],
)
def test_the_contribution_of_the_firm(
    when: tuple[int, int], enrolled: bool, paid: list[str]
) -> None:
    """15.00 and 1.50, then 18.00 and 1.80: nothing from the worker."""
    funds = frozenset({"altea"}) if enrolled else frozenset()
    result = month("AS1", when, employment={"fund_opt_ins": funds})

    found = [i.amount for i in result.pay_items if i.item_id.startswith("altea_")]
    assert sorted(found) == [Decimal(i) for i in paid]
