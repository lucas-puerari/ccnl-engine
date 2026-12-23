"""The day an exit in probation is paid to, and the notice without the fact.

Autoscuole art. 5 c. 5: to the 15th for an end by the 15th, to the end of the
month after it; the longest probation is six months.
"""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.probation_exit.rules import paid_until, probation_unknown
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.employment.period.inputs import EmploymentPeriod

_WORK = load_ccnl("autoscuole-unasca").work_rules
assert _WORK is not None
_CLAUSE = _WORK.probation_exit
assert _CLAUSE is not None
_HIRED = date(2026, 1, 12)


@pytest.mark.parametrize(
    ("ended", "until", "paid"),
    [
        (date(2026, 2, 1), date(2026, 4, 12), date(2026, 2, 15)),
        (date(2026, 2, 15), date(2026, 4, 12), date(2026, 2, 15)),
        (date(2026, 2, 16), date(2026, 4, 12), date(2026, 2, 28)),
        (date(2026, 3, 31), date(2026, 3, 31), date(2026, 3, 31)),
        (date(2026, 3, 31), date(2026, 3, 30), None),
        (date(2026, 3, 31), None, None),
    ],
    ids=["first", "fifteenth", "sixteenth", "last-day", "after-it", "unstated"],
)
def test_the_day_paid_to(ended: date, until: date | None, paid: date | None) -> None:
    """The 15th or the end of the month, within the probation alone."""
    period = EmploymentPeriod(_HIRED, ended, probation_until=until)
    assert paid_until(_CLAUSE, period, ended) == paid


def test_only_the_month_of_the_end_is_extended() -> None:
    """Not a CCNL without the clause, an employment not ended or not tracked."""
    ended = date(2026, 2, 10)
    period = EmploymentPeriod(_HIRED, ended, probation_until=date(2026, 4, 12))
    going_on = EmploymentPeriod(_HIRED, None, probation_until=date(2026, 4, 12))
    assert paid_until(None, period, ended) is None
    assert paid_until(_CLAUSE, None, ended) is None
    assert paid_until(_CLAUSE, going_on, date(2026, 1, 31)) is None


def test_an_exit_within_six_months_asks_for_the_probation() -> None:
    """11 July is the last day of the six months from 12 January."""
    ended = date(2026, 7, 11)
    issue = probation_unknown(_CLAUSE, EmploymentPeriod(_HIRED, ended), ended)
    assert issue is not None
    assert issue.code == "probation_exit_unknown"
    assert issue.capability == "base_salary"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "probation_until"
    assert issue.blocks is False
    assert issue.message == (
        "the CCNL pays an employment ended during the probation to the half "
        "or to the end of the month: the run pays the days employed; state "
        "EmploymentPeriod.probation_until if the worker was on probation"
    )


def test_no_notice_when_nothing_is_missing() -> None:
    """After six months, with the probation, without an end or the clause."""
    late, early = date(2026, 7, 12), date(2026, 2, 10)
    stated = EmploymentPeriod(_HIRED, early, probation_until=date(2026, 1, 31))
    assert probation_unknown(_CLAUSE, EmploymentPeriod(_HIRED, late), late) is None
    assert probation_unknown(_CLAUSE, stated, early) is None
    assert probation_unknown(_CLAUSE, EmploymentPeriod(_HIRED), early) is None
    assert probation_unknown(_CLAUSE, None, early) is None
    assert probation_unknown(None, EmploymentPeriod(_HIRED, early), early) is None
