"""The extra months of the calendar of a CCNL and the day they are read on."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from italian_payroll_engine.calendar.services import (
    effective_calendar,
    standard_calendar,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind


@pytest.mark.parametrize(
    ("ccnl_id", "month"),
    [
        ("operai-agricoli-florovivaisti", 4),
        ("commercio-confcommercio", 6),
        ("metalmeccanico-artigianato", None),
    ],
    ids=["april", "june", "no-fourteenth"],
)
def test_the_month_of_the_fourteenth(ccnl_id: str, month: int | None) -> None:
    """The last month its clause accrues it over, June without one."""
    calendar = standard_calendar(load_ccnl(ccnl_id), 2026, date(2026, 3, 1))

    months = [
        e.payment_month
        for e in calendar.extra_months
        if e.kind is ExtraMonthKind.FOURTEENTH
    ]

    assert months == ([] if month is None else [month])
    assert calendar.year == 2026


def test_the_calendar_of_a_year_is_read_on_1_january() -> None:
    """13 months on 1 January 2025 and 13.5 from the 2nd: no fourteenth in 2025.

    Cooperative sociali moves from 13 to 13.5 on 1 January 2025; here the
    change is moved one day later.
    """
    ccnl = load_ccnl("cooperative-sociali")
    before, after = ccnl.parameters.additional_months.periods
    moved = TimeSeries(
        periods=(
            before.model_copy(update={"valid_until": date(2025, 1, 2)}),
            after.model_copy(update={"valid_from": date(2025, 1, 2)}),
        )
    )
    parameters = ccnl.parameters.model_copy(update={"additional_months": moved})
    later = ccnl.model_copy(update={"parameters": parameters})

    kinds = [e.kind for e in effective_calendar(later, 2025, None).extra_months]

    assert kinds == [ExtraMonthKind.THIRTEENTH]


def test_a_year_before_the_data_names_the_ccnl_and_the_rule() -> None:
    """The extra months of 2020 are not in the bundle."""
    ccnl = load_ccnl("cooperative-sociali")
    with pytest.raises(MissingRuleError) as raised:
        effective_calendar(ccnl, 2020, None)
    assert raised.value.ruleset == ccnl.meta.ccnl_id
    assert raised.value.feature == "additional_months"


def _fourteenth_paid_in(month: int) -> CalendarOverride:
    """Move the Commercio quattordicesima of 2026 to ``month``.

    Returns:
        The override, with the twelve months of accrual ending in ``month``.
    """
    ccnl = load_ccnl("commercio-confcommercio")
    standard = standard_calendar(ccnl, 2026, date(2026, 1, 1))
    extra_months = tuple(
        replace(e, payment_month=month, accrual_window_start_month=month % 12 + 1)
        if e.kind is ExtraMonthKind.FOURTEENTH
        else e
        for e in standard.extra_months
    )
    return CalendarOverride(
        calendar=replace(standard, extra_months=extra_months),
        reason=CalendarOverrideReason.PAYMENT_MONTH,
        note="company practice",
    )


def test_an_override_keeping_the_month_of_the_fourteenth_is_the_calendar() -> None:
    """Commercio accrues it from July to June: a June run is accepted."""
    override = _fourteenth_paid_in(6)
    ccnl = load_ccnl("commercio-confcommercio")

    assert effective_calendar(ccnl, 2026, override) == override.calendar


def test_an_override_moving_the_fourteenth_out_of_its_month_is_refused() -> None:
    """A July run would count August to July, not July to June."""
    ccnl = load_ccnl("commercio-confcommercio")

    with pytest.raises(InvalidInputError) as raised:
        effective_calendar(ccnl, 2026, _fourteenth_paid_in(7))

    assert raised.value.field == "calendar_override"
    assert raised.value.feature == "extra_month"
    assert "PayrollRun.fourteenth(2026, 6)" in str(raised.value)
