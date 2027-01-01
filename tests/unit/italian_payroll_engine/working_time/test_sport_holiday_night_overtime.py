"""Art. 83 holiday and night overtime paid whatever the hours of the week.

Hand oracle, EUR 10 an hour (CCNL dello sport 12 January 2024, PDF p. 76):

- 2 holiday overtime hours after 24 hours of the week: 2 x 10 x 1.30 = 26;
- 2 night overtime hours after 24 hours of the week: 2 x 10 x 1.50 = 30;
- the same hours with the week's hours not stated pay the same.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("impianti-sportivi-sport")


def test_only_the_second_tier_has_a_weekly_threshold() -> None:
    """Art. 83: 15% on the overtime, 20% past the 48th hour of the week."""
    rules = load_ccnl("impianti-sportivi-sport").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    thresholds = {
        band.code: band.hour_threshold_per_week
        for band in rules.time_supplements.overtime_bands
    }
    assert thresholds == {
        "OT_DIURNO": None,
        "OT_DIURNO_OLTRE_48": 48,
        "OT_FESTIVO": None,
        "OT_NOTTURNO": None,
        "OT_NOTTURNO_TURNO": None,
        "OT_NOTTURNO_TURNO_OLTRE_48": 48,
    }


def test_the_night_bands_split_by_the_turnista_status() -> None:
    """The 50% outside regular shifts, the general rates within them."""
    rules = load_ccnl("impianti-sportivi-sport").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    night = {
        band.code: (band.shift_workers, band.rate.periods[0].value)
        for band in rules.time_supplements.overtime_bands
        if band.applies_to_kinds == ("night",)
    }
    assert night == {
        "OT_NOTTURNO": (False, Decimal("0.50")),
        "OT_NOTTURNO_TURNO": (True, Decimal("0.15")),
        "OT_NOTTURNO_TURNO_OLTRE_48": (True, Decimal("0.20")),
    }
