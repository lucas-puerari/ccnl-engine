"""Chimica affini PMI, art. 37, the insulation firms (6 December 2023, PDF p. 9).

"Con decorrenza 1° gennaio 2024 l'importo della diaria di cui alla lettera C) è
fissato in € 46,48 giornaliere per trasferte in Italia ed € 77,47 giornaliere per
trasferte all'estero".  Two days: 92.96 and 154.94, both under the exempt amounts
of art. 51 c. 5 TUIR for who has no refund, 46.48 and 77.47 a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

insulation = partial(
    run, ccnl="chimica-affini-pmi-unionchimica", level="D", subsector="coibentazione"
)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("abroad", "amount"), [(False, "92.96"), (True, "154.94")], ids=["italy", "abroad"]
)
def test_the_diaria_of_the_insulation_firms(abroad: bool, amount: str) -> None:
    """Two days with a night away, out of the contributions and of the tax."""
    event = TravelAllowanceEvent(
        date(2026, 9, 9),
        2,
        True,
        "none",
        hours_away=Decimal(24),
        overnight=True,
        abroad=abroad,
    )
    away, home = insulation(9, event), insulation(9)

    assert paid(away, "_evt0") == Decimal(amount)
    assert away.period_net - home.period_net == Decimal(amount)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_a_day_trip_past_twelve_hours_takes_the_table() -> None:
    """Art. 37 (text of 2009): without a night away, 14.98 a day at level A."""
    event = TravelAllowanceEvent(
        date(2026, 9, 9),
        1,
        True,
        "both",
        hours_away=Decimal(14),
        overnight=False,
    )
    month = run(9, event, ccnl="chimica-affini-pmi-unionchimica", level="A")

    assert paid(month, "_evt0") == Decimal("14.98")
