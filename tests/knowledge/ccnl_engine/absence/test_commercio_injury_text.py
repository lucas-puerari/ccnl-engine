"""Commercio Confcommercio art. 193, injury in the 2026 text (PDF p. 211).

The employer tops the INAIL indemnity up to 60% of the net daily pay for
the three days of carenza, 90% for days 5 to 20 and 100% from day 21; for
apprentices points 2) and 3) are 80% and 90%.  The bands run from the day
after the injury: offsets 4 and 20.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

_WORK = load_ccnl("commercio-confcommercio").work_rules
_ABSENCE = None if _WORK is None else _WORK.insured_absence
_INJURY = None if _ABSENCE is None else _ABSENCE.injury


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("apprentice", "expected"),
    [
        (False, [(4, Decimal("0.90")), (20, Decimal(1))]),
        (True, [(4, Decimal("0.80")), (20, Decimal("0.90"))]),
    ],
)
def test_the_measures_of_art_193(
    *, apprentice: bool, expected: list[tuple[int, Decimal]]
) -> None:
    """60% carenza, then 90% and 100%, or 80% and 90% for an apprentice."""
    assert _INJURY is not None
    rules = _INJURY.for_worker(apprentice=apprentice)

    assert rules.carenza_rate == Decimal("0.60")
    assert [(b.day_from, b.rate) for b in rules.integration_bands] == expected
    assert rules.net_basis is True
