"""DMO art. 222: the fine.

Testo Unico of 29 September 2025, PDF p. 62: "Multa in misura non eccedente
l'importo di 4 ore della normale retribuzione di cui all'art. 189".  Level IV,
1,823.00 a month: 4 x 1,823.00 / 168 = 43.40, off the net pay.  A late start is
fined "per un importo pari all'ammontare della trattenuta", 10.85 for an hour, on
top of the hour lost (art. 220).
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

pytestmark = pytest.mark.census("dmo-federdistribuzione")


@pytest.mark.parametrize(
    ("fine", "withheld", "above"),
    [("10.85", "10.85", False), ("43.40", "43.40", False), ("60", "43.40", True)],
    ids=["one-hour", "four-hours", "above"],
)
def test_the_fine_stops_at_four_hours(fine: str, withheld: str, *, above: bool) -> None:
    """The gross pay does not move."""
    event = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(fine))
    result = commercio_run(event, ccnl_id="dmo-federdistribuzione", level_code="IV")

    assert result.period_gross == Decimal("1823.00")
    assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]
    codes = {i.code for i in result.issues}
    assert ("disciplinary_fine_above_cap" in codes) is above
