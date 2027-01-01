"""Tests for the hours a call back after the working hours adds.

Edilizia ANCE impiegati, art. 54 (testo coordinato of 24 March 2026): a sudden
call after the worker has left adds, on top of the overtime, two hours at the
normal rate by day and three at night.  Level 3, March 2026: 1,982.05 a month
over 173 hours (art. 44), 11.4569 an hour, so 22.91 by day and 34.37 by night.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import CallBackEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import (
    PolicyContext,
    PolicyResolver,
)
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.working_time.call_back.handlers import _handle_call_back
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 3, 10)
_PAID = date(2026, 3, 27)
_MARCH = CompetencePeriod(year=2026, month=3)


def _ctx(
    hourly: HourlyTerms, resolver: PolicyResolver | None = None
) -> _EventHandlerCtx:
    return _EventHandlerCtx(
        evt_id="ev1",
        cp=_MARCH,
        payment_date=_PAID,
        resolver=resolver or bundled_policies(),
        context=PolicyContext(year=2026, as_of=_DAY),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        hourly=hourly,
    )


@pytest.mark.parametrize(
    "ccnl_id", [None, "commercio-confcommercio"], ids=["no-ccnl", "no-clause"]
)
def test_a_ccnl_without_the_clause_refuses_the_call(ccnl_id: str | None) -> None:
    """Nothing is paid in silence for a clause the CCNL does not have."""
    ccnl = None if ccnl_id is None else load_ccnl(ccnl_id)

    with pytest.raises(InvalidInputError, match="no rule for a call") as raised:
        _handle_call_back(CallBackEvent(_DAY), _ctx(HourlyTerms(ccnl=ccnl)))

    assert (raised.value.field, raised.value.feature) == (
        "CallBackEvent",
        "overtime",
    )
