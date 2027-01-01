"""Turismo Confesercenti: seniority and overtime of each comparto.

CNEL 246905 (sha256 38061d11d7b5e582597082787cde42e0f7d4d0878a80a68cb140cea033cbd180):
six increments at the same amounts by level, level 4 33.05 EUR (art. 164,
p. 120).  The stabilimenti balneari (art. 364, p. 237), paid with the
pubblici esercizi, and the ristorazione collettiva (art. 320, p. 213)
mature them every four years from 2018; the agenzie di viaggio every three
(art. 407, p. 263), eight for the staff in service on 30 April 1990 (art.
408).  Art. 394 (pp. 257-258): the agenzie pay festivo overtime 40% and
night overtime 50%, art. 395 the ordinary festivo 40%; the other comparti
30% and 60%, plus the 20% of the ordinary festivo on a holiday.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.models import WorkKind
from italian_payroll_engine.working_time.subsector.rules import with_subsector

pytestmark = pytest.mark.census("turismo-confesercenti")


_CCNL = load_ccnl("turismo-confesercenti")


def _rates(subsector: str | None) -> dict[str, Decimal]:
    ccnl, unknown = with_subsector(_CCNL, subsector, None, level_code="4")
    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    found: dict[str, Decimal] = {}
    for band in supplements.overtime_bands:
        value = band.rate.periods[-1].value
        assert value is not None
        for kind in band.applies_to_kinds:
            assert kind not in found, band.code
            found[kind] = value
    for supplement in supplements.supplement_bands:
        if supplement.work == "holiday":
            value = supplement.rate.periods[-1].value
            assert value is not None
            found["ordinary_holiday"] = value
    return found


@pytest.mark.parametrize(
    ("subsector", "holiday", "night", "both", "rest", "ordinary"),
    [
        (None, "0.50", "0.60", "0.80", "0.30", "0.20"),
        ("pubblici_esercizi", "0.50", "0.60", "0.80", "0.30", "0.20"),
        ("agenzie_viaggio", "0.40", "0.50", "0.50", "0.40", "0.40"),
    ],
)
def test_the_agenzie_bands_replace_the_general_ones(
    subsector: str | None,
    holiday: str,
    night: str,
    both: str,
    rest: str,
    ordinary: str,
) -> None:
    """One rate a kind: the agenzie bands take the place of the general ones."""
    assert _rates(subsector) == {
        WorkKind.WEEKDAY: Decimal("0.30"),
        WorkKind.HOLIDAY: Decimal(holiday),
        WorkKind.NIGHT: Decimal(night),
        WorkKind.NIGHT_HOLIDAY: Decimal(both),
        WorkKind.REST_DAY: Decimal(rest),
        "ordinary_holiday": Decimal(ordinary),
    }
