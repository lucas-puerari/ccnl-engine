"""Hand oracle: the premiums of the Vigilanza ASSIV servizi fiduciari, level D.

Sezione Servizi Fiduciari of the CCNL 2013-2015 (ANIVP copy, PDF p. 107),
art. 11: weekday overtime 25% up to the 48th weekly hour and 30% after,
Sunday or holiday work 40% by day and 50% at night.  The agreement of 16
February 2024 (PDF p. 3) replaces the Sunday rows: 25/30% from 1 January
2024, 20/25% from 1 July 2024, 15/20% from 1 January 2025.

March 2026, level D: 1262.86 (from 1 December 2025) over 173 (art. 10) =
7.29977 an hour.  8 h x 15% = 8.76; 8 h x 20% = 11.68; 8 h x 40% = 23.36;
8 h x 50% = 29.20.  Overtime of 2 h after 47 worked hours: one hour at 25%
and one at 30%, multiplier 1 + (0.25 + 0.30) / 2 = 1.275, 2 x 7.29977 x
1.275 = 18.61.

Ognissanti 2026 falls on a Sunday, the rest day (art. 18): November 2026,
level D 1281.43 (from 1 April 2026); 1281.43 / 26 = 49.29 on a six-day week
or when the week is not stated, 1281.43 / 22 = 58.25 on a five-day week
(art. 10).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.coverage.basis.models import CapabilityBasisKind
from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("vigilanza-privata-assiv-sf")


_SLUG = "vigilanza-privata-assiv-sf"


@pytest.mark.parametrize(
    ("code", "day", "rate"),
    [
        ("SF_DOMENICALE_DIURNO", date(2023, 12, 31), "0.40"),
        ("SF_DOMENICALE_DIURNO", date(2024, 1, 1), "0.25"),
        ("SF_DOMENICALE_DIURNO", date(2024, 7, 1), "0.20"),
        ("SF_DOMENICALE_DIURNO", date(2025, 1, 1), "0.15"),
        ("SF_DOMENICALE_NOTTURNO", date(2023, 12, 31), "0.50"),
        ("SF_DOMENICALE_NOTTURNO", date(2024, 1, 1), "0.30"),
        ("SF_DOMENICALE_NOTTURNO", date(2024, 7, 1), "0.25"),
        ("SF_DOMENICALE_NOTTURNO", date(2025, 1, 1), "0.20"),
    ],
)
def test_the_sunday_rates_of_the_2024_agreement(
    code: str, day: date, rate: str
) -> None:
    """The 2013 rates until 2023, then the three steps of 16 February 2024."""
    rules = load_ccnl(_SLUG).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    (band,) = (b for b in rules.time_supplements.supplement_bands if b.code == code)

    assert band.rate.value_at(day) == Decimal(rate)


def test_no_premium_for_ordinary_night_and_shift_hours() -> None:
    """Art. 11 pays night hours only as overtime or on Sundays and holidays."""
    rules = load_ccnl(_SLUG).work_rules
    assert rules is not None

    assert {
        feature: rules.capability_basis[feature].kind
        for feature in ("night_work", "shift_work")
    } == dict.fromkeys(("night_work", "shift_work"), CapabilityBasisKind.NONE_IN_CCNL)
