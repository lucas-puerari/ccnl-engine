"""Local rules for maternity, paternity, permits and violence leave."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.handlers import _handle_maternity_leave
from italian_payroll_engine.absence.insured.permit.handlers import (
    _handle_disability_permit,
)
from italian_payroll_engine.absence.insured.permit.inputs import InsuredPermitKind
from italian_payroll_engine.absence.insured.public.handlers import (
    by_payer,
    handle_public_permit,
    handle_public_span,
    handle_public_violence,
)
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.public.rules import PublicPayer
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    LeaveHours,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.pay_item.models import (
    AbsenceDeduction,
    AbsenceIntegrationItem,
)
from tests.unit.italian_payroll_engine.absence.insured.public.builders import (
    NURSING,
    WEEK,
    clause,
    context,
    excluding,
    no_hourly_base,
    posted,
    run_handler,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.absence.insured.public.models import EmployerPaidLeave
    from italian_payroll_engine.event.handlers import EventEffect

_SUNDAY = date(2026, 3, 1)
_MATERNITY = MaternityLeaveEvent(_SUNDAY, WEEK[0])
_PATERNITY = PaternityLeaveEvent(WEEK[:1])
_PERMIT = DisabilityPermitEvent(WEEK[:1])
_VIOLENCE = GenderViolenceLeaveEvent(WEEK[:1])


def _deduction(days: int) -> Decimal:
    """Compute each Sanità element's 1/26 quota, rounding subtotals once.

    Returns:
        The sum of the rounded elements for the days taken.
    """
    monthly = ("2076.58", "87.79", "20.77", "76.92", "36.15")
    return sum(
        (
            (Decimal(value) * days / 26).quantize(Decimal("0.01"), ROUND_HALF_UP)
            for value in monthly
        ),
        Decimal(0),
    )


_DAY = _deduction(1)


@pytest.mark.parametrize(
    ("leave", "event", "calendar_days"),
    [(PublicLeave.MATERNITY, _MATERNITY, 2), (PublicLeave.PATERNITY, _PATERNITY, 1)],
)
def test_span_pays_the_clause_on_a_payable_day(
    leave: PublicLeave,
    event: MaternityLeaveEvent | PaternityLeaveEvent,
    calendar_days: int,
) -> None:
    """Sunday counts in maternity duration but not in her deduction."""
    rule = clause(leave, share=Decimal("0.5"))
    effect = run_handler(handle_public_span, event, rule)

    debit, credit = effect.items
    assert isinstance(debit, AbsenceDeduction)
    assert isinstance(credit, AbsenceIntegrationItem)
    assert (debit.amount, credit.amount) == (_DAY, _DAY / 2)
    assert debit.absence_days == 1
    assert credit.absence_days == calendar_days
    (decision,) = effect.decisions
    assert decision.capability == leave.value
    assert (
        decision.inputs["first_day"]
        == (_SUNDAY if calendar_days == 2 else WEEK[0]).isoformat()
    )
    assert decision.inputs["last_day"] == WEEK[0].isoformat()
    assert decision.source == rule.provenance.location


@pytest.mark.parametrize(
    ("handle", "event", "leave"),
    [
        (handle_public_span, _MATERNITY, PublicLeave.MATERNITY),
        (handle_public_permit, _PERMIT, PublicLeave.DISABILITY_PERMITS),
        (handle_public_violence, _VIOLENCE, PublicLeave.GENDER_VIOLENCE),
    ],
)
@pytest.mark.parametrize("missing", ["clause", "quota"])
def test_missing_pricing_rule_blocks_the_leave(
    handle: Callable[..., EventEffect], event: object, leave: PublicLeave, missing: str
) -> None:
    """Only a matching clause and daily quota allow the administration to post."""
    if missing == "clause":
        effect = run_handler(handle, event, clause(PublicLeave.PARENTAL, max_days=30))
        code = "public_leave_clause_unread"
    else:
        effect = run_handler(handle, event, clause(leave), pay=None)
        code = "insured_absence_without_daily_quota"

    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (code, leave.value, True)


@pytest.mark.parametrize(
    ("handle", "event", "leave", "hours_code"),
    [
        (
            handle_public_permit,
            DisabilityPermitEvent(WEEK[:1], hours=(LeaveHours(WEEK[1], Decimal(2)),)),
            PublicLeave.DISABILITY_PERMITS,
            "disability_permit_hours_underived",
        ),
        (
            handle_public_violence,
            GenderViolenceLeaveEvent(WEEK[:1], (LeaveHours(WEEK[1], Decimal(2)),)),
            PublicLeave.GENDER_VIOLENCE,
            "gender_violence_hours_underived",
        ),
    ],
)
@pytest.mark.parametrize("share", [Decimal(1), Decimal("0.5")])
@pytest.mark.parametrize("priced", [True, False])
def test_a_day_and_two_hours_keep_their_own_units(
    handle: Callable[..., EventEffect],
    event: object,
    leave: PublicLeave,
    hours_code: str,
    share: Decimal,
    *,
    priced: bool,
) -> None:
    """Two hours cost 2298.21 / 156 * 2 = 29.46.

    Without an hourly base, only a full share is safe.
    """
    effect = run_handler(
        handle,
        event,
        clause(leave, share=share),
        ctx=None if priced else no_hourly_base(),
    )
    debit, credit = effect.items
    assert isinstance(debit, AbsenceDeduction)
    assert isinstance(credit, AbsenceIntegrationItem)
    hourly = Decimal("29.46") if priced else Decimal(0)
    assert (debit.amount, credit.amount) == (_DAY + hourly, (_DAY + hourly) * share)
    assert debit.absence_days == (3 if priced or share == 1 else 1)
    assert credit.absence_days == 1
    (decision,) = effect.decisions
    assert decision.source == clause(leave).provenance.location
    if priced:
        assert not effect.issues
    else:
        (issue,) = effect.issues
        whole = share == 1
        assert (issue.code, issue.capability, issue.blocks) == (
            "public_leave_hours_paid_whole" if whole else hours_code,
            leave.value,
            not whole,
        )
        assert issue.message.startswith("2 hours") is whole
        assert decision.inputs["hours_not_priced"] == 2
        assert (decision.status, decision.reason_code) == (
            (CalculationStatus.FINAL, "public_leave_hours_paid_whole")
            if whole
            else (CalculationStatus.INCOMPLETE, "public_leave_hours_unpriced")
        )


@pytest.mark.parametrize("count", [2, 3])
def test_marriage_accepts_the_clause_duration(count: int) -> None:
    """A three-calendar-day limit includes the Sunday, which costs nothing."""
    days = tuple(_SUNDAY + timedelta(days=n) for n in range(count))
    event = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)
    effect = run_handler(
        handle_public_permit, event, clause(PublicLeave.MARRIAGE, max_days=3)
    )
    debit, credit = effect.items
    assert debit.amount == credit.amount == _deduction(count - 1)
    assert isinstance(credit, AbsenceIntegrationItem)
    assert credit.absence_days == count


@pytest.mark.parametrize("limit", [None, 120])
@pytest.mark.parametrize("headroom", [Decimal(2), Decimal("1.5")])
def test_violence_counts_an_hourly_entry_as_half_a_day(
    limit: int | None, headroom: Decimal
) -> None:
    """One day and one hourly entry may fill, but not exceed, the law or clause."""
    event = GenderViolenceLeaveEvent(
        WEEK[:1],
        (LeaveHours(WEEK[1], Decimal(2)),),
        days_taken_before=Decimal(limit or 90) - headroom,
    )
    rule = clause(
        PublicLeave.GENDER_VIOLENCE, **({} if limit is None else {"max_days": limit})
    )
    effect = run_handler(handle_public_violence, event, rule)
    assert [item.amount for item in effect.items] == [_DAY + Decimal("29.46")] * 2
    assert not effect.issues


@pytest.mark.parametrize(
    ("handle", "event", "rule", "field", "message"),
    [
        (
            handle_public_permit,
            DisabilityPermitEvent(WEEK[:4], kind=InsuredPermitKind.MARRIAGE),
            clause(PublicLeave.MARRIAGE, max_days=3),
            "DisabilityPermitEvent.days",
            "DisabilityPermitEvent.days: a marriage leave is of 3 consecutive days",
        ),
        *[
            (
                handle_public_violence,
                GenderViolenceLeaveEvent(
                    WEEK[:1],
                    (LeaveHours(WEEK[1], Decimal(2)),),
                    days_taken_before=Decimal(limit - 1),
                ),
                clause(PublicLeave.GENDER_VIOLENCE, **values),
                "GenderViolenceLeaveEvent.days",
                (
                    f"GenderViolenceLeaveEvent: {limit}.5 days of the leave are past "
                    f"the {limit} the administration pays"
                ),
            )
            for limit, values in ((90, {}), (120, {"max_days": 120}))
        ],
    ],
)
def test_the_first_excess_day_is_refused(
    handle: Callable[..., EventEffect],
    event: object,
    rule: EmployerPaidLeave,
    field: str,
    message: str,
) -> None:
    """Reject the excess in the event's days field, with the applicable limit."""
    with pytest.raises(InvalidInputError) as error:
        run_handler(handle, event, rule)
    assert (error.value.field, str(error.value)) == (field, message)
    assert error.value.feature == (
        "disability_permits"
        if field.startswith("Disability")
        else "gender_violence_leave"
    )


