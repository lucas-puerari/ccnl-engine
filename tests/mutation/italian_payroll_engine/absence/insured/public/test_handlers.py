"""The leaves an administration pays: maternity, paternity, permits, violence.

2,298.21 / 26 is 88.3927 a day and / 156 is 14.7321 an hour.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.absence.insured.permit.inputs import InsuredPermitKind
from italian_payroll_engine.absence.insured.public.handlers import (
    handle_public_permit,
    handle_public_span,
    handle_public_violence,
)
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    LeaveHours,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    PAID_BY_CLAUSE,
    WEEK,
    clause,
    no_hourly_base,
    posted,
    run_handler,
    section,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.event.handlers import EventEffect

_PARTIAL = Decimal("0.8")
_MONDAY = date(2026, 3, 9)
_MATERNITY = MaternityLeaveEvent(date(2026, 2, 25), WEEK[-1])
_PATERNITY = PaternityLeaveEvent((date(2026, 2, 27), *WEEK[:2]))
_PERMITS = DisabilityPermitEvent(
    (date(2026, 2, 27), *WEEK[:2]),
    hours=(LeaveHours(date(2026, 2, 26), Decimal(1)), LeaveHours(_MONDAY, Decimal(3))),
)
_VIOLENCE = GenderViolenceLeaveEvent(
    (date(2026, 2, 27), *WEEK[:2]),
    (LeaveHours(date(2026, 2, 26), Decimal(1)), LeaveHours(_MONDAY, Decimal(3))),
)
_LEAVES: dict[PublicLeave, tuple[Callable[..., EventEffect], Any]] = {
    PublicLeave.MATERNITY: (handle_public_span, _MATERNITY),
    PublicLeave.PATERNITY: (handle_public_span, _PATERNITY),
    PublicLeave.DISABILITY_PERMITS: (handle_public_permit, _PERMITS),
    PublicLeave.GENDER_VIOLENCE: (handle_public_violence, _VIOLENCE),
}


@pytest.mark.parametrize(
    ("leave", "first", "last", "lines"),
    [
        # From the 1st, a Sunday, to the 6th: five payable days of six.
        (PublicLeave.MATERNITY, 1, 6, (("441.95", "5"), ("353.56", "6"))),
        (PublicLeave.PATERNITY, 2, 3, (("176.79", "2"), ("141.43", "2"))),
        # Two days and three hours: 176.79 + 44.20, 141.43 + 35.36.
        (PublicLeave.DISABILITY_PERMITS, 2, 9, (("220.99", "5"), ("176.79", "2"))),
        (PublicLeave.GENDER_VIOLENCE, 2, 9, (("220.99", "5"), ("176.79", "2"))),
    ],
    ids=["maternity", "paternity", "permits", "violence"],
)
def test_the_days_of_the_month_at_the_share_of_the_clause(
    leave: PublicLeave, first: int, last: int, lines: tuple[tuple[str, str], ...]
) -> None:
    """The days of February are of its run; 80% is paid back."""
    handler, event = _LEAVES[leave]
    rule = clause(leave, share=_PARTIAL)

    found = posted(run_handler(handler, event, rule))

    assert found.lines == [("abs", *lines[0]), ("own", *lines[1])]
    assert found.decision == (
        leave.value,
        "public_employer_pays",
        PAID_BY_CLAUSE,
        lines[1][0],
    )
    assert found.inputs == {
        "first_day": date(2026, 3, first).isoformat(),
        "last_day": date(2026, 3, last).isoformat(),
        "deduction": lines[0][0],
        "paid": lines[1][0],
        "figurative_pay": "0",
    }
    assert found.source == section(rule)
    assert found.issues == []
    assert found.outside_tfr == 0
    assert found.figurative == 0


@pytest.mark.parametrize("leave", _LEAVES)
def test_a_leave_without_its_clause(leave: PublicLeave) -> None:
    """The clause of another leave does not pay it."""
    handler, event = _LEAVES[leave]
    others = [clause(other) for other in _LEAVES if other is not leave]

    found = posted(run_handler(handler, event, *others))

    assert (found.lines, found.decision) == ([], None)
    assert found.issues == [("public_leave_clause_unread", leave.value)]


@pytest.mark.parametrize("leave", _LEAVES)
def test_a_leave_without_a_daily_quota(leave: PublicLeave) -> None:
    """The month has no pay to divide: nothing is posted."""
    handler, event = _LEAVES[leave]

    found = posted(run_handler(handler, event, clause(leave), pay=None))

    assert (found.lines, found.decision) == ([], None)
    assert found.issues == [("insured_absence_without_daily_quota", leave.value)]


@pytest.mark.parametrize("leave", _LEAVES)
def test_a_leave_out_of_the_run(leave: PublicLeave) -> None:
    """A run without monthly pay refuses it, in the name of the leave."""
    handler, event = _LEAVES[leave]

    with pytest.raises(InvalidInputError, match="must be passed to the run") as error:
        run_handler(handler, event, clause(leave), employed=None)

    assert error.value.feature == leave.value


def _fifteen_days(extra: int = 0) -> DisabilityPermitEvent:
    """Return a marriage leave from 25 February 2026.

    Returns:
        The leave: 1-11 March, nine payable days, are of the run.
    """
    first = date(2026, 2, 25)
    days = tuple(first + timedelta(days=n) for n in range(15 + extra))
    return DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)


_MEDICAL = DisabilityPermitEvent(
    (), hours=(LeaveHours(_MONDAY, Decimal("1.5")),), kind=InsuredPermitKind.MEDICAL
)
_OTHER_LAWS = {
    PublicLeave.MARRIAGE: (_fifteen_days(), {"max_days": 15}),
    PublicLeave.MEDICAL: (_MEDICAL, {}),
}


@pytest.mark.parametrize(
    ("leave", "lines"),
    [
        # Nine days of each element: 718.82 + 30.39 + 7.19 + 26.63 + 12.51, at 80%.
        (PublicLeave.MARRIAGE, (("795.54", "9"), ("636.43", "11"))),
        # 14.7321 x 1.5 = 22.10.
        (PublicLeave.MEDICAL, (("22.10", "1.5"), ("17.68", "0"))),
    ],
    ids=["marriage", "medical"],
)
def test_the_permits_of_another_law_have_their_own_clause(
    leave: PublicLeave, lines: tuple[tuple[str, str], ...]
) -> None:
    """That on L. 104/1992 does not pay them, theirs does."""
    event, limit = _OTHER_LAWS[leave]
    rule = clause(leave, share=_PARTIAL, **limit)
    whole = clause(PublicLeave.DISABILITY_PERMITS)

    paid = posted(run_handler(handle_public_permit, event, whole, rule))
    unread = posted(run_handler(handle_public_permit, event, whole))

    assert paid.lines == [("abs", *lines[0]), ("own", *lines[1])]
    assert paid.issues == []
    assert unread.lines == []
    assert unread.issues == [("public_leave_clause_unread", "disability_permits")]


def test_a_marriage_leave_longer_than_its_clause() -> None:
    """The sixteenth calendar day is refused, in the name of the field."""
    rule = clause(PublicLeave.MARRIAGE, max_days=15)

    with pytest.raises(InvalidInputError) as error:
        run_handler(handle_public_permit, _fifteen_days(1), rule)

    assert str(error.value) == (
        "DisabilityPermitEvent.days: a marriage leave is of 15 consecutive days"
    )
    assert error.value.field == "DisabilityPermitEvent.days"
    assert error.value.feature == "disability_permits"


@pytest.mark.parametrize(
    ("leave", "code"),
    [
        (PublicLeave.DISABILITY_PERMITS, "disability_permit_hours_underived"),
        (PublicLeave.GENDER_VIOLENCE, "gender_violence_hours_underived"),
    ],
    ids=["permits", "violence"],
)
def test_hours_whose_pay_is_not_known(leave: PublicLeave, code: str) -> None:
    """Paid whole they have a notice; paid in part they block the run.

    The decision states the two days, 176.79, and the three hours without an
    amount; the hour of February is of its run.
    """
    handler, event = _LEAVES[leave]
    ctx = no_hourly_base()

    whole = posted(run_handler(handler, event, clause(leave), ctx=ctx))
    part = posted(run_handler(handler, event, clause(leave, share=_PARTIAL), ctx=ctx))

    assert whole.lines == [("abs", "176.79", "5"), ("own", "176.79", "2")]
    assert whole.issues == [("public_leave_hours_paid_whole", leave.value)]
    assert whole.decision == (
        leave.value,
        "public_leave_hours_paid_whole",
        PAID_BY_CLAUSE,
        "None",
    )
    assert whole.inputs == {
        "first_day": "2026-03-02",
        "last_day": "2026-03-09",
        "deduction": "176.79",
        "paid": "176.79",
        "figurative_pay": "0",
        "hours_not_priced": "3",
    }
    assert part.lines == [("abs", "176.79", "2"), ("own", "141.43", "2")]
    assert part.issues == [(code, leave.value)]
    assert part.decision == (
        leave.value,
        "public_leave_hours_unpriced",
        PAID_BY_CLAUSE,
        "None",
    )
    assert part.inputs == {**whole.inputs, "paid": "141.43"}


@pytest.mark.parametrize(
    ("limits", "before", "limit"),
    [({}, "88.5", 90), ({"max_days": 120}, "118.5", 120)],
    ids=["law", "clause"],
)
def test_the_days_of_the_violence_leave(
    limits: dict[str, int], before: str, limit: int
) -> None:
    """A day and an hourly half fill the leave; half a day more is refused."""
    rule = clause(PublicLeave.GENDER_VIOLENCE, **limits)
    half = (LeaveHours(_MONDAY, Decimal("3.6")),)

    def leave(taken: str) -> GenderViolenceLeaveEvent:
        days = WEEK[:1]
        return GenderViolenceLeaveEvent(days, half, days_taken_before=Decimal(taken))

    # 88.40 for the day, its five elements rounded apart, and 53.04 for 3.6 hours.
    found = posted(run_handler(handle_public_violence, leave(before), rule))
    assert found.lines == [("abs", "141.44", "4.6"), ("own", "141.44", "1")]

    past = str(Decimal(before) + Decimal("0.5"))
    with pytest.raises(InvalidInputError) as error:
        run_handler(handle_public_violence, leave(past), rule)
    assert str(error.value).endswith(
        f"GenderViolenceLeaveEvent: {limit}.5 days of the leave are past the "
        f"{limit} the administration pays"
    )
    assert error.value.field == "GenderViolenceLeaveEvent.days"
    assert error.value.feature == "gender_violence_leave"
