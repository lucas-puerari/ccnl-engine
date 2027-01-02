"""Funzioni centrali: the stipendi tabellari of the CCNL 2025-2027.

Art. 35 and Tables 1-4 (PDF pp. 62-65): the monthly increases for 13 months
(Tables 1 and 2, to the areas and to the Professionisti and Ispettori of
ENAC, ANSFISA and ANSV) and the new annual pay on 12 months (Tables 3 and
4).  The 2024 annual pay they start from is that of the CCNL 2022-2024,
Tables 3 and 5 (e.g. Funzionari 25,363.13, PII 1 27,550.20).  The month is a
twelfth of the annual pay: Funzionari 26,735.93 / 12 = 2,227.99 in 2026,
which is also 25,363.13 / 12 + 114.40.

The tax tables of the public administration start in 2026, so the amounts of
2025 are not run.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("funzioni-centrali-aran")

# Level: annual 2024, increase from 2026, annual 2026, from 2027 the same two.
_AREAS = {
    "ELEVATE_PROFESSIONALITA": "34634.49 156.20 36508.89 221.00 37286.49",
    "FUNZIONARI": "25363.13 114.40 26735.93 161.80 27304.73",
    "ASSISTENTI": "20884.37 94.20 22014.77 133.20 22482.77",
    "OPERATORI": "19847.64 89.50 20921.64 126.60 21366.84",
}
_AGENCIES = {
    "PII4S": "43120.20 194.49 45454.08 275.08 46421.16",
    "PII4": "40187.81 181.26 42362.93 256.37 43264.25",
    "PII3": "35803.60 161.49 37741.48 228.40 38544.40",
    "PII2": "31442.69 141.82 33144.53 200.58 33849.65",
    "PII1": "27550.20 124.26 29041.32 175.75 29659.20",
    "ISPETTORE_SPECIALISTA": "31895.84 114.40 33268.64 161.80 33837.44",
}


def _base(level: str, year: int) -> Decimal:
    # The Professionisti and Ispettori exist only in ENAC, ANSFISA and ANSV.
    employer = EmployerProfile(
        headcount=Headcount(100),
        subsector="enac_ansfisa_ansv" if level in _AGENCIES else None,
    )
    result = regular_period(
        ccnl_id="funzioni-centrali-aran",
        level_code=level,
        year=year,
        month=3,
        employer=employer,
    )
    (item,) = [i for i in result.pay_items if i.kind == "base_salary_earning"]
    return item.amount


def _month(annual: Decimal) -> Decimal:
    return (annual / 12).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@pytest.mark.parametrize("level", [*_AREAS, *_AGENCIES])
@pytest.mark.parametrize("year", [2026, 2027])
def test_the_month_is_a_twelfth_of_the_annual_table(level: str, year: int) -> None:
    """Art. 35 c. 2, Tables 3 and 4."""
    row = (_AREAS | _AGENCIES)[level].split()
    assert _base(level, year) == _month(Decimal(row[2 if year == 2026 else 4]))


@pytest.mark.parametrize("level", [*_AREAS, *_AGENCIES])
@pytest.mark.parametrize("year", [2026, 2027])
def test_the_increase_is_added_to_the_pay_of_2024(level: str, year: int) -> None:
    """Art. 35 c. 1, Tables 1 and 2: the monthly increase on the 2024 pay."""
    row = (_AREAS | _AGENCIES)[level].split()
    before, increase = Decimal(row[0]), Decimal(row[1 if year == 2026 else 3])
    assert _base(level, year) == _month(before + 12 * increase)
