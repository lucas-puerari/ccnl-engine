"""Art. 78(8), signed coordinated CCNL PDF p. 197, CNEL 221747.

"AI personale inviato in missione all'estero, spetta, nel caso di superamento
dei 5 giorni di missione nel mese [...] una diaria non inferiore alla metà di
quella prevista dal presente contratto." Annex 7 p. 306 gives EUR 79.40 for
3A1 in a town of up to 200,000: half is EUR 39.70. The employer supplies the
count of eligible days after the fifth and the chosen actual daily rate.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_first_foreign_day_after_five_in_the_month() -> None:
    """The caller certifies day six; 79.40 / 2 gives EUR 39.70 at 3A1."""
    day_six = TravelAllowanceEvent(
        date(2026, 3, 12),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        abroad=True,
        daily_amount=Decimal("39.70"),
    )
    result = commercio_run(day_six, ccnl_id="bancari-abi", level_code="3A1")
    assert [
        item.amount for item in result.pay_items if item.kind == "travel_allowance_item"
    ] == [Decimal("39.70")]
