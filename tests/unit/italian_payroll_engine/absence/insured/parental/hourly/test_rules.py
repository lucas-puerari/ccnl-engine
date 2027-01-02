"""The days of leave a leave by the hour makes, with the CCNL hours or not.

INPS circ. 152/2015 par. 2.2, example 1: "una giornata di congedo parentale
è equivalente a 6 ore": twelve hours are two days of leave.  Under the
general criterion of art. 32 c. 1-ter two days of half the average day are
one day of leave.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from fractions import Fraction
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.parental.hourly.rules import (
    HourlyDays,
    allocate_hours,
    hourly_top_up,
    hours_indemnity,
)
from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    ParentalTopUp,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveTaken,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay

_PAY = cast("MonthPay", SimpleNamespace(monthly=Decimal(2400)))
_RATES = load_insured_absence_rates().parental
_BORN = date(2025, 6, 1)
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))


def _leave(
    *hours: str, average: str = "8", taken: tuple[int, int, int] = (0, 0, 0)
) -> HourlyParentalLeaveEvent:
    return HourlyParentalLeaveEvent(
        tuple(
            LeaveHours(date(2026, 3, 2 + i), Decimal(h)) for i, h in enumerate(hours)
        ),
        _BORN,
        ParentalLeaveTaken(*taken),
        Decimal(average),
        protection_ended_on=date(2025, 9, 1),
    )


def test_the_ccnl_hours_make_the_days() -> None:
    """6 hours a day of leave: 4 + 4 + 4 hours are two days at 80%."""
    days, _ = allocate_hours(_leave("4", "4", "4"), _RATES, Decimal(6))
    shares = [days.share(d) for d in days.pieces]
    assert shares == [Fraction(2, 3)] * 3
    assert days.leave_days(*_MARCH) == 2
    assert days.pieces[date(2026, 3, 3)] == (
        (Fraction(1, 3), _RATES.enhanced_rate),
        (Fraction(1, 3), _RATES.enhanced_rate),
    )
    assert hours_indemnity(days, *_MARCH, Decimal(100)) == Decimal("160.00")


def test_a_day_split_across_two_rates() -> None:
    """The last enhanced day ends inside 3 March: its parts take each rate."""
    month = _RATES.month_days
    enhanced = _RATES.enhanced_months(date(2026, 3, 2), date(2025, 9, 1), _BORN)
    used = enhanced * month - 1
    leave = _leave("4", "4", "4", taken=(used, used, 0))
    days, _ = allocate_hours(leave, _RATES, Decimal(6))
    (first, second) = days.pieces[date(2026, 3, 3)]
    assert first == (Fraction(1, 3), _RATES.enhanced_rate)
    assert second == (Fraction(1, 3), _RATES.indemnity_rate)
    assert (
        days.rate(date(2026, 3, 3))
        == (_RATES.enhanced_rate + _RATES.indemnity_rate) / 2
    )


@pytest.mark.parametrize(
    ("hours", "day_hours", "match"),
    [
        (("4",), None, "even number"),
        (("3", "3"), None, "half of average_daily_hours"),
        (("4", "4"), Decimal(6), "whole days of leave of 6 hours"),
    ],
)
def test_hours_that_make_no_whole_day_are_rejected(
    hours: tuple[str, ...], day_hours: Decimal | None, match: str
) -> None:
    """Whole days of leave, under the criterion or the CCNL hours."""
    with pytest.raises(InvalidInputError, match=match) as error:
        allocate_hours(_leave(*hours), _RATES, day_hours)
    assert (error.value.field, error.value.feature) == (
        "HourlyParentalLeaveEvent.hours",
        "parental_leave",
    )


def test_the_hours_of_a_month_need_no_whole_day() -> None:
    """Studi art. 114, 174 hours a month, 5.8 a day: 4 hours are 20/29 of one."""
    with pytest.raises(InvalidInputError, match="whole days"):
        allocate_hours(_leave("4"), _RATES, Decimal("5.8"))
    days, _ = allocate_hours(_leave("4", "8"), _RATES, Decimal("5.8"), whole=False)
    assert [days.share(d) for d in days.pieces] == [Fraction(20, 29), Fraction(40, 29)]
    # 12 hours of a month of 174 at 80% of 30 days of 100.
    assert hours_indemnity(days, *_MARCH, Decimal(100)) == Decimal("165.52")


def test_the_criterion_keeps_its_pairs() -> None:
    """Two half days are one day of leave, each half at its rate."""
    days, _ = allocate_hours(_leave("4", "4"), _RATES)
    assert days.leave_days(*_MARCH) == 1
    assert days.rates() == {
        date(2026, 3, 2): _RATES.enhanced_rate,
        date(2026, 3, 3): _RATES.enhanced_rate,
    }


def test_beyond_the_months_a_day_has_no_rate() -> None:
    """No rate on a part: the day has none and pays nothing for it."""
    days = HourlyDays({date(2026, 3, 2): ((Fraction(1), None),)})
    assert days.rate(date(2026, 3, 2)) is None
    assert hours_indemnity(days, *_MARCH, Decimal(100)) == 0
    assert hourly_top_up(
        _leave("4", "4"), days, _MARCH, Decimal(100), None, Decimal("0.3"), _PAY
    ) == (
        Decimal(0),
        Decimal(0),
    )


def test_the_top_up_skips_days_out_of_its_reach() -> None:
    """After the run, before the rule, beyond the months or at another rate."""
    rule = ParentalTopUp.model_validate({
        "rate": "0.5",
        "max_days": 30,
        "valid_from": "2026-03-03",
        "only_standard_rate": True,
        "provenance": {"status": "missing"},
    })
    days = HourlyDays({
        date(2026, 3, 2): ((Fraction(1, 2), Decimal("0.3")),),
        date(2026, 3, 3): ((Fraction(1, 2), Decimal("0.3")),),
        date(2026, 3, 4): ((Fraction(1, 2), Decimal("0.8")),),
        date(2026, 3, 5): ((Fraction(1, 2), Decimal("0.3")),),
        date(2026, 3, 6): ((Fraction(1, 2), None),),
        date(2026, 4, 1): ((Fraction(1, 2), Decimal("0.3")),),
    })
    leave = replace(_leave("4", "4"), topped_up_days_before=Decimal(0))
    amount, covered = hourly_top_up(
        leave, days, _MARCH, Decimal(100), rule, Decimal("0.3"), _PAY
    )
    assert (amount, covered) == (Decimal("20.00"), Decimal(1))


def test_the_cap_left_is_shared_by_the_days() -> None:
    """Half a day left of the cap: the first eligible half only."""
    rule = ParentalTopUp.model_validate({
        "rate": "0.5",
        "max_days": 1,
        "provenance": {"status": "missing"},
    })
    days = HourlyDays({
        date(2026, 2, 27): ((Fraction(1, 2), Decimal("0.3")),),
        date(2026, 3, 2): ((Fraction(1, 2), Decimal("0.3")),),
        date(2026, 3, 3): ((Fraction(1, 2), Decimal("0.3")),),
    })
    leave = replace(_leave("4", "4"), topped_up_days_before=Decimal(0))
    amount, covered = hourly_top_up(
        leave, days, _MARCH, Decimal(100), rule, Decimal("0.3"), _PAY
    )
    assert (amount, covered) == (Decimal("10.00"), Decimal("0.5"))


def test_a_rate_of_the_monthly_pay_leaves_the_ratei_out() -> None:
    """Half a day at 40% of 2400 / 30 less 30% of 100: (32 - 30) / 2."""
    rule = ParentalTopUp.model_validate({
        "rate": "0.4",
        "max_days": 30,
        "of_monthly_pay": True,
        "provenance": {"status": "missing"},
    })
    days = HourlyDays({date(2026, 3, 2): ((Fraction(1, 2), Decimal("0.3")),)})
    leave = replace(_leave("4"), topped_up_days_before=Decimal(0))
    assert hourly_top_up(
        leave, days, _MARCH, Decimal(100), rule, Decimal("0.3"), _PAY
    ) == (Decimal("1.00"), Decimal("0.5"))


def test_a_step_raises_the_cap_of_its_days() -> None:
    """The day before the step finds the cap used up, the half day after not."""
    rule = ParentalTopUp.model_validate({
        "rate": "0.5",
        "max_days": 1,
        "later_rates": [{"valid_from": "2026-03-03", "rate": "1", "max_days": 2}],
        "provenance": {"status": "missing"},
    })
    days = HourlyDays({
        date(2026, 3, 2): ((Fraction(1, 2), Decimal("0.3")),),
        date(2026, 3, 3): ((Fraction(1, 2), Decimal("0.3")),),
        date(2026, 3, 4): ((Fraction(1, 2), Decimal("0.3")),),
    })
    leave = replace(_leave("4", "4"), topped_up_days_before=Decimal("1.25"))
    amount, covered = hourly_top_up(
        leave, days, _MARCH, Decimal(100), rule, Decimal("0.3"), _PAY
    )
    # 70 a day on the half day of the 3rd and on the quarter left of the cap.
    assert (amount, covered) == (Decimal("52.50"), Decimal("0.75"))


@pytest.mark.parametrize(
    ("before", "due"),
    [
        ("0.5", ("76.00", "2")),
        ("1", ("48.00", "2")),
        ("2.25", ("18.00", "0.75")),
        ("3", ("0.00", "0")),
    ],
    ids=["within-the-first", "after-it", "half-left", "used"],
)
def test_the_company_months_by_the_hour(before: str, due: tuple[str, str]) -> None:
    """One day at 80% of 100, then two at 30% of 2400 / 30, 24 a day.

    With half a day used: half at 80 is 40, and a day and a half at 24 is 36.
    1 June is the first day out of the clause.
    """
    rule = ParentalTopUp.model_validate({
        "rate": "0.8",
        "max_days": 1,
        "valid_until": "2026-06-01",
        "company_months": {"rate": "0.3", "max_days": 2},
        "provenance": {"status": "missing"},
    })
    unpaid = Decimal(0)
    days = HourlyDays({
        date(2026, 2, 27): ((Fraction(0), unpaid),),
        date(2026, 3, 2): ((Fraction(1), unpaid),),
        date(2026, 3, 3): ((Fraction(1), unpaid),),
        date(2026, 6, 1): ((Fraction(1), unpaid),),
    })
    leave = replace(_leave("4", "4"), topped_up_days_before=Decimal(before))
    span = (date(2026, 3, 1), date(2026, 6, 30))
    amount, covered = hourly_top_up(
        leave, days, span, Decimal(100), rule, Decimal("0.3"), _PAY
    )
    assert (amount, covered) == (Decimal(due[0]), Decimal(due[1]))


def test_an_earlier_month_by_the_hour_uses_the_company_months() -> None:
    """A day of February of the two at 30% leaves one to March; INPS days none."""
    rule = ParentalTopUp.model_validate({
        "rate": "0.8",
        "max_days": 1,
        "company_months": {"rate": "0.3", "max_days": 2},
        "provenance": {"status": "missing"},
    })
    unpaid = Decimal(0)
    days = HourlyDays({
        date(2026, 2, 27): ((Fraction(1), unpaid),),
        date(2026, 3, 2): ((Fraction(1), Decimal("0.3")),),
        date(2026, 3, 3): ((Fraction(1), unpaid),),
        date(2026, 3, 4): ((Fraction(1), unpaid),),
    })
    leave = replace(_leave("4", "4"), topped_up_days_before=Decimal(1))
    assert hourly_top_up(
        leave, days, _MARCH, Decimal(100), rule, Decimal("0.3"), _PAY
    ) == (Decimal("24.00"), Decimal(1))


def test_an_unpaid_day_past_the_cap_has_nothing_without_company_months() -> None:
    """The one day at 80% of 100 is paid, the second is not."""
    rule = ParentalTopUp.model_validate({
        "rate": "0.8",
        "max_days": 1,
        "provenance": {"status": "missing"},
    })
    days = HourlyDays({
        date(2026, 3, 2): ((Fraction(1), Decimal(0)),),
        date(2026, 3, 3): ((Fraction(1), Decimal(0)),),
    })
    leave = replace(_leave("4", "4"), topped_up_days_before=Decimal(0))
    assert hourly_top_up(
        leave, days, _MARCH, Decimal(100), rule, Decimal("0.3"), _PAY
    ) == (Decimal("80.00"), Decimal(1))


def test_a_day_inps_pays_is_not_of_the_company_months() -> None:
    """Past the cap, with both days of the company left: only the unpaid one."""
    rule = ParentalTopUp.model_validate({
        "rate": "0.8",
        "max_days": 1,
        "company_months": {"rate": "0.3", "max_days": 2},
        "provenance": {"status": "missing"},
    })
    days = HourlyDays({
        date(2026, 3, 2): ((Fraction(1), Decimal("0.3")),),
        date(2026, 3, 3): ((Fraction(1), Decimal(0)),),
    })
    leave = replace(_leave("4", "4"), topped_up_days_before=Decimal(1))
    assert hourly_top_up(
        leave, days, _MARCH, Decimal(100), rule, Decimal("0.3"), _PAY
    ) == (Decimal("24.00"), Decimal(1))
