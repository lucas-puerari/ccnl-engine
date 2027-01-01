"""The holidays a disciplinary suspension takes away, by the code of the day.

Turismo art. 127 c. 6 leaves the holidays of the article unpaid; 4 November
is of art. 128 and stays paid.  Suspended from 1 to 4 November 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.sunday_holiday.models import SundayHolidayPay
from italian_payroll_engine.compensation.sunday_holiday.suspension.rules import (
    owed_days,
    suspension_issue,
)
from italian_payroll_engine.events import AbsenceEvent, NightShiftEvent
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_ALL_SAINTS = ("11-01", date(2026, 11, 1))
_FOURTH = ("11-04", date(2026, 11, 4))
_FOUND = [_ALL_SAINTS, _FOURTH]
_SUSPENDED = "disciplinary_suspension"


def _clause(*unpaid: str) -> SundayHolidayPay:
    return SundayHolidayPay(
        holidays=("11-01", "11-04"),
        on_rest_day=True,
        unpaid_in_suspension=unpaid,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )


def _absence(reason: str | None, first: int = 1, last: int | None = 4) -> AbsenceEvent:
    end = None if last is None else date(2026, 11, last)
    return AbsenceEvent(date(2026, 11, first), Decimal(8), end_date=end, reason=reason)


@pytest.mark.parametrize(
    ("clause", "absence", "owed"),
    [
        (_clause("11-01"), _absence(_SUSPENDED), [_FOURTH]),
        (_clause("11-01", "11-04"), _absence(_SUSPENDED), []),
        (_clause("11-01"), _absence(_SUSPENDED, 1, None), [_FOURTH]),
        (_clause("11-01"), _absence(_SUSPENDED, 2, 4), _FOUND),
        (_clause("11-04"), _absence(_SUSPENDED, 1, 3), _FOUND),
        (_clause("11-04"), _absence(_SUSPENDED, 4, None), [_ALL_SAINTS]),
        (_clause("11-01"), _absence(None), _FOUND),
        (_clause("11-01"), _absence("child_sickness"), _FOUND),
        (_clause(), _absence(_SUSPENDED), _FOUND),
        (None, _absence(_SUSPENDED), _FOUND),
    ],
    ids=[
        "by-code",
        "both-codes",
        "one-day",
        "after-the-holiday",
        "before-the-holiday",
        "on-the-fourth",
        "no-reason",
        "another-reason",
        "no-codes",
        "no-clause",
    ],
)
def test_a_suspension_takes_the_listed_holidays(
    clause: SundayHolidayPay | None,
    absence: AbsenceEvent,
    owed: list[tuple[str, date]],
) -> None:
    """Only a listed code, on a day of an absence stated as a suspension."""
    events = (NightShiftEvent(date(2026, 11, 1), Decimal(10)), absence)
    assert owed_days(clause, _FOUND, events) == owed


@pytest.mark.parametrize("reason", ["unjustified_absence", "imputable_to_worker"])
def test_a_clause_may_name_other_absences(reason: str) -> None:
    """Commercio art. 157 names three; a clause of the suspension alone does not."""
    alone = _clause("11-01")
    named = alone.model_copy(update={"unpaid_reasons": (_SUSPENDED, reason)})
    events = (_absence(reason),)

    assert owed_days(named, _FOUND, events) == [_FOURTH]
    assert owed_days(named, _FOUND, (_absence(_SUSPENDED),)) == [_FOURTH]
    assert owed_days(alone, _FOUND, events) == _FOUND
    issue = suspension_issue(named, _FOUND, (_absence(None),), "cap")
    assert issue is not None
    assert f"of reason 'disciplinary_suspension' or '{reason}'; state" in issue.message


def test_an_absence_without_a_reason_has_a_notice() -> None:
    """The holiday stays paid and the notice asks for the reason."""
    issue = suspension_issue(_clause("11-01"), _FOUND, (_absence(None),), "cap")
    assert issue is not None
    assert (issue.code, issue.fact, issue.capability, issue.blocks) == (
        "holiday_absence_reason_unstated",
        "reason",
        "cap",
        False,
    )
    assert (issue.status.value, issue.cause.value if issue.cause else None) == (
        "provisional",
        "fact",
    )
    assert issue.message == (
        "the holiday of 2026-11-01 falls in an absence without a reason and is "
        "paid: the CCNL owes no holiday pay in an absence of reason "
        "'disciplinary_suspension'; state AbsenceEvent.reason if it is one"
    )
    both = suspension_issue(_clause("11-01", "11-04"), _FOUND, (_absence(None),), "cap")
    assert both is not None
    assert "of 2026-11-01, 2026-11-04 falls" in both.message


@pytest.mark.parametrize("reason", [_SUSPENDED, "child_sickness"])
def test_a_stated_reason_has_no_notice(reason: str) -> None:
    """Nothing is asked when the reason is known."""
    events = (_absence(reason),)
    assert suspension_issue(_clause("11-01"), _FOUND, events, "cap") is None
