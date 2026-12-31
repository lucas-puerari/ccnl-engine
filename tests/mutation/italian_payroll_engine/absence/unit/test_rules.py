"""The hours of the month an absence of less than a day is divided by."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.policies import resolve_absence
from italian_payroll_engine.absence.unit.rules import absent_units
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.hourly.validators import Unstated

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_COMMERCIO = load_ccnl("commercio-confcommercio")
_CHAIN = MonthlyPayChain(base=Decimal("1680.00"), seniority=Decimal(0), allowances=())
_LATE = AbsenceEvent(date(2026, 3, 16), Decimal(4))


def _month_hours(daily_hours: str | None) -> CCNL:
    work = _COMMERCIO.work_rules
    assert work is not None
    assert work.absence_rules is not None
    rules = work.absence_rules.model_copy(
        update={
            "daily_divisor_method": DailyDivisorMethod.BY_MONTH_HOURS,
            "daily_hours": None if daily_hours is None else Decimal(daily_hours),
        }
    )
    work = work.model_copy(update={"absence_rules": rules})
    return _COMMERCIO.model_copy(update={"work_rules": work})


@pytest.mark.parametrize(
    ("daily_hours", "week", "days", "amount", "divisor"),
    [
        ("8", None, None, "38.18", "176"),
        ("7.8", None, None, "39.16", "171.6"),
        ("7.8", "40", None, "38.18", "176"),
        ("8", None, 5, "38.18", "176"),
        (None, "40", None, "38.18", "176"),
    ],
    ids=["rule", "week-of-39", "stated-week", "stated-days", "week-without-rule"],
)
@pytest.mark.parametrize("part_time", [False, True])
def test_an_hour_of_the_month_hours(
    daily_hours: str | None,
    week: str | None,
    days: int | None,
    amount: str,
    divisor: str,
    part_time: bool,
) -> None:
    """4 h x 1680 over 22 weekdays of 8 h in March, or of a stated week / 5.

    The hour of a part-time worker is the same: the full-time month over the
    full-time hours.
    """
    terms = HourlyTerms(
        ccnl=_month_hours(daily_hours),
        chain=_CHAIN,
        full_time_weekly_hours=None if week is None else Decimal(week),
        full_time_week_days=days,
        part_time=part_time,
    )

    quota = resolve_absence(_LATE, terms)

    assert (quota.amount, quota.divisor) == (Decimal(amount), Decimal(divisor))
    assert quota.units == Decimal(4)
    assert (quota.hourly_rate * 4).quantize(Decimal("0.01")) == Decimal(amount)


@pytest.mark.parametrize(
    ("daily_hours", "days"), [(None, None), ("8", 6)], ids=["no-week", "six-days"]
)
def test_the_hours_of_the_month_need_the_week(
    daily_hours: str | None, days: int | None
) -> None:
    """Without a five-day week the hours of the month are not known."""
    terms = HourlyTerms(
        ccnl=_month_hours(daily_hours), chain=_CHAIN, full_time_week_days=days
    )

    with pytest.raises(
        InvalidInputError,
        match="deducts an absence by by_month_hours and the hours of a full",
    ) as error:
        resolve_absence(_LATE, terms)

    assert (error.value.code, error.value.field) == (
        "invalid_input",
        "Employment.full_time_weekly_hours",
    )


@pytest.mark.parametrize(
    ("method", "days", "part", "vertical", "week_days", "expected"),
    [
        (DailyDivisorMethod.BY_HOURLY, 2, False, False, None, (4, None)),
        (DailyDivisorMethod.BY_26, None, True, True, None, (4, None)),
        (DailyDivisorMethod.BY_26, 2, True, False, None, (2, 26)),
        (DailyDivisorMethod.BY_25, 2, False, True, None, (2, 25)),
        (DailyDivisorMethod.BY_26, 2, True, True, None, "refused"),
        (DailyDivisorMethod.BY_MONTH_HOURS, 2, False, False, None, (2, 21)),
        (DailyDivisorMethod.BY_MONTH_HOURS, None, True, True, 5, (4, 189)),
        (DailyDivisorMethod.BY_MONTH_HOURS, None, False, False, 6, "weekly_hours"),
    ],
)
def test_units_and_divisor(
    method: DailyDivisorMethod,
    days: int | None,
    *,
    part: bool,
    vertical: bool,
    week_days: int | None,
    expected: tuple[int, int | None] | str,
) -> None:
    """Leap February 2028 has 21 weekdays; a 45-hour week has 9-hour days."""
    ccnl = _month_hours("8")
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.absence_rules
    assert rules is not None
    rules = rules.model_copy(update={"daily_divisor_method": method})
    event = replace(
        _LATE, event_date=date(2028, 2, 1), end_date=date(2028, 2, 2), working_days=days
    )
    terms = HourlyTerms(
        ruleset="ccnl/fixture",
        part_time=part,
        vertical=vertical,
        full_time_weekly_hours=Decimal(45),
        full_time_week_days=week_days,
    )
    found = absent_units(event, terms, rules)
    if expected == "refused":
        assert isinstance(found, str)
        assert terms.ruleset in found
        assert method.value in found
    elif expected == "weekly_hours":
        assert isinstance(found, Unstated)
        assert found.field == "Employment.full_time_weekly_hours"
    else:
        assert not isinstance(expected, str)
        units, divisor = expected
        assert found == (Decimal(units), None if divisor is None else Decimal(divisor))
