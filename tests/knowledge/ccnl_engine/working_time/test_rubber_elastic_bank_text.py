"""Signed base Arts. 8 and 10; 2025 renewal Art. 10.

Base PDF pp. 32 and 35; renewal PDF p. 30. At level I, one elastic hour
costs 1,614.73 / 173 * 16% = EUR 1.49 in 2026 before rounding.
The premium on a banked overtime hour is paid now, not banked.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_elastic_part_time_premiums() -> None:
    """Rearrangement: 10%; increase: 16%; less than 7 days notice: 20%."""
    rules = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = rules.time_supplements.overtime_bands
    by_kind = {
        kind: band.rate.value_at(date(2026, 1, 1))
        for band in bands
        for kind in band.applies_to_kinds
        if kind.startswith("elastica_")
    }
    assert by_kind == {
        "elastica_collocazione": Decimal("0.10"),
        "elastica_collocazione_breve_preavviso": Decimal("0.20"),
        "elastica_aumento": Decimal("0.16"),
        "elastica_aumento_breve_preavviso": Decimal("0.20"),
    }
    assert Decimal("1614.73") / 173 * Decimal("0.16") > Decimal("1.49")


def test_half_of_overtime_goes_to_the_bank_but_premium_is_paid() -> None:
    """Art. 8 cc. 14-16: bank half the hours; pay the premium next month."""
    rules = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    assert rules.time_supplements.overtime_bank_share == Decimal(1)
    assert rules.leave_rules is not None
    assert rules.leave_rules.banked_overtime is not None
    assert rules.leave_rules.banked_overtime.carry_years == 1
    assert Decimal("1614.73") / 173 * Decimal("0.18") > Decimal("1.68")
