"""ABI Appendix 4, signed coordinated PDF pp. 360-361: hourly parental leave."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import HourlyParentalLeaveEvent
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_five_parental_afternoons_make_one_whole_day() -> None:
    """Appendix 4, pp. 360-361: five 1.5-hour periods total 7h30.

    At EUR 2742.34 monthly, the ordinary hourly rate is EUR 13.38
    (2742.34 / 204.92); the five afternoons withhold EUR 100.37 gross
    before the separate statutory parental indemnity.
    """
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.parental_hourly is not None
    assert work.parental_hourly.day_hours == Decimal("7.5")
    leave = HourlyParentalLeaveEvent(
        tuple(
            LeaveHours(date(2026, 3, day), Decimal("1.5")) for day in (2, 3, 4, 5, 6)
        ),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal("7.5"),
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), leave)
    assert sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_abs")),
        Decimal(0),
    ) == Decimal("100.37")


def test_complementary_day_is_eight_hours_without_local_agreement() -> None:
    """Four two-hour periods: 8 x EUR 2742.34 / 204.92 = EUR 107.06."""
    leave = HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, day), Decimal(2)) for day in (2, 3, 4, 5)),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
    )
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        leave,
        roles=frozenset({"complementary_activity"}),
    )
    assert sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_abs")),
        Decimal(0),
    ) == Decimal("107.06")
    assert not any(i.code == "parental_hourly_agreement_unknown" for i in result.issues)


def test_one_hour_minimum_applies_even_when_the_month_balances() -> None:
    """Half an hour plus seven is a whole day but breaches the minimum."""
    leave = HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 3, 2), Decimal("0.5")),
            LeaveHours(date(2026, 3, 3), Decimal(7)),
        ),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal("7.5"),
    )
    with pytest.raises(InvalidInputError, match="requires at least 1 hour"):
        _run("3A1", PayrollRun.regular(2026, 3), leave)
