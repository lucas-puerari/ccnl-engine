"""Signed ABI art. 44(2), coordinated PDF p. 116: EUR 30.68 per 24 hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun
from ccnl_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from ccnl_engine.working_time.standby.inputs import StandbyEvent, StandbyKind
from tests.knowledge.ccnl_engine.compensation.test_abi_tables_and_hours_text import _run

pytestmark = pytest.mark.census("bancari-abi")


def test_a_full_day_of_availability_has_its_own_pay() -> None:
    """Art. 44(2), p. 116: EUR 30.68 for a full 24-hour standby."""
    ordinary = _run("3A1", PayrollRun.regular(2026, 3))
    standby = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        StandbyEvent(date(2026, 3, 10), StandbyKind.HOURS, Decimal(24)),
    )
    assert standby.period_gross - ordinary.period_gross == Decimal("30.68")


@pytest.mark.parametrize(
    ("hours", "expected"),
    [("1", "13.95"), ("10", "13.95"), ("11", "14.06"), ("24", "30.68")],
)
def test_short_availability_has_its_minimum(hours: str, expected: str) -> None:
    """Art. 44(2), p. 116: 30.68/24 per hour, but at least EUR 13.95."""
    ordinary = _run("3A1", PayrollRun.regular(2026, 3))
    standby = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        StandbyEvent(date(2026, 3, 10), StandbyKind.HOURS, Decimal(hours)),
    )
    assert standby.period_gross - ordinary.period_gross == Decimal(expected)


def test_two_hours_of_recalled_work_are_paid_apart_from_availability() -> None:
    """Art. 44(2), p. 116: two weekday hours at 25%, above EUR 18.42.

    3A1 EUR 2742.34 / 204.92 x 1.25 x 2 = EUR 33.46. With a
    24-hour standby the combined increment is 30.68 + 33.46 = 64.14.
    The EUR 18.42 minimum on a shorter intervention is not enforced.
    """
    ordinary = _run("3A1", PayrollRun.regular(2026, 3))
    called = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        StandbyEvent(date(2026, 3, 10), StandbyKind.HOURS, Decimal(24)),
        OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=OvertimeKind.WEEKDAY),
    )
    assert called.period_gross - ordinary.period_gross == Decimal("64.14")
