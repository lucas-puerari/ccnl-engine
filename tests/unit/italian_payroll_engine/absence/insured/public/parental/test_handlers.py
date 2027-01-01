"""The administration replaces lost pay at the contract or statutory share."""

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
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.public.builders import (
    BORN,
    WEEK,
    clause,
    no_hourly_base,
    run_handler,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.event.handlers import EventEffect

_RULE = clause(PublicLeave.PARENTAL, max_days=30)
_END = date(2025, 9, 1)
# One 1/26 quota: the tabellare and four fixed elements rounded separately.
_DAY = sum(map(Decimal, ("79.87", "3.38", "0.80", "2.96", "1.39")))
# 3.6 hours at the ordinary hourly quota: 2298.21 / 156 * 3.6.
_HALF_DAY = Decimal("53.04")


def _day(
    before: int | None, *, parental_base_pay: InpsSicknessBase | None = None
) -> ParentalLeaveEvent:
    """Return a March leave with the first 30 statutory days used.

    Returns:
        The one-day request with the stated contract history and facts.
    """
    return ParentalLeaveEvent(
        WEEK[0],
        WEEK[0],
        BORN,
        ParentalLeaveTaken(30, 30, 0),
        protection_ended_on=_END,
        topped_up_days_before=before,
        parental_base_pay=parental_base_pay,
    )


def _hours(
    before: Decimal | None, *, local_hourly_agreement: bool | None = False
) -> HourlyParentalLeaveEvent:
    """Return half a day of March parental leave.

    Returns:
        The hourly request with the stated contract history and facts.
    """
    return HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 2, 27), Decimal("3.6")),
            LeaveHours(WEEK[0], Decimal("3.6")),
        ),
        BORN,
        ParentalLeaveTaken(30, 30, 0),
        Decimal("7.2"),
        protection_ended_on=_END,
        topped_up_days_before=before,
        local_hourly_agreement=local_hourly_agreement,
    )


@pytest.mark.parametrize(
    ("before", "share", "history_block"),
    [(29, "1", False), (30, "0.8", False), (31, "0.8", False), (None, "0.8", True)],
)
def test_daily_top_up_ends_at_thirty(
    before: int | None,
    share: str,
    *,
    history_block: bool,
) -> None:
    """The thirtieth day is whole, then 80%; missing history cannot grant full pay."""
    effect = run_handler(handle_public_parental, _day(before), _RULE)
    paid = _DAY * Decimal(share)
    assert [item.amount for item in effect.items] == [_DAY, paid]
    assert effect.tfr_delta == 0
    assert effect.figurative_pay == _DAY - paid
    (decision,) = effect.decisions
    assert (
        decision.inputs["first_day"]
        == decision.inputs["last_day"]
        == WEEK[0].isoformat()
    )
    assert decision.source == _RULE.provenance.location
    assert [(issue.code, issue.blocks) for issue in effect.issues] == (
        [("parental_top_up_history_unknown", True)] if history_block else []
    )


@pytest.mark.parametrize("difference", [-1, 0, 1])
def test_statutory_floor_compares_previous_theoretical_pay(difference: int) -> None:
    """At or below current fixed pay there is no statutory-floor notice."""
    monthly = Decimal("2298.21")
    base = InpsSicknessBase(monthly + difference, Decimal(0))
    effect = run_handler(
        handle_public_parental, _day(30, parental_base_pay=base), _RULE
    )
    paid = _DAY * Decimal("0.8")
    assert [item.amount for item in effect.items] == [_DAY, paid]
    if difference > 0:
        (issue,) = effect.issues
        # 70.72 * 1.00 / 2298.21 = 0.03077, rounded to cents.
        assert issue.message.endswith("are owed up to 0.03 more")
        assert (issue.code, issue.blocks) == ("public_leave_statutory_floor", False)
    else:
        assert not effect.issues


@pytest.mark.parametrize(
    ("handle", "event"),
    [
        (handle_public_parental, _day(0)),
        (handle_public_parental_hours, _hours(Decimal(0))),
    ],
)
@pytest.mark.parametrize("missing", ["clause", "quota"])
def test_missing_pricing_inputs_block(
    handle: Callable[..., EventEffect],
    event: object,
    missing: str,
) -> None:
    """Neither a missing clause nor a missing daily quota falls back to INPS."""
    if missing == "clause":
        effect = run_handler(handle, event)
        code = "public_leave_clause_unread"
    else:
        effect = run_handler(handle, event, _RULE, pay=None)
        code = "insured_absence_without_daily_quota"
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        code,
        "parental_leave",
        True,
    )


@pytest.mark.parametrize(
    ("before", "share"),
    [("29", "1"), ("29.25", "0.9"), ("29.5", "0.8")],
)
def test_hourly_top_up_uses_fractional_entitlement(before: str, share: str) -> None:
    """With a quarter day left, half the hours are paid whole and half at 80%."""
    effect = run_handler(handle_public_parental_hours, _hours(Decimal(before)), _RULE)
    paid = (_HALF_DAY * Decimal(share)).quantize(Decimal("0.01"))
    assert [item.amount for item in effect.items] == [_HALF_DAY, paid]
    assert effect.figurative_pay == _HALF_DAY - paid
    assert effect.tfr_delta == 0
    assert not effect.issues
    assert not effect.limitations


@pytest.mark.parametrize("whole", [True, False])
def test_typical_hours_without_a_rate(*, whole: bool) -> None:
    """Unpriced hours leave the decision without an amount, even when paid whole."""
    event = _hours(Decimal(0 if whole else 30))
    effect = run_handler(
        handle_public_parental_hours, event, _RULE, ctx=no_hourly_base()
    )
    assert not effect.items
    (issue,) = effect.issues
    assert issue.code == (
        "public_leave_hours_paid_whole" if whole else "parental_hours_underived"
    )
    assert issue.blocks is not whole
    (decision,) = effect.decisions
    assert decision.inputs["hours_not_priced"] == Decimal("3.6")
    assert decision.amount is None


def test_daily_hourly_clause_does_not_need_an_overtime_base() -> None:
    """A daily-quota clause prices six hours as 2298.21 / 26 = 88.39."""
    work = present(load_ccnl("universita-aran").work_rules)
    quota = ParentalHourlyClause.model_validate(
        present(work.parental_hourly).model_dump()
    )
    effect = run_handler(
        handle_public_parental_hours,
        replace(
            _hours(Decimal(30)),
            hours=(LeaveHours(WEEK[0], Decimal(6)),),
            average_daily_hours=Decimal(6),
        ),
        _RULE,
        ctx=no_hourly_base(),
        hourly_clause=quota,
    )
    assert [item.amount for item in effect.items] == [
        Decimal("88.39"),
        Decimal("70.71"),
    ]
    assert not effect.issues


def test_unstated_agreement_and_history_are_two_blocking_facts() -> None:
    """The statutory share can be priced but both facts are needed to finalize it."""
    effect = run_handler(
        handle_public_parental_hours, _hours(None, local_hourly_agreement=None), _RULE
    )
    assert [(issue.code, issue.fact, issue.blocks) for issue in effect.issues] == [
        ("parental_top_up_history_unknown", "topped_up_days_before", True),
        ("parental_hourly_agreement_unknown", "local_hourly_agreement", True),
    ]
