"""A per-call cash floor is distinct from a minimum number of paid hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.working_time.separate.inputs import (
    SeparateWorkEvent,
    SeparateWorkKind,
    SeparateWorkTime,
)
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_floor_applies_to_each_call_not_to_total_hours() -> None:
    """Two half-hour calls pay 36.84; one two-hour call pays 33.46."""
    day = date(2026, 3, 10)
    ordinary = _run("3A1", PayrollRun.regular(2026, 3))
    short = SeparateWorkEvent(day, Decimal("0.5"), SeparateWorkKind.ON_CALL_ON_SITE)
    twice = _run("3A1", PayrollRun.regular(2026, 3), short, short)
    long = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        SeparateWorkEvent(day, Decimal(2), SeparateWorkKind.ON_CALL_ON_SITE),
    )
    assert twice.period_gross - ordinary.period_gross == Decimal("36.84")
    assert long.period_gross - ordinary.period_gross == Decimal("33.46")


def test_holiday_night_and_quadro_have_distinct_entitlements() -> None:
    """A holiday-night hour pays 165%, never the weekday minimum; QD none."""
    day = date(2026, 5, 1)
    event = SeparateWorkEvent(
        day,
        Decimal(1),
        SeparateWorkKind.ON_CALL_ON_SITE,
        SeparateWorkTime.NIGHT_HOLIDAY,
    )
    ordinary = _run("3A1", PayrollRun.regular(2026, 5))
    called = _run("3A1", PayrollRun.regular(2026, 5), event)
    assert called.period_gross - ordinary.period_gross == Decimal("22.08")
    with pytest.raises(MissingRuleError):
        _run("QD3", PayrollRun.regular(2026, 5), event)