_TWO_HOURS = (LeaveHours(WEEK[1], Decimal(2)),)


@pytest.mark.parametrize(
    ("handle", "event", "leave", "deducted", "paid"),
    [
        (handle_public_span, _MATERNITY, PublicLeave.MATERNITY, "88.40", "85.02"),
        (handle_public_span, _PATERNITY, PublicLeave.PATERNITY, "88.40", "85.02"),
        (
            handle_public_permit,
            DisabilityPermitEvent(WEEK[:1], hours=_TWO_HOURS),
            PublicLeave.DISABILITY_PERMITS,
            "117.86",
            "113.35",
        ),
        (
            handle_public_violence,
            GenderViolenceLeaveEvent(WEEK[:1], _TWO_HOURS),
            PublicLeave.GENDER_VIOLENCE,
            "117.86",
            "113.35",
        ),
    ],
)
def test_an_allowance_not_paid_stays_deducted(
    handle: Callable[..., EventEffect],
    event: object,
    leave: PublicLeave,
    deducted: str,
    paid: str,
) -> None:
    """87.79 of 2,298.21 is 3.38 of a day of 88.40 and 1.13 of 29.46 for two hours.

    The TFS and the credit fund lose nothing: the leave is paid whole.
    """
    effect = run_handler(handle, event, clause(leave, not_paid=excluding(NURSING)))

    assert [str(item.amount) for item in effect.items] == [deducted, paid]
    assert effect.tfr_delta == effect.figurative_pay == 0
    assert not effect.issues


