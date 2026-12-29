"""The whole deduction of a month: amount, pay, days left, notice.

2,600.00 a month: 100.00 a day at a twenty-sixth, 118.18 at a twenty-second.
July 2026 has 27 Mondays to Saturdays and 23 Mondays to Fridays.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.month.services import (
    month_deductions,
    month_without_pay,
)
from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from tests.mutation.italian_payroll_engine.absence.month.quota_builders import (
    CHAIN,
    days_off,
    month_terms,
)

_D = Decimal
_BY_22, _BY_26 = DailyDivisorMethod.BY_22, DailyDivisorMethod.BY_26


@pytest.mark.parametrize(
    ("method", "week", "days", "amount", "left"),
    [
        (_BY_26, None, 21, "2000.00", 6),
        (_BY_22, None, 18, "2009.09", 5),
        (_BY_22, 6, 21, "1890.91", 6),
    ],
)
def test_the_days_left_are_those_the_divisor_counts(
    method: DailyDivisorMethod, week: int | None, days: int, amount: str, left: int
) -> None:
    """Off to Friday the 24th: Saturday the 25th is a day for 26 or a week of six.

    2,600 - 6 x 100, 2,600 - 5 x 118.18 and 2,600 - 6 x 118.18.
    """
    terms = replace(month_terms(method), full_time_week_days=week)

    found = month_deductions((days_off(1, 24, days),), terms, lambda _: terms)

    assert found == {0: MonthDeduction(_D(amount), False, _D(2600), left)}


def test_the_absences_share_the_limit_by_what_each_deducts() -> None:
    """75.00 of the day the employer pays for a quarter, and 2,600.00.

    2,675.00 above the 2,600.00 of the month: 2,600 x 75 / 2,675 = 72.90.
    """
    events = (days_off(1, 1, 1, reason="visit"), days_off(2, 31, 26))

    terms = month_terms(share="0.25")
    found = month_deductions(events, terms, lambda _: terms)

    assert found == {
        0: MonthDeduction(_D("72.90"), False, _D(2600), 0),
        1: MonthDeduction(_D("2527.10"), False, _D(2600), 0),
    }


def test_a_week_of_five_adds_a_notice_and_no_amount() -> None:
    """26 to 30 October, with Saturday the 31st, the last day, not stated."""
    terms = month_terms(month=10)

    found = month_deductions((days_off(26, 30, 5, month=10),), terms, lambda _: terms)

    notice = found[0].notice
    assert notice is not None
    assert (
        "deduct 500.00, 6 days with the Saturdays would deduct 600.00, 100.00 more"
        in (notice.message)
    )
    assert found == {0: MonthDeduction(None, False, _D(2600), 22, notice=notice)}


def test_the_notice_stays_beside_an_amount_above_the_limit() -> None:
    """20 days and a week of five leave the 24th and the 31st: 2,600 - 200.

    2,500.00 of quotas share 2,400.00: 1,920.00 and 480.00, with the notice on
    the second.
    """
    events = (days_off(1, 23, 20, month=10), days_off(26, 30, 5, month=10))

    terms = month_terms(month=10)
    found = month_deductions(events, terms, lambda _: terms)

    notice = found[1].notice
    assert notice is not None
    assert found == {
        0: MonthDeduction(_D("1920.00"), False, _D(2600), 2),
        1: MonthDeduction(_D("480.00"), False, _D(2600), 2, notice=notice),
    }


def test_the_notice_never_says_more_than_the_month_deducts() -> None:
    """900.00 from Monday the 19th: ten days, and four hours of the 31st.

    The hours are 2,600 x 4 / 168 = 61.90 and leave the 31st 38.10: 861.90 in
    all, and the whole 900.00 with the two Saturdays.
    """
    terms = replace(
        month_terms(month=10),
        pay_chain=replace(CHAIN, base=_D(900)),
        employed=(date(2026, 10, 19), date(2026, 10, 31)),
    )
    late = AbsenceEvent(date(2026, 10, 31), _D(4))

    found = month_deductions(
        (days_off(19, 30, 10, month=10), late), terms, lambda _: terms
    )

    notice = found[0].notice
    assert notice is not None
    assert "deduct 861.90, 12 days with the Saturdays would deduct 900.00, 38.10" in (
        notice.message
    )
    assert found == {
        0: MonthDeduction(_D("811.66"), False, _D(900), 1, notice=notice),
        1: MonthDeduction(_D("50.24"), False, _D(900), 1),
    }


@pytest.mark.parametrize(
    ("excluded", "pay", "amount"),
    [((), "2860", "2750.00"), (("seniority",), "2600", "2500.00")],
)
def test_the_seniority_out_of_the_quota_pays_no_day(
    excluded: tuple[str, ...], pay: str, amount: str
) -> None:
    """260.00 of seniority: 110.00 a day with it, 100.00 when a clause omits it."""
    chain = replace(CHAIN, seniority=_D(260))
    terms = month_terms(base_excluded=excluded)
    terms = replace(terms, chain=chain, pay_chain=chain, month_chain=chain)

    found = month_deductions((days_off(1, 30, 26),), terms, lambda _: terms)

    assert (found[0].amount, found[0].month_pay) == (_D(amount), _D(pay))


@pytest.mark.parametrize(("week", "whole"), [(None, True), (5, True), (6, False)])
def test_a_saturday_left_out_is_a_day_of_a_week_of_six(
    week: int | None, *, whole: bool
) -> None:
    """All of July but Saturday the 11th, without pay due, at a twenty-second.

    2,600.00 by the ten and the twenty days of the two absences.
    """
    events = (days_off(1, 10, 8, unpaid=True), days_off(12, 31, 15, unpaid=True))
    terms = replace(month_terms(_BY_22), full_time_week_days=week)

    found = month_deductions(events, terms, lambda _: terms)

    settled = {
        0: MonthDeduction(_D("866.67"), True, _D(2600), 0),
        1: MonthDeduction(_D("1733.33"), True, _D(2600), 0),
    }
    assert (found == settled) is whole


_ALL_JULY = days_off(1, 31, 23, unpaid=True)


@pytest.mark.parametrize(
    ("events", "expected"),
    [
        ((_ALL_JULY,), True),
        ((days_off(1, 30, 22, unpaid=True),), False),
        ((days_off(1, 31, 23),), False),
        ((_ALL_JULY, BonusEvent(date(2026, 7, 1), _D(100), "bonus")), False),
        ((replace(_ALL_JULY, hourly_rate=_D(10)),), False),
        ((), False),
    ],
)
def test_a_month_without_pay_is_all_in_absences_without_pay(
    events: tuple[object, ...], *, expected: bool
) -> None:
    """Another event, a day left, a strike or the caller's rate pay something."""
    terms = month_terms()

    assert month_without_pay(events, terms) is expected
    assert month_without_pay(events, replace(terms, employed=None)) is False
