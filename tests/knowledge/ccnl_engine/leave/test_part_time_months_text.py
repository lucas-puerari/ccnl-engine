"""D.Lgs. 81/2015 art. 7 c. 2: the leave of a part time by months.

"Il trattamento del lavoratore a tempo parziale deve essere riproporzionato in
ragione della ridotta entità della prestazione lavorativa": a worker employed
all the year who works from January to June matures leave in those months alone.
Turismo Federalberghi, level 4: 26 days of ferie a year (art. 129 c. 1, PDF p. 124), a
twelfth a month, 26 / 12 = 2.1666... in June and nothing in August.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.inputs import WorkPattern
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.turismo_cases import run

_FIRST_HALF = WorkPattern(months=frozenset(range(1, 7)))


@pytest.mark.parametrize(
    ("month", "pattern", "twelfths"),
    [
        pytest.param(6, _FIRST_HALF, 26, id="worked"),
        pytest.param(8, _FIRST_HALF, 0, id="not-worked"),
        pytest.param(8, None, 26, id="every-month"),
    ],
)
def test_a_month_not_worked_matures_no_leave(
    month: int, pattern: WorkPattern | None, twelfths: int
) -> None:
    """The ferie and the permits of August stay at zero for the pattern."""
    result = run("regular", month, employment={"work_pattern": pattern})
    leave = result.closing_state.accrual.leave

    ferie = leave.balance(LeaveBucket.FERIE, 2026)
    assert ferie.accrued_twelfths == Decimal(twelfths)
    permits = [b for b in leave.balances if b.bucket is not LeaveBucket.FERIE]
    assert permits
    assert all((b.accrued_twelfths > 0) is (twelfths > 0) for b in permits)
