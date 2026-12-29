"""Confesercenti art. 242 (text of 2026, p. 159): the fine.

"multa in misura non eccedente l'importo di 4 ore della normale retribuzione di
cui all'art. 210".  Level IV, 1,823.00 a month: 4 x 1,823.00 / 168 = 43.40, off
the net pay.  A late start is fined "per un importo pari all'ammontare della
trattenuta", 10.85 for an hour, on top of the hour lost (art. 240).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("terziario-confesercenti")


@pytest.mark.parametrize(
    ("fine", "withheld", "above"),
    [("10.85", "10.85", False), ("43.40", "43.40", False), ("60", "43.40", True)],
    ids=["one-hour", "four-hours", "above"],
)
def test_the_fine_stops_at_four_hours(fine: str, withheld: str, *, above: bool) -> None:
    """The gross pay does not move."""
    event = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(fine))
    result = commercio_run(event, ccnl_id="terziario-confesercenti", level_code="IV")

    assert result.period_gross == Decimal("1823.00")
    assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]
    codes = {i.code for i in result.issues}
    assert ("disciplinary_fine_above_cap" in codes) is above
