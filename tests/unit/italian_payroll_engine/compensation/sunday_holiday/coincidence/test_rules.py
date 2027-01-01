"""Saturday quotas of Logistica exclude a compensatory rest day."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.coincidence.rules import (
    extra_day,
    patron_day,
    unworked_weekdays,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.rest_day.models import RestDays
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.types import PeriodId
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


@pytest.mark.parametrize(
    ("day", "listed", "on_saturday", "on_overlap", "owed"),
    [
        (date(2026, 12, 25), False, True, True, False),
        (date(2026, 12, 25), True, True, True, False),
        (date(2027, 12, 25), True, False, True, False),
        (date(2011, 4, 25), True, False, False, False),
        (date(2011, 4, 25), True, False, True, True),
    ],
    ids=[
        "not-listed",
        "friday-alone",
        "saturday-disabled",
        "overlap-disabled",
        "overlap",
    ],
)
def test_only_an_enabled_trigger_pays_a_listed_holiday(
    day: date, *, listed: bool, on_saturday: bool, on_overlap: bool, owed: bool
) -> None:
    """Christmas stands alone; in 2011 Liberation Day is also Easter Monday."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    dated = [
        (holiday, holiday.on(day.year))
        for holiday in bundled_repository().load_national_holidays().holidays
    ]
    holiday = next(
        holiday for holiday, _ in dated if holiday.day == day.strftime("%m-%d")
    )
    clause = present(present(ccnl.work_rules).sunday_holidays).model_copy(
        update={
            "holidays": (holiday.day,) if listed else ("01-01",),
            "on_saturday": on_saturday,
            "on_coincident_holiday": on_overlap,
        }
    )

    assert extra_day(clause, holiday, day, dated, RestDays(6)) is owed


def test_a_patron_holiday_on_a_national_holiday_earns_a_further_day() -> None:
    """Logistica art. 60 c. 2: the patron also falls on Easter Monday."""
    day = date(2026, 4, 6)
    ccnl = load_ccnl("logistica-trasporto-confetra")
    clause = present(ccnl.work_rules).sunday_holidays
    dated = [
        (holiday, holiday.on(day.year))
        for holiday in bundled_repository().load_national_holidays().holidays
    ]

    assert patron_day(clause, "04-06", day.year, dated, RestDays(6)) == day


def test_the_unworked_weekdays_include_saturday_but_not_sunday() -> None:
    """Domestic workers paid by the hour use unworked days Monday to Saturday."""
    ccnl = load_ccnl("lavoro-domestico-non-convivente")
    clause = present(ccnl.work_rules).sunday_holidays
    request = PeriodCalculationRequest(
        ccnl_id="lavoro-domestico-non-convivente",
        level_code="B",
        employer=EmployerProfile(headcount=Headcount(1)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        work_pattern=WorkPattern((Decimal(4),) * 5 + (Decimal(0),) * 2),
    )

    assert unworked_weekdays(clause, request) == frozenset({5})
