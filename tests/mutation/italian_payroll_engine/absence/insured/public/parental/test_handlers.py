"""The parental leave of a public employee, by the day and by the hour.

Five days of 2,298.21 / 26 are 441.95; three hours of 1/156 are 44.20.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.parental.hourly.models import (
    ParentalHourlyClause,
)
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.public.parental.handlers import (
    handle_public_parental,
    handle_public_parental_hours,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    BORN,
    PAID_BY_CLAUSE,
    WEEK,
    clause,
    context,
    no_hourly_base,
    posted,
    run_handler,
    section,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue

_RULE = clause(PublicLeave.PARENTAL, max_days=30)
_ENDED = date(2025, 9, 1)
_SHIFTS = InpsSicknessBase(Decimal("2551.01"), Decimal(0))
_NO_QUOTA = "insured_absence_without_daily_quota"


def _days(
    before: int | None,
    taken: tuple[int, int, int] = (30, 30, 0),
    first: date = WEEK[0],
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        first,
        WEEK[-1],
        BORN,
        ParentalLeaveTaken(*taken),
        protection_ended_on=_ENDED,
        topped_up_days_before=before,
    )


#: Born in November 2024: the maternity can have ended in 2024 or in 2025, with
#: two or three months at 80%.
_UNKNOWN_END = replace(
    _days(30, (60, 60, 0)),
    child_born_on=date(2024, 11, 1),
    protection_ended_on=None,
)


def _hours(before: str | None, taken: int = 30) -> HourlyParentalLeaveEvent:
    """Return a day of leave in halves, and one of the month before.

    Returns:
        The leave: the hours of February belong to their run.
    """
    days = (date(2026, 2, 26), date(2026, 2, 27), *WEEK[:2])
    return HourlyParentalLeaveEvent(
        tuple(LeaveHours(day, Decimal("3.6")) for day in days),
        BORN,
        ParentalLeaveTaken(taken, taken, 0),
        Decimal("7.2"),
        protection_ended_on=_ENDED,
        topped_up_days_before=None if before is None else Decimal(before),
        local_hourly_agreement=False,
    )


def _inputs(paid: str, lost: str, off: str = "441.95", last: str = "06") -> object:
    return {
        "first_day": "2026-03-02",
        "last_day": f"2026-03-{last}",
        "deduction": off,
        "paid": paid,
        "figurative_pay": lost,
    }


@pytest.mark.parametrize(
    ("event", "paid", "lost"),
    [
        (_days(0, (0, 0, 0)), "441.95", "0.00"),
        (_days(25), "441.95", "0.00"),
        # Four days whole and one at 80%: 441.95 x 4.8 / 5.
        (_days(26), "424.27", "17.68"),
        (_days(30), "353.56", "88.39"),
        # 30% after the months at 80%.
        (_days(30, (90, 90, 0)), "132.59", "309.36"),
    ],
    ids=["first", "to-the-thirtieth", "four-left", "eighty", "thirty-per-cent"],
)
def test_the_days_whole_and_those_after(
    event: ParentalLeaveEvent, paid: str, lost: str
) -> None:
    """The TFS base keeps days paid in part; the credit fund takes the lost pay."""
    found = posted(run_handler(handle_public_parental, event, _RULE))

    assert found.lines == [("abs", "441.95", "5"), ("own", paid, "5")]
    assert found.decision == (
        "parental_leave",
        "public_employer_pays",
        PAID_BY_CLAUSE,
        paid,
    )
    assert found.inputs == _inputs(paid, lost)
    assert found.source == section(_RULE)
    assert found.outside_tfr == 0
    assert found.figurative == Decimal(lost)
    assert found.issues == []


def test_days_without_any_pay_leave_the_tfs_base() -> None:
    """Past nine months, the income above the limit: the five days are lost."""
    event = replace(
        _days(30, (90, 90, 90)), individual_income=Decimal(40000), prolonged=False
    )

    found = posted(run_handler(handle_public_parental, event, _RULE))

    assert found.lines == [("abs", "441.95", "5")]
    assert found.decision is not None
    assert found.decision[1] == "public_leave_unpaid"
    assert found.outside_tfr == Decimal("-441.95")
    assert found.figurative == Decimal("441.95")
    assert found.issues == []


def test_the_days_of_the_month_before_use_the_thirty() -> None:
    """From 26 February: three days there, six in March of which two whole.

    The 1st is a Sunday, not payable: 88.39 whole and four days at 80%.
    """
    event = _days(25, first=date(2026, 2, 26))

    found = posted(run_handler(handle_public_parental, event, _RULE))

    assert found.lines == [("abs", "441.95", "5"), ("own", "371.24", "6")]
    assert found.inputs["first_day"] == "2026-03-01"


def test_the_days_already_paid_not_stated() -> None:
    """None is paid whole, and the run asks for them."""
    found = posted(run_handler(handle_public_parental, _days(None), _RULE))

    assert found.lines[1] == ("own", "353.56", "5")
    assert found.issues == [("parental_top_up_history_unknown", "parental_leave")]


def test_the_prolongation_has_no_first_days() -> None:
    """Art. 33 D.Lgs. 151/2001: 30% of each day, whatever was paid before."""
    event = replace(_days(None, (0, 0, 0)), prolonged=True)

    found = posted(run_handler(handle_public_parental, event, _RULE))

    assert found.lines[1] == ("own", "132.59", "5")
    assert found.issues == []


@pytest.mark.parametrize(
    ("event", "codes"),
    [
        (_UNKNOWN_END, ["parental_protection_end_unknown"]),
        (_days(30, (90, 90, 90)), ["parental_income_unknown"]),
        (
            replace(_days(30, (90, 90, 90)), individual_income=Decimal(40000)),
            ["parental_prolongation_unstated"],
        ),
    ],
    ids=["cohort", "income", "prolongation"],
)
def test_the_facts_of_the_months_of_the_law(
    event: ParentalLeaveEvent, codes: list[str]
) -> None:
    """The run asks for them as for a private employee."""
    effect = run_handler(handle_public_parental, event, _RULE)

    assert [issue.code for issue in effect.issues] == codes


def _floor(issues: list[CalculationIssue]) -> str | None:
    found = [i for i in issues if i.code == "public_leave_statutory_floor"]
    for issue in found:
        assert not issue.blocks
        assert issue.capability == "parental_leave"
        assert (issue.status.value, str(issue.cause)) == ("provisional", "condition")
    return found[0].message if found else None


@pytest.mark.parametrize(
    ("before", "pay", "more"),
    [
        # 353.56 x (2,551.01 / 2,298.21 - 1).
        (30, "2551.01", "38.89"),
        # Two days at 80%: 141.42.
        (27, "2551.01", "15.56"),
        (25, "2551.01", None),
        (30, "2298.21", None),
        (30, "2298.22", "0.00"),
    ],
    ids=["five-days", "two-days", "whole-days", "same-pay", "a-cent-more"],
)
def test_the_notice_of_the_least_of_the_law(
    before: int, pay: str, more: str | None
) -> None:
    """Only the days after the first ones can be owed more."""
    base = InpsSicknessBase(Decimal(pay), Decimal(0))
    event = replace(_days(before), parental_base_pay=base)

    message = _floor(run_handler(handle_public_parental, event, _RULE).issues)

    expected = (
        f"the month before the leave has {pay} of pay, more than the 2298.21 of fixed "
        "pay the days are paid on: if the indemnity of the law, which holds the shift "
        "and variable pay, is the least due (art. 2 c. 2 D.Lgs. 151/2001), the days "
        f"after the first ones are owed up to {more} more"
    )
    assert message == (None if more is None else expected)


@pytest.mark.parametrize(
    ("before", "paid", "lost"),
    [
        ("0", "106.07", "0.00"),
        # The day of February takes the last one: 80% in March.
        ("29", "84.86", "21.21"),
        # Half a day is left in March: 90%.
        ("28.5", "95.46", "10.61"),
    ],
    ids=["whole", "past-the-thirty", "half-a-day-left"],
)
def test_the_hours_whole_and_those_after(before: str, paid: str, lost: str) -> None:
    """Two halves of 3.6 hours: 2,298.21 / 156 x 7.2 = 106.07."""
    effect = run_handler(handle_public_parental_hours, _hours(before), _RULE)

    found = posted(effect)
    assert found.lines == [("abs", "106.07", "7.2"), ("own", paid, "2")]
    assert found.decision == (
        "parental_leave",
        "public_employer_pays",
        PAID_BY_CLAUSE,
        paid,
    )
    assert found.inputs == _inputs(paid, lost, "106.07", "03")
    assert found.source == section(_RULE)
    assert found.outside_tfr == 0
    assert found.figurative == Decimal(lost)
    assert (found.issues, effect.limitations) == ([], ())


@pytest.mark.parametrize(
    ("before", "code", "reason", "status"),
    [
        (
            "0",
            "public_leave_hours_paid_whole",
            "public_leave_hours_paid_whole",
            CalculationStatus.FINAL,
        ),
        (
            "30",
            "parental_hours_underived",
            "public_leave_hours_unpriced",
            CalculationStatus.INCOMPLETE,
        ),
    ],
    ids=["whole", "in-part"],
)
def test_hours_whose_pay_is_not_known(
    before: str, code: str, reason: str, status: CalculationStatus
) -> None:
    """Paid whole they have a notice; paid in part they block the run.

    Of the 14.4 hours the 7.2 of February are of their own run.
    """
    event = _hours(before)
    effect = run_handler(
        handle_public_parental_hours, event, _RULE, ctx=no_hourly_base()
    )
    found = posted(effect)

    assert found.lines == []
    assert found.issues == [(code, "parental_leave")]
    assert found.decision == ("parental_leave", reason, PAID_BY_CLAUSE, "None")
    assert effect.decisions[0].status is status
    assert found.inputs == {
        "first_day": "2026-03-02",
        "last_day": event.hours[-1].day.isoformat(),
        "hours_not_priced": "7.2",
    }


def test_daily_quota_prices_hours_without_an_overtime_base() -> None:
    """Six hours at a 30-day quota cannot be priced at the overtime rate."""
    work = load_ccnl("universita-aran").work_rules
    assert work is not None
    assert work.parental_hourly is not None
    clause = ParentalHourlyClause.model_validate(work.parental_hourly.model_dump())
    event = replace(
        _hours("30"),
        hours=(LeaveHours(WEEK[0], Decimal(6)),),
        average_daily_hours=Decimal(6),
    )
    terms = context().insured
    assert terms is not None
    pay = terms.pay
    assert pay is not None
    effect = run_handler(
        handle_public_parental_hours,
        event,
        _RULE,
        ctx=no_hourly_base(),
        hourly_clause=clause,
    )
    daily = pay.monthly * (pay.quota.daily_hours or 1) / pay.quota.divisor
    expected = daily.quantize(Decimal("0.01"))
    assert [i.amount for i in effect.items if i.kind == "absence_deduction"] == [
        expected
    ]
    assert not any(i.code == "parental_hours_underived" for i in effect.issues)


def test_the_facts_of_the_hours() -> None:
    """The days already paid, the local agreement, the income, the least."""
    event = replace(_hours(None), local_hourly_agreement=None)
    past = replace(
        _hours("30"), taken=ParentalLeaveTaken(90, 90, 90), parental_base_pay=_SHIFTS
    )
    more = replace(_hours("30"), parental_base_pay=_SHIFTS)
    ended = replace(
        _hours("30", 60), child_born_on=date(2024, 11, 1), protection_ended_on=None
    )

    unknown, income, floor, cohort = (
        run_handler(handle_public_parental_hours, e, _RULE).issues
        for e in (event, past, more, ended)
    )

    assert [i.code for i in unknown] == [
        "parental_top_up_history_unknown",
        "parental_hourly_agreement_unknown",
    ]
    assert [i.code for i in income] == ["parental_income_unknown"]
    assert [i.code for i in cohort] == ["parental_protection_end_unknown"]
    message = _floor(floor)
    assert message is not None
    # 84.86 x 0.11.
    assert message.endswith("are owed up to 9.33 more")


def test_a_ccnl_whose_rule_on_the_hours_is_not_recorded() -> None:
    """The limitation of the private leave applies."""
    effect = run_handler(
        handle_public_parental_hours, _hours("0"), _RULE, hourly_clause=None
    )

    assert not effect.limitations
    (notice,) = (
        i for i in effect.issues if i.code == "parental_hourly_general_criterion"
    )
    assert not notice.blocks


@pytest.mark.parametrize("by_the_hour", [False, True], ids=["days", "hours"])
def test_without_a_clause_a_quota_or_a_month(*, by_the_hour: bool) -> None:
    """Nothing is posted, or the leave is refused in its own name."""
    handler = handle_public_parental_hours if by_the_hour else handle_public_parental
    event = _hours("0") if by_the_hour else _days(0)
    other = clause(PublicLeave.MATERNITY)

    unread = posted(run_handler(handler, event, other))
    no_quota = posted(run_handler(handler, event, _RULE, pay=None))

    assert unread.issues == [("public_leave_clause_unread", "parental_leave")]
    assert no_quota.issues == [(_NO_QUOTA, "parental_leave")]
    assert (unread.lines, no_quota.lines) == ([], [])
    with pytest.raises(InvalidInputError) as error:
        run_handler(handler, event, _RULE, employed=None)
    assert error.value.feature == "parental_leave"
