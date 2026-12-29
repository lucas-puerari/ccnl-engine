"""Overtime of a holiday with a compensatory rest: its band, else the holiday's."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.period.decision.override.services import (
    caller_supplied_decisions,
)
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)

_DAY = date(2026, 12, 8)
_REST = OvertimeKind.HOLIDAY_COMPENSATORY_REST
_NIGHT_REST = OvertimeKind.NIGHT_HOLIDAY_COMPENSATORY_REST


@pytest.mark.parametrize(
    ("slug", "kind", "code"),
    [
        ("metalmeccanico-federmeccanica", _REST, "OT_FESTIVO_RIPOSO"),
        ("metalmeccanico-federmeccanica", _NIGHT_REST, "OT_NOTTURNO_FESTIVO_RIPOSO"),
        ("commercio-confcommercio", _REST, "OT_FESTIVO"),
        ("logistica-trasporto-confetra", _NIGHT_REST, "OT_NOTTURNO_FESTIVO"),
    ],
    ids=["metal", "metal-night", "commercio-as-holiday", "logistica-as-night"],
)
def test_the_band(slug: str, kind: OvertimeKind, code: str) -> None:
    """The row with the rest where the CCNL has one."""
    event = OvertimeEvent(_DAY, Decimal(4), Decimal(12), None, kind)
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(load_ccnl(slug), 2026))
    assert rate.band is not None
    assert rate.band.code == code


@pytest.mark.parametrize(
    ("slug", "kind", "code", "supplement"),
    [
        ("metalmeccanico-federmeccanica", _REST, "OT_FESTIVO_RIPOSO", "0.35"),
        ("commercio-confcommercio", _REST, "OT_FESTIVO", "0.30"),
        ("logistica-trasporto-confetra", _NIGHT_REST, "OT_NOTTURNO_FESTIVO", "0.75"),
    ],
    ids=["metal", "commercio-as-holiday", "logistica-as-night"],
)
def test_a_caller_multiplier_is_compared_with_that_band(
    slug: str, kind: OvertimeKind, code: str, supplement: str
) -> None:
    """The decision of the caller's value names the band the run would pay."""
    event = OvertimeEvent(_DAY, Decimal(4), Decimal(12), Decimal("1.2"), kind)
    (decision,) = caller_supplied_decisions((event,), load_ccnl(slug))
    assert decision.inputs[f"bundle_band[{code}]"] == Decimal(supplement)
