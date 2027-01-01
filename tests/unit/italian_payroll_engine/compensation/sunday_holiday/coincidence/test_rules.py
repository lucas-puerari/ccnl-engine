"""Saturday quotas of Logistica exclude a compensatory rest day."""

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.coincidence.rules import (
    extra_day,
)
from italian_payroll_engine.employment.rest_day.models import RestDays
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.types import present


@pytest.mark.parametrize(("rest", "owed"), [(4, True), (5, False), (6, True)])
def test_a_christmas_saturday_is_not_paid_if_it_is_compensatory_rest(
    rest: int, *, owed: bool
) -> None:
    """On 25 December 2027 only the stated Saturday rest cancels the quota."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    clause = present(ccnl.work_rules).sunday_holidays
    dated = [
        (holiday, holiday.on(2027))
        for holiday in bundled_repository().load_national_holidays().holidays
    ]
    christmas = next(holiday for holiday, _ in dated if holiday.day == "12-25")

    assert (
        extra_day(clause, christmas, date(2027, 12, 25), dated, RestDays(rest)) is owed
    )
