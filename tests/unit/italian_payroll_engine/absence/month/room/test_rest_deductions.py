"""What the unpaid absences deduct beside a suspension, on 2,600.00 in July 2026."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import InsuredTerms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.month.room.models import MonthRoom, StretchQuota
from italian_payroll_engine.absence.month.room.services import (
    month_room,
    rest_deductions,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.unit.italian_payroll_engine.absence.month.quota_builders import (
    CHAIN,
    days_off,
    month_terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRates

_D = Decimal
_BY_22, _BY_26 = DailyDivisorMethod.BY_22, DailyDivisorMethod.BY_26
_BY_30 = DailyDivisorMethod.BY_30


def _day(day: int) -> date:
    """Return a day of July 2026.

    Returns:
        The calendar date.
    """
    return date(2026, 7, day)


def _sick(first: int, last: int) -> SicknessEpisode:
    """Return a sickness episode spanning the given days.

    Returns:
        The sickness episode.
    """
    return SicknessEpisode("s", _day(first), _day(last))


def _parental(first: int, last: int) -> ParentalLeaveEvent:
    """Return a parental leave spanning the given days.

    Returns:
        The leave event.
    """
    taken = ParentalLeaveTaken(0, 0, 0)
    return ParentalLeaveEvent(_day(first), _day(last), date(2020, 1, 1), taken)


def _insured(method: DailyDivisorMethod, divisor: int) -> InsuredTerms:
    """Return insured terms using the selected daily quota.

    Returns:
        The insured terms.
    """
    return InsuredTerms(
        employed=None,
        pay=MonthPay(CHAIN, DailyQuota(method, _D(divisor)), 0, _D(0)),
        rates=cast("InsuredAbsenceRates", None),
        rules=None,
        hourly_divisor=_D(168),
        weekly_hours=_D(40),
        permanent=True,
        rule="",
        rule_version="",
    )


@pytest.mark.parametrize(
    ("week", "left", "limit", "covered", "last"),
    [
        (None, 5, "2009.09", False, 24),
        (6, 6, "1890.91", False, 24),
        (6, 14, "1536.36", False, 15),
    ],
)
def test_the_room_counts_the_days_of_the_week_stated(
    week: int | None, left: int, limit: str, last: int, *, covered: bool
) -> None:
    """On leave to Friday the 24th at a twenty-second, 118.18 a day.

    Saturday the 25th is a sixth day to pay in a week of six. With leave
    to the 15th, a 27-day month gives a floor of 13 x (2,600 / 22).
    """
    terms = replace(month_terms(_BY_22), full_time_week_days=week)

    room = month_room((_parental(1, last),), terms, _insured(_BY_22, 22))

    assert room == MonthRoom(_D(2600), _D(limit), left, covered, 0)


@pytest.mark.parametrize(("week", "covered"), [(None, True), (6, False)])
def test_a_saturday_left_out_covers_a_week_of_five_alone(
    week: int | None, *, covered: bool
) -> None:
    """Sick to the 10th, absent without pay from Sunday the 12th."""
    terms = replace(month_terms(_BY_22), full_time_week_days=week)
    events = (_sick(1, 10), days_off(12, 31, 15, unpaid=True))

    room = month_room(events, terms, _insured(_BY_22, 22))

    assert room is not None
    assert room.covered is covered


@pytest.mark.parametrize(
    ("events", "covered"),
    [
        ((_sick(1, 18), days_off(20, 31, 11, unpaid=True)), True),
        ((_parental(1, 18), _parental(20, 31)), False),
    ],
)
def test_the_days_covered_are_those_of_the_absence_when_there_is_one(
    events: tuple[object, ...], *, covered: bool
) -> None:
    """Sunday the 19th left out: a day for a sickness at a thirtieth.

    The CCNL deducts the absence at a twenty-sixth, which counts no Sunday; two
    leaves alone follow the thirtieth they are deducted at.
    """
    room = month_room(events, month_terms(), _insured(_BY_30, 30))

    assert room is not None
    assert room.covered is covered


def test_the_days_absent_of_a_changed_month_are_gone() -> None:
    """Absent on 13 of the 27 days, at 100 from the 16th and 50 before: 1,300.

    The days left, 13 at 50 and one at 100, would allow 1,200 of 1,950.
    """
    chain = replace(CHAIN, base=_D(1950))
    terms = replace(month_terms(), pay_chain=chain)
    stretches = (StretchQuota(_day(1), _D(50)), StretchQuota(_day(16), _D(100)))

    room = month_room((days_off(17, 31, 13),), terms, _insured(_BY_26, 26), stretches)

    assert room is not None
    assert (room.limit, room.days_left) == (_D(1300), 14)


_ROOM = MonthRoom(_D(2600), _D(2500), 1, False, taken=_D(1300))


def test_the_quotas_that_fit_the_room_stay_as_they_are() -> None:
    """Twelve days of 100.00 are all the 1,200.00 left; thirteen are more."""
    terms = month_terms()

    def rest(days: int) -> dict[int, MonthDeduction]:
        """Return excess deductions for an absence of the given length.

        Returns:
            The deductions that exceed the room.
        """
        events = (_sick(1, 15), days_off(16, 30, days))
        return rest_deductions(events, terms, _ROOM, lambda _: terms)

    assert rest(12) == {}
    assert rest(13) == {1: MonthDeduction(_D(1200), False, _D(2600), 1, rest=True)}


def test_the_share_of_the_employer_is_no_part_of_the_rest() -> None:
    """A day paid for a quarter weighs 75.00, twelve others 1,200.00.

    1,275.00 share the 1,200.00 left: 1,200 x 75 / 1,275 = 70.59.
    """
    terms = month_terms(share="0.25")
    events = (days_off(16, 16, 1, reason="visit"), days_off(17, 30, 12))

    found = rest_deductions(events, terms, _ROOM, lambda _: terms)

    assert found == {
        0: MonthDeduction(_D("70.59"), False, _D(2600), 1, rest=True),
        1: MonthDeduction(_D("1129.41"), False, _D(2600), 1, rest=True),
    }


@pytest.mark.parametrize(("counted", "outside"), [(True, "50.00"), (False, "0.00")])
def test_an_allowance_no_quota_counts_is_not_in_the_rest(
    counted: bool, outside: str
) -> None:
    """100.00 out of the TFR, half of the month left: 50.00 when a quota has it."""
    data = load_ccnl("commercio-confcommercio").levels[0].fixed_allowances[0]
    allowance = data.model_copy(
        update={"absence_relevant": counted, "tfr_relevant": False}
    )
    terms = replace(
        month_terms(), pay_chain=replace(CHAIN, allowances=((allowance, _D(100)),))
    )
    room = MonthRoom(_D(2600), _D(2600), 0, True, taken=_D(1300))
    event = days_off(16, 31, 14, unpaid=True)

    (found,) = rest_deductions((event,), terms, room, lambda _: terms).values()

    assert (found.amount, found.outside_tfr) == (_D(1300), _D(outside))
    assert (found.whole_month, found.rest) == (True, True)
