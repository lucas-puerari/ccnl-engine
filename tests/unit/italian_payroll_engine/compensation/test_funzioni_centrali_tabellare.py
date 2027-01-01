"""The tabellare of CCNL Funzioni Centrali 2025-2027 from the ARAN text.

CCNL of 6 August 2026, Tabella 3 "Nuova retribuzione tabellare annua",
"Valori in Euro per 12 mensilità a cui aggiungere la 13^ mensilità" (ARAN,
sha256 1a8142a37a08f1ed6558b4cd0b05f35fb9638ac14ef2a8ccc98c3b494824033e),
read again on 14 October 2026: the monthly tabellare of each area is the
annual amount over 12, from 1 January 2025, 2026 and 2027.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_CCNL = load_ccnl("funzioni-centrali-aran")
_YEARS = (2025, 2026, 2027)
#: Area, annual tabellare from 1 January 2025, 2026 and 2027, as printed.
_TABLE = (
    ("ELEVATE_PROFESSIONALITA", ("35571.69", "36508.89", "37286.49")),
    ("FUNZIONARI", ("26049.53", "26735.93", "27304.73")),
    ("ASSISTENTI", ("21449.57", "22014.77", "22482.77")),
    ("OPERATORI", ("20384.04", "20921.64", "21366.84")),
)
_AGENCY_TABLE = (
    ("PII4S", ("44287.08", "45454.08", "46421.16")),
    ("PII4", ("41275.37", "42362.93", "43264.25")),
    ("PII3", ("36772.48", "37741.48", "38544.40")),
    ("PII2", ("32293.61", "33144.53", "33849.65")),
    ("PII1", ("28295.76", "29041.32", "29659.20")),
    ("ISPETTORE_SPECIALISTA", ("32582.24", "33268.64", "33837.44")),
)
_AREA_INCREASES = (
    ("ELEVATE_PROFESSIONALITA", "34634.49", ("78.10", "156.20", "221.00")),
    ("FUNZIONARI", "25363.13", ("57.20", "114.40", "161.80")),
    ("ASSISTENTI", "20884.37", ("47.10", "94.20", "133.20")),
    ("OPERATORI", "19847.64", ("44.70", "89.50", "126.60")),
)
_AGENCY_INCREASES = (
    ("PII4S", "43120.20", ("97.24", "194.49", "275.08")),
    ("PII4", "40187.81", ("90.63", "181.26", "256.37")),
    ("PII3", "35803.60", ("80.74", "161.49", "228.40")),
    ("PII2", "31442.69", ("70.91", "141.82", "200.58")),
    ("PII1", "27550.20", ("62.13", "124.26", "175.75")),
    ("ISPETTORE_SPECIALISTA", "31895.84", ("57.20", "114.40", "161.80")),
)


def _monthly(annual: str) -> Decimal:
    """Convert the source's annual units without intermediate rounding.

    Returns:
        The unrounded monthly salary.
    """
    return Decimal(annual) / 12


@pytest.mark.census("funzioni-centrali-aran")
@pytest.mark.parametrize(("area", "annual"), _TABLE)
def test_monthly_tabellare_is_the_annual_over_twelve(
    area: str, annual: tuple[str, ...]
) -> None:
    """From 1 January of each year, and the year before on 31 December."""
    salary = _CCNL.level_by_code(area).base_salary
    monthly = [
        _monthly(a).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) for a in annual
    ]

    for year, amount in zip(_YEARS, monthly, strict=True):
        assert salary.value_at(date(year, 1, 1)) == amount
    for year, previous in zip(_YEARS[1:], monthly, strict=False):
        assert salary.value_at(date(year - 1, 12, 31)) == previous


@pytest.mark.census("funzioni-centrali-aran")
@pytest.mark.parametrize(
    ("area", "annual"), _AGENCY_TABLE, ids=[r[0] for r in _AGENCY_TABLE]
)
def test_agency_monthly_tabellare_is_the_annual_over_twelve(
    area: str, annual: tuple[str, ...]
) -> None:
    """c246097 art. 35(2) p. 53, table 4 p. 67: PII 4 super 45454.08 / 12 = 3787.84."""
    test_monthly_tabellare_is_the_annual_over_twelve(area, annual)


@pytest.mark.census("funzioni-centrali-aran")
@pytest.mark.parametrize(
    ("area", "annual_2024", "increases"),
    _AREA_INCREASES + _AGENCY_INCREASES,
    ids=[r[0] for r in _AREA_INCREASES + _AGENCY_INCREASES],
)
def test_tabellare_includes_cumulative_monthly_increases(
    area: str, annual_2024: str, increases: tuple[str, ...]
) -> None:
    """c246097 art. 35(1), tables 1 and 2 pp. 53, 64, 65; c209278 pp. 55, 58.

    January 2026 Assistenti: 20884.37 / 12 + 94.20 = 1834.56.
    PII 3: 35803.60 / 12 + 161.49 = 3145.12 (round only at the end).
    The inspector takes the former C3 baseline under c224109 art. 5(4) p. 7.
    """
    salary = _CCNL.level_by_code(area).base_salary
    for year, increase in zip(_YEARS, increases, strict=True):
        monthly = (_monthly(annual_2024) + Decimal(increase)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        assert salary.value_at(date(year, 1, 1)) == monthly
