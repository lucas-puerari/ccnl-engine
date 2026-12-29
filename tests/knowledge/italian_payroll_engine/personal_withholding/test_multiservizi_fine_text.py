"""Multiservizi art. 46 c (PDF p. 60): the fine.

"Multa non superiore a tre ore di retribuzione oraria calcolata sul minimo
tabellare".  Level 2 in March 2026: 3 x 779.21 / 173 = 13.51 for ANIP and
3 x 819.21 / 173 = 14.21 for the cooperatives, off the net pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    OPERAIO,
    month,
)


@pytest.mark.parametrize(
    ("ccnl", "most"), [(ANIP, "13.51"), (COOP, "14.21")], ids=["anip", "cooperative"]
)
def test_the_fine_stops_at_three_hours(ccnl: str, most: str) -> None:
    """A fine of ten euro is withheld whole, one of thirty to the maximum."""
    for stated, withheld in (("10", "10"), ("30", most)):
        fine = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(stated))
        result = month(ccnl, 3, "2", OPERAIO, fine)

        assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]
        assert result.period_gross == month(ccnl).period_gross