@pytest.mark.parametrize(
    ("handle", "event", "leave", "code"),
    [
        (
            handle_public_permit,
            DisabilityPermitEvent((), hours=_TWO_HOURS),
            PublicLeave.DISABILITY_PERMITS,
            "disability_permit_hours_underived",
        ),
        (
            handle_public_violence,
            GenderViolenceLeaveEvent((), _TWO_HOURS),
            PublicLeave.GENDER_VIOLENCE,
            "gender_violence_hours_underived",
        ),
    ],
)
def test_hours_without_a_price_are_not_whole_with_an_allowance_not_paid(
    handle: Callable[..., EventEffect], event: object, leave: PublicLeave, code: str
) -> None:
    """The hours cost the worker the allowance: without a price the run blocks."""
    rule = clause(leave, not_paid=excluding(NURSING))

    effect = run_handler(handle, event, rule, ctx=no_hourly_base())

    assert [(issue.code, issue.blocks) for issue in effect.issues] == [(code, True)]


@pytest.mark.parametrize(
    ("private", "public", "event"),
    [
        (_handle_disability_permit, handle_public_permit, _PERMIT),
        (_handle_maternity_leave, handle_public_span, _MATERNITY),
    ],
)
def test_the_administration_pays_what_inps_pays_elsewhere(
    private: Callable[..., EventEffect],
    public: Callable[..., EventEffect],
    event: object,
) -> None:
    """The nurse keeps her 88.40; the clerk of a shop has the INPS item."""
    handle = by_payer(private, public)
    shop = context("commercio-confcommercio", "4")

    paid = handle(event, context())
    insured = handle(event, shop)

    assert [str(item.amount) for item in paid.items] == [str(_DAY)] * 2
    assert "maternity_item" in {item.kind for item in insured.items}
    assert posted(insured) == posted(private(event, shop))


@pytest.mark.parametrize(
    ("handle", "event", "leave"),
    [
        (handle_public_span, _PATERNITY, PublicLeave.PATERNITY),
        (handle_public_permit, _PERMIT, PublicLeave.DISABILITY_PERMITS),
        (handle_public_violence, _VIOLENCE, PublicLeave.GENDER_VIOLENCE),
    ],
)
def test_a_leave_of_march_is_refused_in_april(
    handle: Callable[..., EventEffect], event: object, leave: PublicLeave
) -> None:
    """The error names the leave, so the caller knows which event to move."""
    with pytest.raises(InvalidInputError) as error:
        run_handler(handle, event, clause(leave), ctx=context(month=4))

    assert (error.value.feature, error.value.field) == (
        leave.value,
        type(event).__name__,
    )


def test_only_the_days_and_hours_of_the_month_are_paid() -> None:
    """31 March is paid, 1 April not; of 2 + 2 + 2 hours, the 4 of March.

    2,298.21 / 156 x 4 is 58.93, and the day is 88.40.
    """
    event = GenderViolenceLeaveEvent(
        (date(2026, 3, 31), date(2026, 4, 1)),
        tuple(
            LeaveHours(day, Decimal(2)) for day in (date(2026, 2, 27), WEEK[0], WEEK[1])
        ),
    )

    effect = run_handler(
        handle_public_violence, event, clause(PublicLeave.GENDER_VIOLENCE)
    )

    assert [str(item.amount) for item in effect.items] == ["147.33"] * 2
    assert [getattr(item, "absence_days", None) for item in effect.items] == [5, 1]


def test_hours_without_a_price_keep_the_notice_on_the_day() -> None:
    """Both are said: the day is a reading, the hours have no amount."""
    effect = run_handler(
        handle_public_permit,
        DisabilityPermitEvent(WEEK[:1], hours=_TWO_HOURS),
        clause(PublicLeave.DISABILITY_PERMITS, share=Decimal("0.5")),
        ctx=no_hourly_base(),
        public=PublicPayer(day_unsettled=True),
    )

    assert [issue.code for issue in effect.issues] == [
        "public_leave_day_unsettled",
        "disability_permit_hours_underived",
    ]
