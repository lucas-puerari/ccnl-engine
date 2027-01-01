"""The sick days of a month against its pay and its unpaid absences.

Payable days are counted as the proration counts them: by 26, Mondays to
Saturdays; by 30, a commercial month where day 31 counts as day 30; by the
hour, Mondays to Fridays.  February 2026 has 24 Mondays to Saturdays, March
2026 has 31 days, May 2026 ends on Sunday 31.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TypedDict

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent, WorkEvent
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.month.validators import (
    QUOTA_MISMATCH,
    WITH_UNPAID_ABSENCE,
    _posted_units,
    _quota_issue,
    check_absences_off_sick_days,
    month_issues,
)
from italian_payroll_engine.sickness.term.rules import (
    DailyQuota,
    SicknessTerms,
)


class _QuotaOptions(TypedDict, total=False):
    """Optional relationship between absence and sickness quotas."""

    one_quota: bool


_BY_26 = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26))
_BY_30 = DailyQuota(DailyDivisorMethod.BY_30, Decimal(30))
_HOURLY = DailyQuota(DailyDivisorMethod.BY_HOURLY, Decimal(166), Decimal("7.6"))
_EPISODE = SicknessEpisode("a", date(2026, 3, 2), date(2026, 3, 6))


def _days(first: date, last: date) -> frozenset[date]:
    return frozenset(first + timedelta(days=k) for k in range((last - first).days + 1))


def _terms(employed: tuple[date, date], quota: DailyQuota) -> SicknessTerms:
    return SicknessTerms(employed=employed, quota=quota)


def _codes(
    employed: tuple[date, date],
    quota: DailyQuota,
    sick: tuple[date, date],
    deducted: Decimal,
) -> list[str]:
    issues = month_issues((_EPISODE,), _terms(employed, quota), _days(*sick), deducted)
    return [i.code for i in issues]


_FEBRUARY = date(2026, 2, 1), date(2026, 2, 28)
_MARCH = date(2026, 3, 1), date(2026, 3, 31)
_MAY = date(2026, 5, 1), date(2026, 5, 31)
_HIRED_16_MARCH = date(2026, 3, 16), date(2026, 3, 31)


@pytest.mark.parametrize(
    ("employed", "quota", "sick", "deducted", "codes"),
    [
        (_FEBRUARY, _BY_26, _FEBRUARY, Decimal(24), [QUOTA_MISMATCH]),
        (
            _MARCH,
            _BY_30,
            (date(2026, 3, 1), date(2026, 3, 30)),
            Decimal(30),
            [QUOTA_MISMATCH],
        ),
        (_MAY, _BY_26, (date(2026, 5, 1), date(2026, 5, 30)), Decimal(26), []),
        (_MARCH, _BY_30, _MARCH, Decimal(30), []),
        (
            (date(2026, 2, 16), date(2026, 2, 28)),
            _BY_26,
            (date(2026, 2, 16), date(2026, 2, 28)),
            Decimal(12),
            [],
        ),
        (
            (date(2026, 3, 16), date(2026, 3, 31)),
            _HOURLY,
            (date(2026, 3, 16), date(2026, 3, 31)),
            Decimal("91.2"),
            [],
        ),
        (_MARCH, _BY_26, (date(2026, 3, 2), date(2026, 3, 6)), Decimal(5), []),
        (
            _HIRED_16_MARCH,
            _BY_30,
            (date(2026, 3, 16), date(2026, 3, 30)),
            Decimal(15),
            [QUOTA_MISMATCH],
        ),
        (_HIRED_16_MARCH, _BY_30, _HIRED_16_MARCH, Decimal(15), []),
    ],
    ids=[
        "february_by_26_leaves_pay",
        "day_31_by_30_left_unpaid",
        "sunday_31_not_payable",
        "whole_month_by_30",
        "partial_month_by_26",
        "partial_month_by_hour",
        "some_days",
        "partial_month_by_30_day_31_worked",
        "partial_month_by_30_all_sick",
    ],
)
def test_quota_mismatch(
    employed: tuple[date, date],
    quota: DailyQuota,
    sick: tuple[date, date],
    deducted: Decimal,
    codes: list[str],
) -> None:
    """A full month that leaves pay, or a worked day left unpaid, is an issue.

    16-28 February by 26 are 12 Mondays to Saturdays; 16-31 March by the
    hour 12 Mondays to Fridays of 7.6 hours, 91.2 hours; by 30, 16-31
    March are days 16 to 30 of the commercial month, 15 units, and so are
    16-30 March, though 31 March is worked.
    """
    assert _codes(employed, quota, sick, deducted) == codes


@pytest.mark.parametrize("pay_left", [False, True])
def test_cash_room_takes_precedence_over_the_units_of_a_covered_month(
    pay_left: bool,
) -> None:
    """All 24 February units are sick; only an actual cash residue is an issue."""
    sick = _days(*_FEBRUARY)
    terms = _terms(_FEBRUARY, _BY_26)
    issue = _quota_issue(_FEBRUARY, _BY_26, sick, Decimal(24), frozenset(), pay_left)
    assert (issue is not None) is pay_left
    issues = month_issues((_EPISODE,), terms, sick, Decimal(24), pay_left=pay_left)
    assert [i.code for i in issues] == ([QUOTA_MISMATCH] if pay_left else [])


def test_a_run_paid_by_the_hour_has_no_quota_mismatch() -> None:
    """No monthly pay is posted for the sick days of a worker paid by the hour.

    The whole of February sick, 160 of the 173 hours of the divisor: the
    same deduction by a monthly pay is a mismatch.
    """
    quota = DailyQuota(DailyDivisorMethod.BY_HOURLY, Decimal(173), Decimal(8))
    sick = _days(*_FEBRUARY)
    hourly = SicknessTerms(employed=_FEBRUARY, quota=quota, paid_by_the_hour=True)
    monthly = SicknessTerms(employed=_FEBRUARY, quota=quota)

    assert month_issues((_EPISODE,), hourly, sick, Decimal(160)) == ()
    assert [i.code for i in month_issues((_EPISODE,), monthly, sick, Decimal(160))] == [
        QUOTA_MISMATCH
    ]


@pytest.mark.parametrize(
    ("terms", "has_sick_days"),
    [
        (_terms(_MARCH, _BY_26), False),
        (SicknessTerms(), True),
        (SicknessTerms(employed=_MARCH), True),
    ],
    ids=["no_sick_days", "no_posted_month", "no_quota"],
)
def test_month_issues_require_sick_days_a_posted_month_and_a_quota(
    terms: SicknessTerms, has_sick_days: bool
) -> None:
    """A separately rated absence alone does not mix sickness and absence quotas."""
    absence = AbsenceEvent(date(2026, 3, 10), Decimal(8), Decimal("12.75"))
    events: tuple[WorkEvent, ...] = (_EPISODE, absence) if has_sick_days else (absence,)
    sick = _days(date(2026, 3, 2), date(2026, 3, 6)) if has_sick_days else frozenset()
    deducted = Decimal(5 if has_sick_days else 0)

    assert month_issues(events, terms, sick, deducted) == ()


def test_an_unpaid_absence_beside_sick_days_is_an_issue() -> None:
    """Hours at the caller's rate and days at the CCNL quota do not add up."""
    absence = AbsenceEvent(date(2026, 3, 10), Decimal(8), Decimal("12.75"))
    issues = month_issues(
        (_EPISODE, absence),
        _terms(_MARCH, _BY_26),
        _days(date(2026, 3, 2), date(2026, 3, 6)),
        Decimal(5),
    )
    (issue,) = issues
    assert (issue.code, issue.capability, issue.status, issue.cause) == (
        WITH_UNPAID_ABSENCE,
        "sickness",
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
    )


