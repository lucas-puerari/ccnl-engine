"""Poste annex 9, arts. 24 and 65-67, pp. 69, 141 and 177: the monthly pay.

Annex 9 prints the minimi and the contingenza of a year; art. 65 pays a twelfth
a month.  Level C: 17,190.69 from September 2026, 1,432.56 a month, and
6,298.34, 524.86 a month.  Art. 67: the 13th is the pay of December without the
indennità di funzione, a twelfth for each month of fifteen days or more.  Art.
24: an apprentice is paid the level below the one of destination, F for E.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("poste-italiane-k700")

_AGREEMENT = "poste-italiane-k700"
_MONTHS = ((2026, 3), (2026, 9), (2027, 9), (2027, 12))


@pytest.mark.parametrize(
    ("level", "minimi", "contingenza"),
    [
        ("F", ("12472.42", "12972.10", "13461.94", "13853.86"), "6204.32"),
        ("E", ("13953.44", "14495.24", "15026.36", "15451.28"), "6298.34"),
        ("D", ("15792.46", "16383.46", "16962.82", "17426.38"), "6298.34"),
        ("C", ("16578.69", "17190.69", "17790.69", "18270.69"), "6298.34"),
        ("B", ("18035.98", "18686.98", "19325.14", "19835.74"), "6298.34"),
        ("A2", ("21085.90", "21822.58", "22544.86", "23122.66"), "6453.67"),
        ("A1", ("23788.87", "24600.31", "25395.91", "26032.39"), "6545.25"),
    ],
    ids=["F", "E", "D", "C", "B", "A2", "A1"],
)
def test_a_twelfth_of_the_table(
    level: str, minimi: tuple[str, ...], contingenza: str
) -> None:
    """Annex 9: the four amounts in force in 2026 and 2027."""
    for (year, month), yearly in zip(_MONTHS, minimi, strict=True):
        paid = {
            i.item_id.rsplit("_", 1)[0]: i.amount
            for i in regular_period(
                ccnl_id=_AGREEMENT, level_code=level, year=year, month=month
            ).pay_items
        }
        cents = Decimal("0.01")
        assert paid["base_salary"] == (Decimal(yearly) / 12).quantize(cents)
        fixed = (Decimal(contingenza) / 12).quantize(cents)
        assert paid["allowance_CONTINGENZA"] == fixed


@pytest.mark.parametrize(
    ("level", "hired", "paid"),
    [
        ("C", date(2015, 1, 1), "1957.42"),
        ("C", date(2026, 7, 18), "815.59"),
        ("A1", date(2026, 7, 1), "1297.74"),
    ],
    ids=["whole-year", "hired-on-18-july", "quadro"],
)
def test_the_thirteenth(level: str, hired: date, paid: str) -> None:
    """Art. 67: five twelfths with 14 days of July; A1 2,595.47 x 6/12."""
    result = run(
        "thirteenth",
        12,
        hired=hired,
        ccnl=_AGREEMENT,
        employment={"level_code": level},
    )
    assert result.period_gross == Decimal(paid)


def test_an_apprentice_is_paid_the_level_below() -> None:
    """Art. 24, Inquadramento c. I: 1,598.04 of F for a destination E."""
    result = run(
        "regular",
        9,
        ccnl=_AGREEMENT,
        employment={"level_code": "E", "contract_type": Apprentice(months_elapsed=10)},
    )
    assert result.period_gross == Decimal("1598.04")
