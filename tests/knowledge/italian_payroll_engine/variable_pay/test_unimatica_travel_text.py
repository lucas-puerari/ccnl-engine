"""Informatica PMI (Unimatica), art. 47 (agreement of 9 July 2018, p. 73).

"Trasferta giornaliera": out of the comune of the firm for more than 12 hours
and at least 150 km away, "per le ore eccedenti il normale orario di lavoro una
indennita' pari al 30% della retribuzione giornaliera"; 10% "quando la
frequenza dei viaggi costituisca caratteristica propria delle mansioni".  "Non
fa parte della retribuzione a nessun effetto".

Level 5 hired in 2020, September 2026: 2,065.18 + 40.29 = 2,105.47.  The clause
gives no divisor for the day: our reading is a fifth of the 39 hours at the
hourly quota of 169, so 2,105.47 x 7.8 / 169 = 97.1755, 29.15 and 9.72.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO, run


@pytest.mark.census("informatica-pmi-unimatica")
@pytest.mark.parametrize(
    ("changes", "amount"),
    [
        pytest.param({}, "29.15", id="a-day-of-trasferta"),
        pytest.param({"habitual_travel": True}, "9.72", id="habitual"),
    ],
)
def test_the_allowance_for_a_day_of_trasferta(
    changes: dict[str, bool], amount: str
) -> None:
    """The share of the day of pay is lower when travel is the job."""
    trip = TravelAllowanceEvent(
        date(2026, 9, 8),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        **changes,  # type: ignore[arg-type]
    )

    result = run(
        9,
        trip,
        ccnl="informatica-pmi-unimatica",
        level="5",
        hired=date(2020, 1, 1),
        week=(39, 39),
        category=IMPIEGATO,
        roles=frozenset(),
        funds=frozenset({"enfea_salute", "bilateralita_confapi"}),
    )

    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal(amount)
