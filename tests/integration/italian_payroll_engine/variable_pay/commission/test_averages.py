"""The average commissions in the institutes of a whole run.

The hand figures are those of the text test of the clauses.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commercio_commission_averages_text as text,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.run.models import PayrollRun

pytestmark = pytest.mark.census("commercio-confcommercio")


@pytest.mark.parametrize(
    ("run", "event", "field", "amount", "more"),
    [
        (text._MARCH, text._FERIE, "leave_amount", "150", "150"),
        (text._MARCH, text._PERMIT, "twelve_month_average", "800", "38.10"),
        (text._MARCH, text._OVERTIME, "half_year_average", "800", "54.76"),
        (text._MARCH, text._NIGHT, "half_year_average", "800", "5.71"),
        (text._NOVEMBER, None, "twelve_month_average", "800", "61.54"),
    ],
    ids=["ferie", "permit", "overtime", "night", "sunday-holiday"],
)
def test_an_institute_of_the_month(
    run: PayrollRun, event: WorkEvent | None, field: str, amount: str, more: str
) -> None:
    """The amount by hand over a zero average."""
    text.test_an_institute_of_the_month_holds_its_window(
        run, event, field, amount, more
    )


def test_the_institutes_of_the_termination() -> None:
    """The ratei of each window and the notice."""
    both = {"twelve_month_average": "800", "year_average": "600"}
    text.test_the_ratei_at_the_end_hold_the_averages("4", both, "150", "600")
    text.test_the_notice_holds_the_three_years_of_art_2121()


def test_the_extra_months_and_the_part_time_worker() -> None:
    """Each extra month on its window; 400 of a half-time worker are 800."""
    text.test_an_extra_month_holds_the_average_of_its_window(
        text._DECEMBER, "year_average", "2616.68"
    )
    text.test_an_extra_month_holds_the_average_of_its_window(
        text._JUNE, "twelve_month_average", "2581.68"
    )
    text.test_the_supplementary_hours_of_a_part_time_worker()


def test_the_minimum_does_not_pay_a_day_twice() -> None:
    """105% less the fixed part, the sales and the days on the average."""
    text.test_the_minimum_counts_the_commissions_of_the_days_off(
        (text._ILLNESS,), {"twelve_month_average": "400"}, "35.72"
    )
    text.test_the_minimum_counts_the_commissions_of_the_days_off(
        (text._FERIE,), {"leave_amount": "150"}, "70.33"
    )


def test_the_quadri_keep_the_normale_retribuzione() -> None:
    """Art. 149: 30% of the normale retribuzione on a Sunday, no commissions."""
    sunday = OvertimeEvent(date(2026, 3, 8), Decimal(10), kind=OvertimeKind.SUNDAY)
    paid, zero = (
        text._run(text._MARCH, sunday, level="Q", stated={"half_year_average": v})
        for v in ("800", "0")
    )
    assert paid.period_gross == zero.period_gross
