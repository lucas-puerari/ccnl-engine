"""Logistica arts. 16, 62 and 79: the trasferta (pp. 40, 86-87, 96).

Art. 62 c. 3, from 1.1.2025: in Italy 23.80 from 6 to 12 hours, 35.02 from
12 to 18, 43.16 from 18 to 24; abroad 31.94, 45.05 and 62.49.  C. 8: no
trasferta "qualora la durata del servizio non superi nel complesso le sei
ore continuative", so six hours exactly pay nothing.  C. 7: the part above
the IRPEF exemption counts "esclusivamente nel T.F.R.".  Art. 16 c. 1: 0.93
of night allowance for each trasferta of 18 to 24 hours.

Section two, art. 79 c. 1 d) and c. 2 with art. 73 c. 5: 50% of the daily
retribuzione di fatto, the monthly pay over 26, for a mission of more than
12 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_BOTH = pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
_DAY = date(2026, 6, 1)


def _travel(ccnl: str) -> CcnlTravelAllowance:
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.travel_allowance is not None
    return work.travel_allowance


def _pay(ccnl: str, hours: str) -> tuple[Decimal, Decimal] | None:
    band = _travel(ccnl).band_of(Decimal(hours))
    if band is None:
        return None
    assert band.italy is not None
    assert band.abroad is not None
    return band.italy.value_at(_DAY), band.abroad.value_at(_DAY)


@_BOTH
@pytest.mark.parametrize(
    ("hours", "italy", "abroad"),
    [
        ("6", None, None),
        ("6.5", "23.80", "31.94"),
        ("12", "35.02", "45.05"),
        ("17.5", "35.02", "45.05"),
        ("18", "43.16", "62.49"),
        ("24", "43.16", "62.49"),
    ],
)
def test_the_trasferta_of_art_62(
    ccnl: str, hours: str, italy: str | None, abroad: str | None
) -> None:
    """C. 3 and 8: three bands from above six hours, in Italy and abroad."""
    expected = None if italy is None else (Decimal(italy), Decimal(abroad or 0))
    assert _pay(ccnl, hours) == expected


@_BOTH
def test_the_part_above_the_exemption_enters_the_tfr(ccnl: str) -> None:
    """C. 7: 'computabili esclusivamente nel T.F.R.'."""
    assert str(_travel(ccnl).tfr_base) == "above_exempt"


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_night_allowance_of_the_travelling_staff() -> None:
    """Art. 16 c. 1: 0.93 for each trasferta of 18 hours or more."""
    travel = _travel(_TRAVEL)
    assert travel.night_allowance is not None
    assert travel.night_allowance.value_at(_DAY) == Decimal("0.93")
    assert travel.night_from_hours == Decimal(18)


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_mission_of_section_two() -> None:
    """Art. 79 with art. 73 c. 5: half the daily pay over 26, past 12 hours."""
    legacy = _travel(_STAFF).legacy_section
    assert legacy is not None
    share = legacy.daily_share
    assert share is not None
    assert (share.rate, share.divisor, share.partial_from_hours) == (
        Decimal("0.5"),
        Decimal(26),
        Decimal(12),
    )
