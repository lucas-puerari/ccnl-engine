"""Private pharmacies, the passage of a pharmacist to area Q3: art. 3, PDF p. 8.

CCNL of 7 September 2021: "Appartiene a tale area il farmacista Collaboratore dopo 24
mesi di servizio nella qualifica", with the indennità speciale quadri of 100.00
(Tabella C, p. 59), 130.00 from 12 years.  An apprentice stays at level 1 (Allegato
II, M, p. 39).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    RURAL,
    URBAN,
    both,
    pharmacist,
    pharmacy_run,
)

_URBAN = pytest.mark.census(URBAN)
_RURAL = pytest.mark.census(RURAL)


@pytest.mark.parametrize(
    ("ccnl", "hired", "month", "gross"),
    [
        pytest.param(URBAN, date(2024, 2, 1), 1, "1969.97", marks=_URBAN),
        pytest.param(URBAN, date(2024, 2, 1), 2, "2095.27", marks=_URBAN),
        pytest.param(RURAL, date(2024, 2, 1), 1, "1912.80", marks=_RURAL),
        pytest.param(RURAL, date(2024, 2, 1), 2, "2038.10", marks=_RURAL),
        pytest.param(URBAN, date(2012, 1, 1), 1, "2277.07", marks=_URBAN),
        pytest.param(RURAL, date(2012, 1, 1), 1, "2219.90", marks=_RURAL),
    ],
    ids=[
        f"{URBAN}-before",
        f"{URBAN}-after",
        f"{RURAL}-before",
        f"{RURAL}-after",
        f"{URBAN}-12-years",
        f"{RURAL}-12-years",
    ],
)
def test_the_pharmacist_passes_after_24_months(
    ccnl: str, hired: date, month: int, gross: str
) -> None:
    """Two years end on 31 January 2026: from February 100.00 and one increment.

    Art. 53 (p. 23): the increments start "dal primo giorno del mese immediatamente
    successivo a quello in cui si compie il biennio".

    1,969.97 + 100.00 + 25.30 = 2,095.27 and 1,912.80 + 125.30 = 2,038.10; after 14
    years 130.00 and seven increments, the seventh from 1 January 2026.
    """
    result = pharmacy_run(pharmacist(ccnl, "1", hired), month)

    assert result.period_gross == Decimal(gross)


@pytest.mark.census("farmacie-private-h121")
def test_an_apprentice_pharmacist_stays_at_level_one() -> None:
    """Month 31: 1,969.97 and one increment of 25.30, without the indennità."""
    worker = replace(
        pharmacist(URBAN, "1", date(2023, 9, 1)), contract_type=Apprentice(30)
    )

    assert pharmacy_run(worker, 3).period_gross == Decimal("1995.27")


@both("1969.97", "1912.80")
def test_level_one_is_paid_without_the_hire_date(ccnl: str, amount: Decimal) -> None:
    """The 24 months cannot be read: a notice asks for the date, nothing stops."""
    worker = replace(pharmacist(ccnl, "1"), employment_period=None)
    result = pharmacy_run(worker, 3)
    (notice,) = (i for i in result.issues if i.fact == "employment_period")

    assert result.period_gross == amount
    assert notice.blocks is False
