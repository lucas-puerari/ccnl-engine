"""Signed ABI art. 44(2), coordinated PDF p. 116: EUR 30.68 per 24 hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.separate.inputs import (
    SeparateWorkEvent,
    SeparateWorkKind,
    SeparateWorkTime,
)
from italian_payroll_engine.working_time.standby.inputs import StandbyEvent, StandbyKind
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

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
    A separate on-site call, unlike a generic overtime event, applies the
    EUR 18.42 intervention floor below.
    """
    ordinary = _run("3A1", PayrollRun.regular(2026, 3))
    called = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        StandbyEvent(date(2026, 3, 10), StandbyKind.HOURS, Decimal(24)),
        OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=OvertimeKind.WEEKDAY),
    )
    assert called.period_gross - ordinary.period_gross == Decimal("64.14")


@pytest.mark.parametrize(
    ("hours", "time", "expected"),
    [
        ("0.5", SeparateWorkTime.DAY, "18.42"),
        ("1", SeparateWorkTime.DAY, "18.42"),
        ("2", SeparateWorkTime.DAY, "33.46"),
        ("1", SeparateWorkTime.SATURDAY, "18.42"),
        ("1", SeparateWorkTime.REST, "18.42"),
        ("1", SeparateWorkTime.HOLIDAY, "18.42"),
        ("2", SeparateWorkTime.HOLIDAY, "34.79"),
        ("1", SeparateWorkTime.NIGHT, "20.74"),
        ("1", SeparateWorkTime.NIGHT_HOLIDAY, "22.08"),
    ],
)
def test_each_on_site_intervention_observes_its_cash_floor(
    hours: str, time: SeparateWorkTime, expected: str
) -> None:
    """Arts. 44(2), 114(15), pp. 116, 271: 18.42 per call minimum.

    At 3A1 the hourly base is 2742.34 / 204.92 = 13.382...
    One weekday hour at 125% is 16.73, so it pays 18.42.
    Two hours pay 33.46, not twice the intervention minimum.
    Night and holiday night take 155% and 165% respectively.
    """
    day = {
        SeparateWorkTime.SATURDAY: date(2026, 3, 14),
        SeparateWorkTime.REST: date(2026, 3, 15),
        SeparateWorkTime.HOLIDAY: date(2026, 5, 1),
        SeparateWorkTime.NIGHT_HOLIDAY: date(2026, 5, 1),
    }.get(time, date(2026, 3, 10))
    run = PayrollRun.regular(2026, day.month)
    ordinary = _run("3A1", run)
    called = _run(
        "3A1",
        run,
        SeparateWorkEvent(day, Decimal(hours), SeparateWorkKind.ON_CALL_ON_SITE, time),
    )
    assert called.period_gross - ordinary.period_gross == Decimal(expected)


def test_a_quadro_does_not_receive_a_separate_intervention_payment() -> None:
    """Art. 44(2): quadri account for the intervention in self-managed time."""
    with pytest.raises(MissingRuleError):
        _run(
            "QD3",
            PayrollRun.regular(2026, 3),
            SeparateWorkEvent(
                date(2026, 3, 10),
                Decimal(1),
                SeparateWorkKind.ON_CALL_ON_SITE,
            ),
        )