@pytest.mark.parametrize(
    ("first", "last"),
    [(date(2026, 3, 6), None), (date(2026, 3, 1), date(2026, 3, 2))],
    ids=["one_day", "range"],
)
def test_an_unpaid_absence_on_a_sick_day_is_rejected(
    first: date, last: date | None
) -> None:
    """A day cannot be both: 6 March and 1-2 March touch the 2-6 March episode."""
    absence = AbsenceEvent(first, Decimal(8), Decimal("12.75"), end_date=last)
    with pytest.raises(InvalidInputError) as raised:
        check_absences_off_sick_days((_EPISODE, absence))
    assert (raised.value.code, raised.value.field, raised.value.feature) == (
        "invalid_input",
        "AbsenceEvent.event_date",
        "sickness",
    )


def test_an_unpaid_absence_on_another_day_is_accepted() -> None:
    """9 March is not a day of the 2-6 March episode."""
    absence = AbsenceEvent(date(2026, 3, 9), Decimal(8), Decimal("12.75"))
    check_absences_off_sick_days((_EPISODE, absence))


def test_the_rest_of_the_worker_is_no_day_worked() -> None:
    """Rest on Monday: sick on every other day, nobody worked."""
    monday = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), rest_day=0)
    sick = frozenset(day for day in _days(*_FEBRUARY) if day.weekday() != 0)

    def issues(quota: DailyQuota) -> list[str]:
        found = month_issues((_EPISODE,), _terms(_FEBRUARY, quota), sick, Decimal(24))
        return [i.code for i in found]

    assert issues(_BY_26) == []
    assert issues(monday) == [QUOTA_MISMATCH]


