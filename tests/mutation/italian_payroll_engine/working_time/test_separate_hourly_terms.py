"""Direct tests of fixed versus base-relative rates for separate work."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.events import SeparateWorkEvent, SeparateWorkKind
from italian_payroll_engine.working_time.separate.handlers import _hourly_terms


@pytest.mark.parametrize(
    ("fixed", "expected"),
    [(True, ("0.31", "0", "0.31 per hour")), (False, ("10", "0.31", "10.00 and 31%"))],
)
def test_hourly_terms(fixed: bool, expected: tuple[str, str, str]) -> None:
    """Fixed rates do not consult the worker's individual hourly wage."""
    agreement = load_ccnl("informatica-pmi-unimatica")
    assert agreement.work_rules is not None
    separate = agreement.work_rules.separate_work
    assert separate is not None
    clause = separate.rates[0].model_copy(update={"fixed_per_hour": fixed})
    event = SeparateWorkEvent(
        date(2026, 3, 2), Decimal(1), SeparateWorkKind.DETACHED_OVERTIME
    )
    ctx = Mock(spec=_EventHandlerCtx, hourly=Mock(ruleset=agreement.ruleset))
    ctx.hourly.base.return_value.rate = Decimal(10)

    amount, premium, display = _hourly_terms(
        clause, event, cast("_EventHandlerCtx", ctx)
    )

    assert (amount, premium, display) == (
        Decimal(expected[0]),
        Decimal(expected[1]),
        expected[2],
    )
    assert ctx.hourly.base.called is not fixed
