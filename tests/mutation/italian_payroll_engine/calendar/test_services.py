"""The month the calendar of a CCNL pays the quattordicesima in."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.calendar.services import standard_calendar
from italian_payroll_engine.catalog.loaders import load_ccnl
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
