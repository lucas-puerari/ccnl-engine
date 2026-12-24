"""Edilizia cooperative, art. 36: the EDR is out of the base of the TFR.

"La retribuzione annua da prendere in considerazione agli effetti del TFR è
costituita esclusivamente dai seguenti elementi": neither the list of the
operai nor the one of the impiegati names the EDR.  The 13th month and the
premio annuo are on the list and enter it whole.

The quota is the pay over 13.5 less 0.50% of the pay: the EDR of 10.33 is worth
0.77 of it, the 0.05 of contribution staying.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun
from tests.knowledge.ccnl_engine.compensation.building_payslips import building_payslip

pytestmark = pytest.mark.census("edilizia-cooperative-ancpl")

_CLERK = "edilizia-cooperative-ancpl 4 impiegato"


def _quota(
    worker: str, *, run: PayrollRun | None = None, hours: int | None = None
) -> Decimal | None:
    month = 3 if run is None else run.month
    (decision,) = (
        d
        for d in building_payslip(worker, month, run=run, hours=hours).decisions
        if d.capability == "tfr"
    )
    return decision.amount


@pytest.mark.parametrize(
    ("worker", "hours", "quota"),
    [
        pytest.param("edilizia-cooperative-ancpl 1 impiegato", None, "113.84", id="1"),
        pytest.param(_CLERK, None, "143.31", id="4"),
        pytest.param("edilizia-cooperative-ancpl 8 impiegato", None, "233.58", id="8"),
        pytest.param("edilizia-cooperative-ancpl 4 operaio", 168, "171.81", id="op"),
    ],
)
def test_the_month_has_no_edr(worker: str, hours: int | None, quota: str) -> None:
    """(2,085.77 - 10.33) / 13.5 - 10.43 = 143.31 at level 4."""
    assert _quota(worker, hours=hours) == Decimal(quota)


@pytest.mark.parametrize(
    "run",
    [
        pytest.param(PayrollRun.thirteenth(2026, 12), id="tredicesima"),
        pytest.param(PayrollRun.fourteenth(2026, 6), id="premio-annuo"),
    ],
)
def test_the_extra_months_enter_it_whole(run: PayrollRun) -> None:
    """2,085.77 / 13.5 - 10.43 = 144.07."""
    assert _quota(_CLERK, run=run) == Decimal("144.07")
