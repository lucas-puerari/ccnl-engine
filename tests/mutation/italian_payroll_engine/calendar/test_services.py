"""The extra months of the calendar of a CCNL and the day they are read on."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.calendar.services import (
    effective_calendar,
    standard_calendar,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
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
