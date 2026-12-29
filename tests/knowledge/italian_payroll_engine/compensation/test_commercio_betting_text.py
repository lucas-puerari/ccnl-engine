"""Commercio, agenzie di scommesse: protocol 2, arts. 1 and 8 (2026 text).

Art. 1 (PDF p. 511) places the betting profiles on the general levels 1 to
5 (responsabile di area and quotisti 1°, responsabile di agenzia 2°, ...,
addetto scommesse 5°).  Art. 8 (PDF p. 513): to a worker resting on a day
other than Sunday "la sola maggiorazione del 20%" for each ordinary hour
worked on a Sunday, in place of the 30% of art. 156.  An employer stating
no sub-sector keeps the 30%; the motorway fuel stations keep their 10%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_CCNL = load_ccnl("commercio-confcommercio")
_DAY = date(2026, 6, 7)


def _sunday(subsector: str | None) -> dict[str, Decimal | None]:
    ccnl, unknown = with_subsector(_CCNL, subsector, None, level_code="5")
    assert not unknown
    work = ccnl.work_rules
    assert work is not None
    assert work.time_supplements is not None
    return {
        band.code: band.rate.value_at(_DAY)
        for band in work.time_supplements.supplement_bands
        if band.work.value == "sunday"
    }


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("subsector", "code", "rate"),
    [
        ("agenzie_scommesse", "TDS_DOMENICA_20", "0.20"),
        (None, "TDS_DOMENICA", "0.30"),
    ],
    ids=["agenzie_scommesse-0.20", "None-0.30"],
)
def test_the_ordinary_sunday_work_of_art_8(
    subsector: str | None, code: str, rate: str
) -> None:
    """One Sunday band: 20% for the betting agencies."""
    assert _sunday(subsector) == {code: Decimal(rate)}


@pytest.mark.census("commercio-confcommercio")
def test_the_betting_profiles_are_on_the_levels_of_the_ccnl() -> None:
    """Art. 1: levels 1 to 5 of the general classification, no level of its own."""
    codes = [level.code for level in _CCNL.levels]

    assert {"1", "2", "3", "4", "5"} <= set(codes)
    assert not any("scommess" in code.lower() for code in codes)
