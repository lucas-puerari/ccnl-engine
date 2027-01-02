"""Sanità art. 44(4): 30 paid days per year shared by both parents, until age 3."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.public.child.handlers import (
    handle_public_absence,
)
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.public.rules import PublicPayer
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from tests.unit.italian_payroll_engine.absence.insured.public.builders import (
    BORN,
    NURSING,
    PAID_BY_CLAUSE,
    WEEK,
    clause,
    excluding,
    run_handler,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.public.models import EmployerPaidLeave

_RULE = clause(PublicLeave.CHILD_SICKNESS, max_days=30, child_age_years=3)
# The five elements of the Sanità nurse's monthly pay, each divided by 26.
_DAY = sum(map(Decimal, ("79.87", "3.38", "0.80", "2.96", "1.39")))


def _leave(
    born: date | None, before: int | None, *, two_days: bool = False
) -> AbsenceEvent:
    """Return a child sickness entry with the relevant family facts.

    Returns:
        The absence, regardless of how its stated hours are priced.
    """
    return AbsenceEvent(
        WEEK[0],
        Decimal(5),
        end_date=WEEK[1] if two_days else None,
        working_days=2 if two_days else 1,
        reason="child_sickness",
        child_born_on=born,
        child_paid_days_before=before,
    )


@pytest.mark.parametrize(
    ("born", "before", "is_paid"),
    [
        (BORN, 28, True),
        (BORN, 29, True),
        (BORN, 30, False),
        (date(2023, 3, 1), 0, False),
        (date(2023, 3, 2), 0, False),
        (date(2023, 3, 3), 0, True),
    ],
)
def test_only_days_before_the_birthday_and_within_the_allowance_are_paid(
    born: date,
    before: int,
    *,
    is_paid: bool,
) -> None:
    """A paid day keeps wages; an unpaid one loses a full quota, not five hours."""
    effect = run_handler(handle_public_absence, _leave(born, before), _RULE)
    (decision,) = effect.decisions
    assert decision.capability == "absence"
    assert (
        decision.inputs["first_day"]
        == decision.inputs["last_day"]
        == WEEK[0].isoformat()
    )
    assert decision.source == _RULE.provenance.location
    assert decision.rule == PAID_BY_CLAUSE
    assert decision.amount == 0
    assert decision.status is CalculationStatus.FINAL
    assert not effect.issues
    if is_paid:
        assert not effect.items
        assert decision.reason_code == "public_employer_pays"
        assert decision.inputs["days_paid"] == 1
    else:
        (deduction,) = effect.items
        assert deduction.amount == _DAY
        assert deduction.kind == "absence_deduction"
        assert decision.reason_code == "public_leave_unpaid"
        assert effect.cover is DayCover.NOBODY
        assert effect.tfr_delta == -_DAY
        assert effect.figurative_pay == _DAY


@pytest.mark.parametrize(
    "event",
    [_leave(BORN, 29, two_days=True), _leave(date(2023, 3, 3), 0, two_days=True)],
)
def test_a_single_entry_may_not_cross_the_paid_boundary(event: AbsenceEvent) -> None:
    """A leave with one paid day and one unpaid day must be entered separately."""
    with pytest.raises(InvalidInputError) as error:
        run_handler(handle_public_absence, event, _RULE)
    assert (error.value.feature, error.value.field) == (
        "absence",
        "AbsenceEvent.end_date",
    )
    assert str(error.value) == (
        "AbsenceEvent: the agreement pays 1 of the 2 days of the sickness of "
        "the child; state the others as an absence of their own"
    )


@pytest.mark.parametrize(
    ("born", "before", "fact"),
    [(None, 0, "child_born_on"), (BORN, None, "child_paid_days_before")],
)
def test_an_unknown_family_fact_blocks_the_provisional_deduction(
    born: date | None,
    before: int | None,
    fact: str,
) -> None:
    """The run deducts the day until both entitlement facts are stated."""
    effect = run_handler(handle_public_absence, _leave(born, before), _RULE)
    (item,) = effect.items
    assert item.amount == _DAY
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.fact, issue.blocks) == (
        "child_sickness_facts_unknown",
        "absence",
        fact,
        True,
    )
    assert (issue.status, issue.cause) == (
        CalculationStatus.INCOMPLETE,
        IssueCause.FACT,
    )
    assert f"(AbsenceEvent.{fact})" in issue.message


def test_a_missing_fact_keeps_the_notice_on_the_day() -> None:
    """Both are said: the deducted day is a reading and may even be paid."""
    effect = run_handler(
        handle_public_absence,
        _leave(None, 0),
        _RULE,
        public=PublicPayer(day_unsettled=True),
    )

    assert [issue.code for issue in effect.issues] == [
        "public_leave_day_unsettled",
        "child_sickness_facts_unknown",
    ]


@pytest.mark.parametrize("missing", ["clause", "quota"])
def test_without_pricing_terms_the_child_leave_posts_nothing(missing: str) -> None:
    """An unpaid child-sickness day needs the clause and a daily quota."""
    event = _leave(BORN, 30)
    if missing == "quota":
        effect = run_handler(handle_public_absence, event, _RULE, pay=None)
        code = "insured_absence_without_daily_quota"
    else:
        effect = run_handler(handle_public_absence, event)
        code = "public_leave_clause_unread"
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (code, "absence", True)


def test_a_stated_hourly_rate_selects_the_plain_absence() -> None:
    """The user's rate prices two hours, rather than charging a lost day."""
    event = AbsenceEvent(
        WEEK[0], Decimal(2), hourly_rate=Decimal(10), reason="child_sickness"
    )
    effect = run_handler(handle_public_absence, event, _RULE)
    (item,) = effect.items
    assert item.kind == "absence_deduction"
    assert item.amount == 2 * 10
    assert effect.figurative_pay == 0
    assert not effect.issues


