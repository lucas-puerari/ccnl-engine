"""Fondo Tesoreria destination of the TFR, through the period calculation.

L. 296/2006 art. 1 c. 756 (Normattiva, text in force from 12-8-2026) has
the employers it names pay the TFR not destined to a pension fund to the
Fondo of c. 755, net of the L. 297/1982 contribution; DM 30 gennaio 2007
art. 1 c. 5 excludes domestic employers and INPS circ. 70/2007 par. 2
lett. a the public administrations of D.Lgs. 165/2001.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import TfrAdvanceEvent
from italian_payroll_engine.severance.provision.services import tfr_treasury_fund

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize("monthly_quota", [False, True])
def test_quota_paid_with_the_month_is_not_routed_to_treasury(
    *, monthly_quota: bool
) -> None:
    """An advance without an amount overrides the normal treasury destination."""
    event = TfrAdvanceEvent(date(2026, 3, 10), None if monthly_quota else Decimal(100))
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                tfr_treasury_fund=True, roles=None, events=(event,)
            ),
            contract=SimpleNamespace(ccnl=load_ccnl("turismo-federalberghi")),
        ),
    )
    assert tfr_treasury_fund(ctx) is not monthly_quota
