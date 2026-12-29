"""DMO art. 213: the board of a live-in worker.

Testo Unico of 29 September 2025, PDF p. 61: "In caso di carenza di norme locali"
board and lodging are worth "metà della retribuzione di fatto", two meals "un
terzo", one meal "un quarto", the lodging "un quinto".  Level IV with two scatti,
1,823.00 a month: 911.50, 607.67, 455.75 and 364.60.  Paid by the worker the value
comes off the net pay; free, it is in the TFR base.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BoardTakenEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = "dmo-federdistribuzione"


@pytest.mark.parametrize(
    ("board", "value"),
    [
        ("board_and_lodging", "911.50"),
        ("two_meals", "607.67"),
        ("one_meal", "455.75"),
        ("lodging", "364.60"),
    ],
)
def test_the_shares_of_art_213(board: str, value: str) -> None:
    """Withheld from the net pay alone when the worker pays for it."""
    event = BoardTakenEvent(date(2026, 3, 1), live_in=board, live_in_charged=True)
    plain = commercio_run(ccnl_id=_CCNL, level_code="IV")
    housed = commercio_run(event, ccnl_id=_CCNL, level_code="IV")

    assert plain.period_net - housed.period_net == Decimal(value)
    assert housed.contribution_breakdown == plain.contribution_breakdown
