"""Legno arredamento: apprentices of every destination level, September 2026.

Agreement of 13 December 2016, part VII, PDF pp. 34-35: "con esclusione della
categoria AE1"; 36 months in periods of 12, and 24 months (10, 10, 4) for AE2.
"nel primo periodo [...] due livelli sotto quello di destinazione finale; nel
secondo periodo: un livello sotto", in the third one below at the value midway;
AE2 is paid as AE2 "dall'inizio del secondo periodo".

Paga base, contingenza and EDR of September 2026 (ipotesi p. 53): AE1
1,824.08, AE2 2,065.36, AC2 2,526.29, AC4 2,717.90, AC5 2,909.36, AD1
3,037.07, AD2 3,165.80.  Midpoints, each element to the cent: AC4 and AC5
2,276.72 + 526.58 + 10.33 = 2,813.63; AD1 and AD2 2,560.28 + 530.83 + 10.33 =
3,101.44.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")


@pytest.mark.parametrize(
    ("destination", "months", "gross"),
    [
        ("AE2", 9, "1824.08"),
        ("AE2", 10, "2065.36"),
        ("AC5", 11, "2526.29"),
        ("AC5", 12, "2717.90"),
        ("AC5", 24, "2813.63"),
        ("AC5", 36, "2909.36"),
        ("AD1", 3, "2717.90"),
        ("AD1", 15, "2909.36"),
        ("AD2", 3, "2909.36"),
        ("AD2", 27, "3101.44"),
        ("AD3", 3, "3037.07"),
        ("AD3", 15, "3165.80"),
    ],
)
def test_the_apprentice_by_destination_and_month(
    destination: str, months: int, gross: str
) -> None:
    """The pay of the level below, by period, without the guarantee element."""
    contract = Apprentice(months, hired_on_unemployment_benefit=False)
    result = month(
        destination, (2026, 9), category=None, employment={"contract_type": contract}
    )

    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("months", "paid"),
    [(0, "1241.37"), (12, "1354.23"), (24, "1467.07"), (36, "1579.93")],
    ids=["55%", "60%", "65%", "70%"],
)
def test_an_apprentice_for_a_school_diploma(months: int, paid: str) -> None:
    """CCNL of 2016, p. 40: 55, 60, 65 and 70% of the pay of the level, by year.

    AS1 in September 2026, each element to the cent: 1,728.95, 517.76 and 10.33
    give 950.92 + 284.77 + 5.68 = 1,241.37 at 55%.
    """
    school = Apprentice(
        months_elapsed=months,
        hired_on_unemployment_benefit=False,
        track="qualifica_diploma",
    )
    result = month("AS1", (2026, 9), employment={"contract_type": school})
    found = [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith(("base_salary", "allowance_"))
    ]

    assert sum(found, Decimal(0)) == Decimal(paid)