def test_the_days_posted_leave_out_the_rest_of_the_worker() -> None:
    """Hired on Monday 16 March, sick to the end: 13 days posted and deducted."""
    monday = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), rest_day=0)
    assert _codes(_HIRED_16_MARCH, monday, _HIRED_16_MARCH, Decimal(13)) == []


def test_the_days_of_an_absence_at_the_quota_are_not_worked() -> None:
    """Sick 1 to 14 February by 26, absent the rest: no pay of days unworked.

    Without the absence the days from the 16th are worked; sick 26 days of
    March by 30 units and absent the last day, no worked day is left unpaid.
    """
    absent = _days(date(2026, 2, 15), date(2026, 2, 28))
    sick = _days(date(2026, 2, 1), date(2026, 2, 14))
    terms = _terms(_FEBRUARY, _BY_26)
    assert month_issues((_EPISODE,), terms, sick, Decimal(12), absent=absent) == ()
    left = month_issues(
        (_EPISODE,), terms, sick, Decimal(12), absent=absent, pay_left=True
    )
    assert [i.code for i in left] == [QUOTA_MISMATCH]
    assert (left[0].capability, left[0].status, left[0].cause) == (
        "sickness",
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
    )

    march = _days(date(2026, 3, 1), date(2026, 3, 30))
    by_30 = _terms(_MARCH, _BY_30)
    last = frozenset({date(2026, 3, 31)})
    assert month_issues((_EPISODE,), by_30, march, Decimal(30), absent=last) == ()
    other = frozenset({date(2026, 3, 30)})
    issues = month_issues((_EPISODE,), by_30, march, Decimal(30), absent=other)
    assert [i.code for i in issues] == [QUOTA_MISMATCH]


@pytest.mark.parametrize(
    ("one_quota", "codes"), [(None, []), (True, []), (False, [WITH_UNPAID_ABSENCE])]
)
def test_an_absence_at_the_ccnl_quota_counts_like_the_sickness(
    one_quota: bool | None, codes: list[str]
) -> None:
    """No issue on the quota of the sickness; one when the CCNL has two."""
    absence = AbsenceEvent(date(2026, 3, 10), Decimal(8), working_days=1)
    options: _QuotaOptions = {} if one_quota is None else {"one_quota": one_quota}
    issues = month_issues(
        (_EPISODE, absence),
        _terms(_MARCH, _BY_26),
        _days(date(2026, 3, 2), date(2026, 3, 6)),
        Decimal(5),
        **options,
    )
    assert [i.code for i in issues] == codes


@pytest.mark.parametrize(
    ("quota", "expected"), [(_BY_26, Decimal(14)), (_HOURLY, Decimal("91.2"))]
)
def test_partial_month_posts_units_in_the_quota_convention(
    quota: DailyQuota, expected: Decimal
) -> None:
    """16-31 March has 12 weekdays at 7.6 hours, or 14 days including Saturdays."""
    assert _posted_units(_HIRED_16_MARCH, quota) == expected


def test_a_worked_saturday_is_not_covered_by_sick_days() -> None:
    """Of 27 Mon-Sat days, 26 sick quota days leave Saturday 5 unpaid."""
    december = (date(2026, 12, 1), date(2026, 12, 31))
    before = SicknessEpisode("before", december[0], date(2026, 12, 4))
    after = SicknessEpisode("after", date(2026, 12, 6), december[1])
    sick = _days(*december) - {date(2026, 12, 5)}

    (issue,) = month_issues(
        (before, after), _terms(december, _BY_26), sick, Decimal(26)
    )
    assert (issue.code, issue.capability, issue.status) == (
        QUOTA_MISMATCH,
        "sickness",
        CalculationStatus.PROVISIONAL,
    )
    assert (
        "): a day is worked, yet the sick days deduct the whole pay;" in issue.message
    )
