"""The days each suspension holds and the order they deduct in (July 2026)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import call, patch

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.room import rules
from italian_payroll_engine.absence.month.room.rules import (
    absence_method,
    absent_days,
    deduction_order,
    quota_days,
    quota_per_absent_day,
    suspended_days,
    whole_days,
)
from italian_payroll_engine.absence.month.rules import payable
from italian_payroll_engine.absence.policies import verified_rules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.allocation.rules import processing_order
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.integration.italian_payroll_engine.absence.month.test_services import _terms

_JULY = date(2026, 7, 1), date(2026, 7, 31)


def _d(*days: int) -> frozenset[date]:
    return frozenset(date(2026, 7, day) for day in days)


def _parental(first: int, last: int) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        date(2026, 7, first),
        date(2026, 7, last),
        date(2020, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
    )


def _sick(first: int, last: int) -> SicknessEpisode:
    return SicknessEpisode(f"s{first}", date(2026, 7, first), date(2026, 7, last))


_OFF = AbsenceEvent(
    date(2026, 7, 6), Decimal(16), end_date=date(2026, 7, 7), working_days=2
)
_RATED = AbsenceEvent(date(2026, 7, 9), Decimal(8), Decimal(10))
_PATERNITY = PaternityLeaveEvent((
    date(2026, 6, 30),
    date(2026, 7, 1),
    date(2026, 7, 6),
    date(2026, 7, 31),
))
_INJURY = WorkInjuryEvent(date(2026, 7, 1), date(2026, 7, 3))
_BONUS = BonusEvent(date(2026, 7, 1), Decimal(100), "bonus")


@pytest.mark.parametrize(
    ("event", "order", "days"),
    [
        (_sick(1, 3), 0, _d(1, 2, 3)),
        (_INJURY, 1, _d(2, 3)),
        (_PATERNITY, 1, _d(1, 6, 31)),
        (_parental(30, 31), 2, _d(30, 31)),
        (_OFF, 3, _d()),
        (_BONUS, None, _d()),
        (WorkInjuryEvent(date(2026, 6, 1), date(2026, 6, 3)), 1, _d()),
    ],
)
def test_order_and_days(
    event: object, order: int | None, days: frozenset[date]
) -> None:
    """The day of an injury is paid; the listed days of a paternity alone."""
    assert deduction_order(event) == order
    assert suspended_days(event, _JULY) == days


def test_the_days_beside_a_sickness() -> None:
    """The leave and the absence at the quota; not the sick days nor a rate."""
    events = (_sick(1, 3), replace(_RATED, working_days=1), _OFF, _parental(30, 31))
    assert absent_days(events, _JULY) == _d(6, 7, 30, 31)
    assert absent_days(events, None) == frozenset()


def test_the_absences_swap_places_and_the_others_keep_theirs() -> None:
    """Two parental leaves by their first day, the absences last, as given."""
    events = (_RATED, _parental(20, 21), _BONUS, _OFF, _parental(10, 11), _sick(1, 3))
    order = [index for index, _ in processing_order(events)]
    assert order == [5, 4, 2, 1, 0, 3]


def test_shared_injury_retention_keeps_the_events_in_date_order() -> None:
    """The injury uses the pool before a later sickness only with the option."""
    events = (_sick(6, 8), _BONUS, _INJURY, _sick(5, 5))
    assert [i for i, _ in processing_order(events)] == [3, 1, 0, 2]
    assert [i for i, _ in processing_order(events, shared_injury_pool=True)] == [
        2,
        1,
        3,
        0,
    ]


def test_the_method_is_the_one_of_the_unpaid_absences() -> None:
    """Lavoro domestico divides an absence by 26; without a month, nothing."""
    ccnl = load_ccnl("lavoro-domestico-convivente")
    terms = HourlyTerms(ccnl=ccnl, employed=_JULY)
    assert absence_method(terms) is DailyDivisorMethod.BY_26
    assert absence_method(replace(terms, employed=None)) is None
    assert absence_method(HourlyTerms(employed=_JULY)) is None


@pytest.mark.parametrize(
    ("ccnl_id", "expected"),
    [
        ("commercio-confcommercio", True),
        ("turismo-federalberghi", True),
        ("turismo-federalberghi-alberghi-minori", True),
        ("logistica-trasporto-confetra", False),
    ],
)
def test_the_clause_of_one_quota_for_each_day(ccnl_id: str, expected: bool) -> None:
    """Commercio art. 214 and Turismo art. 150 c. 2; Logistica has none."""
    terms = HourlyTerms(ccnl=load_ccnl(ccnl_id), employed=_JULY)
    assert quota_per_absent_day(terms) is expected
    assert not quota_per_absent_day(replace(terms, employed=None))
    assert not quota_per_absent_day(HourlyTerms(employed=_JULY))


def test_the_quota_counts_saturday_of_the_six_day_week() -> None:
    """The opening employment date selects the rule; Friday and Saturday count."""
    terms = replace(_terms(DailyDivisorMethod.BY_22), full_time_week_days=6)
    event = replace(_OFF, event_date=date(2026, 7, 3), end_date=date(2026, 7, 5))
    with (
        patch.object(rules, "verified_rules", wraps=verified_rules) as verified,
        patch.object(rules, "payable", wraps=payable) as counted,
    ):
        assert quota_days(event, terms) == (date(2026, 7, 3), date(2026, 7, 4))
        assert not quota_per_absent_day(terms)
    assert verified.call_args_list == [call(terms, _JULY[0])] * 2
    assert counted.call_args_list == [
        call((day,), DailyDivisorMethod.BY_26, 6) for day in event.days
    ]


def test_hourly_absence_keeps_every_date_for_its_wage_schedule() -> None:
    """An hours-only absence can cross a weekend, unlike a stated daily quota."""
    terms = _terms(DailyDivisorMethod.BY_22)
    event = AbsenceEvent(date(2026, 7, 3), Decimal(8), end_date=date(2026, 7, 5))
    assert quota_days(event, terms) == (
        date(2026, 7, 3),
        date(2026, 7, 4),
        date(2026, 7, 5),
    )


def test_an_absence_of_hours_holds_no_whole_day() -> None:
    """Hours alone leave the day worked; days stated, or no pay due, do not."""
    days = (date(2026, 7, 6), date(2026, 7, 7))
    assert whole_days(_OFF) == days
    assert whole_days(replace(_OFF, working_days=None)) == ()
    assert whole_days(replace(_OFF, working_days=None, no_pay_due=True)) == days
