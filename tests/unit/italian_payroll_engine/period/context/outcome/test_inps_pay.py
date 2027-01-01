"""The pay in the INPS base a fund rate is read on.

Portieri A3 in March 2026: 1,359.32 a month; an hour of overtime at 15%,
1,359.32 / 195 x 1.15 = 8.0165, 8.02.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.rules import fund_rate_base

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ID = "portieri-fabbricati-confedilizia"


def test_the_rate_reads_the_base_of_the_run() -> None:
    """The base of the run as it is, ratei or not."""
    fund = next(
        f
        for f in load_ccnl(_ID).parameters.health_funds
        if f.code == "assistenza_contrattuale"
    )
    ctx = cast("RunContext", SimpleNamespace(chain=None, inps_pay=Decimal("1234.567")))

    assert fund.rate_base == "inps_pay"
    assert fund_rate_base(ctx, fund, ratei=True) == Decimal("1234.567")
    assert fund_rate_base(ctx, fund, ratei=False) == Decimal("1234.567")
