"""Which absences suspend a notice, and the days they take out of it.

Assofarm art. 43: twenty days from Monday 16 March 2026 end on 4 April.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.termination.notice.absences import rules as absences
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.types import (
    NoticeAbsence,
    NoticeStart,
)
from italian_payroll_engine.termination.notice.workdays.rules import period_of

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.termination.notice.models import NoticeRules

_D = TerminationCause.DISMISSAL
_FERIE = (date(2026, 3, 2), date(2026, 3, 3))
_INJURY = (date(2026, 3, 9), date(2026, 3, 10))


@pytest.mark.parametrize(
    ("named", "expected"),
    [
        (NoticeAbsence.FERIE, (_FERIE,)),
        (NoticeAbsence.INJURY, (_INJURY,)),
    ],
)
def test_only_the_absences_the_ccnl_names_suspend(
    named: NoticeAbsence,
    expected: tuple[tuple[date, date], ...],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ferie and work injuries are read together, and kept apart."""
    monkeypatch.setattr(absences, "notice_spans", lambda _: ((_FERIE,), (_INJURY,)))
    period = SimpleNamespace(ended_by=_D)
    ctx = cast(
        "RunContext",
        SimpleNamespace(request=SimpleNamespace(employment_period=period)),
    )
    rules = cast(
        "NoticeRules",
        SimpleNamespace(suspended_on=(_D,), suspended_by=(named,)),
    )

    assert absences.notice_absences(ctx, rules) == expected


@pytest.mark.parametrize(
    ("spans", "last", "absent"),
    [
        (((date(2026, 4, 4), date(2026, 4, 4)),), date(2026, 4, 5), 1),
        (
            (
                (date(2026, 3, 20), date(2026, 3, 24)),
                (date(2026, 4, 10), date(2026, 4, 11)),
            ),
            date(2026, 4, 9),
            5,
        ),
    ],
    ids=["on_the_last_day", "one_after_the_new_end"],
)
def test_the_absent_days_are_those_up_to_the_new_end(
    spans: tuple[tuple[date, date], ...], last: date, absent: int
) -> None:
    """An absence on the last day moves it; one after the end counts nothing."""
    band = NoticeBand(levels=("4",), causes=(_D,), days=20)
    period = period_of(
        band, date(2026, 3, 15), NoticeStart.FIRST_OR_SIXTEENTH, None, None
    )

    moved = absences.suspended(period, spans)

    assert (moved.first_day, moved.last_day, moved.absent_days) == (
        date(2026, 3, 16),
        last,
        absent,
    )


def test_unpaid_absences_suspend_by_their_own_days() -> None:
    """A single day, and a span to its stated end."""
    events = (
        AbsenceEvent(date(2026, 3, 20), Decimal(16), end_date=date(2026, 3, 23)),
        AbsenceEvent(date(2026, 3, 5), Decimal(8)),
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                employment_period=SimpleNamespace(ended_by=_D), events=events
            )
        ),
    )
    rules = cast(
        "NoticeRules",
        SimpleNamespace(suspended_on=(_D,), suspended_by=(NoticeAbsence.UNPAID,)),
    )

    assert absences.notice_absences(ctx, rules) == (
        (date(2026, 3, 5), date(2026, 3, 5)),
        (date(2026, 3, 20), date(2026, 3, 23)),
    )