def _rule_without(code: str) -> EmployerPaidLeave:
    return clause(
        PublicLeave.CHILD_SICKNESS,
        max_days=30,
        child_age_years=3,
        not_paid=excluding(code),
    )


def test_a_paid_day_leaves_out_the_allowance_not_paid() -> None:
    """Three days of 88.40, rounded by element, lose 87.79 / 26 x 3 = 10.13."""
    rule = _rule_without(NURSING)
    event = replace(_leave(BORN, 27), end_date=WEEK[2], working_days=3)
    effect = run_handler(handle_public_absence, event, rule)

    assert [(i.item_id, str(i.amount)) for i in effect.items] == [
        ("evt0_abs", "265.19"),
        ("evt0_own", "255.06"),
    ]
    assert [getattr(i, "absence_days", None) for i in effect.items] == [3, 3]
    assert effect.tfr_delta == effect.figurative_pay == 0
    assert effect.cover is DayCover.EMPLOYER
    (decision,) = effect.decisions
    assert (decision.capability, decision.reason_code, decision.rule) == (
        "absence",
        "public_employer_pays",
        PAID_BY_CLAUSE,
    )
    assert decision.source == rule.provenance.location
    assert decision.inputs["first_day"] == WEEK[0].isoformat()
    assert decision.inputs["last_day"] == WEEK[2].isoformat()
    assert not effect.issues


def test_a_worker_without_the_allowance_loses_nothing() -> None:
    """The decision alone, as in an agreement that leaves nothing out."""
    event = _leave(BORN, 28)

    effect = run_handler(handle_public_absence, event, _rule_without("risk"))

    assert not effect.items
    assert effect == run_handler(handle_public_absence, event, _RULE)


def test_an_allowance_not_paid_needs_the_daily_quota() -> None:
    """Without a quota its part of the day is not known: the run says so."""
    effect = run_handler(
        handle_public_absence, _leave(BORN, 28), _rule_without(NURSING), pay=None
    )

    assert not effect.items
    assert [(issue.code, issue.capability) for issue in effect.issues] == [
        ("insured_absence_without_daily_quota", "absence")
    ]


#: Forze di polizia, D.P.R. 39/2018 art. 8 c. 3: five working days a year.
_WORKING = clause(
    PublicLeave.CHILD_SICKNESS, max_days=5, child_age_years=3, working_days=True
)
_THIRD_BIRTHDAY = date(2023, 3, 3)


def _span(days: int, working: int | None, before: int, born: date) -> AbsenceEvent:
    return AbsenceEvent(
        WEEK[0],
        Decimal(5),
        end_date=WEEK[0] + timedelta(days=days - 1),
        working_days=working,
        reason="child_sickness",
        child_born_on=born,
        child_paid_days_before=before,
    )


@pytest.mark.parametrize(
    ("days", "working", "before", "paid"),
    [(7, 5, 0, 5), (3, 1, 4, 1), (1, 1, 3, 1)],
    ids=["a-week-is-five", "the-last-of-the-year", "a-day"],
)
def test_a_clause_of_working_days_leaves_the_others_out_of_the_count(
    days: int, working: int, before: int, paid: int
) -> None:
    """Seven calendar days hold five working ones, all paid."""
    event = _span(days, working, before, BORN)

    effect = run_handler(handle_public_absence, event, _WORKING)

    (decision,) = effect.decisions
    assert not effect.items
    assert not effect.issues
    assert decision.reason_code == "public_employer_pays"
    assert decision.inputs["days_paid"] == paid


def test_working_days_past_the_year_are_an_absence_of_their_own() -> None:
    """Two of the three working days are left, whatever the calendar ones."""
    with pytest.raises(InvalidInputError, match="pays 2 of the 3 days"):
        run_handler(handle_public_absence, _span(5, 3, 3, BORN), _WORKING)


@pytest.mark.parametrize(
    ("born", "before"), [(BORN, 5), (_THIRD_BIRTHDAY, 5), (date(2023, 3, 2), 0)]
)
def test_working_days_without_any_left_or_past_the_birthday_are_unpaid(
    born: date, before: int
) -> None:
    """With no paid day left, the birthday within the leave changes nothing."""
    effect = run_handler(handle_public_absence, _span(2, 2, before, born), _WORKING)

    assert [d.reason_code for d in effect.decisions] == ["public_leave_unpaid"]
    assert not effect.issues


def test_a_birthday_within_a_leave_of_working_days_splits_it() -> None:
    """How many working days come before the birthday is not known."""
    with pytest.raises(InvalidInputError) as error:
        run_handler(handle_public_absence, _span(2, 2, 4, _THIRD_BIRTHDAY), _WORKING)
    assert (error.value.feature, error.value.field) == (
        "absence",
        "AbsenceEvent.end_date",
    )
    assert str(error.value) == (
        "AbsenceEvent: the agreement pays the days before 2026-03-03; state those "
        "from it as an absence of their own"
    )


def test_working_days_not_stated_are_refused() -> None:
    """The calendar days are not taken for them."""
    with pytest.raises(InvalidInputError) as error:
        run_handler(handle_public_absence, _span(1, None, 0, BORN), _WORKING)
    assert (error.value.feature, error.value.field) == (
        "absence",
        "AbsenceEvent.working_days",
    )
    assert str(error.value) == (
        "AbsenceEvent: the agreement counts the working days of the sickness of a "
        "child: state working_days"
    )
