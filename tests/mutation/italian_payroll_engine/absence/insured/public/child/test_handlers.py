"""The sickness of the child of a public employee, on 2,298.21 a month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.public.child.handlers import (
    handle_public_absence,
)
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.types import present
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    BORN,
    PAID_BY_CLAUSE,
    WEEK,
    clause,
    context,
    posted,
    run_handler,
    section,
)

_RULE = clause(PublicLeave.CHILD_SICKNESS, max_days=30, child_age_years=3)
_LEAVE = AbsenceEvent(
    WEEK[0],
    Decimal(36),
    end_date=WEEK[-1],
    working_days=5,
    no_pay_due=False,
    suspends_accrual=False,
    reason="child_sickness",
    child_born_on=BORN,
    child_paid_days_before=0,
)


@pytest.mark.parametrize(
    ("born", "before"),
    [(BORN, 0), (BORN, 25), (date(2023, 3, 7), 0)],
    ids=["first", "to-the-thirtieth", "to-the-eve-of-the-birthday"],
)
def test_the_days_the_clause_pays(born: date, before: int) -> None:
    """Nothing is taken off: the decision says so."""
    event = replace(_LEAVE, child_born_on=born, child_paid_days_before=before)

    effect = run_handler(handle_public_absence, event, _RULE)

    found = posted(effect)
    assert found.lines == []
    assert found.decision == ("absence", "public_employer_pays", PAID_BY_CLAUSE, "0")
    assert found.inputs == {
        "first_day": "2026-03-02",
        "last_day": "2026-03-06",
        "days_paid": "5",
    }
    assert found.source == section(_RULE)
    assert effect.decisions[0].status.value == "final"
    assert effect.decisions[0].rule_version == present(context().insured).rule_version
    assert found.issues == []


@pytest.mark.parametrize(
    ("born", "before"),
    [(BORN, 30), (BORN, 31), (date(2023, 3, 2), 0)],
    ids=["past-the-thirty", "over", "third-birthday"],
)
def test_the_days_without_pay(born: date, before: int) -> None:
    """The five days are taken off; the credit fund stays on them."""
    event = replace(_LEAVE, child_born_on=born, child_paid_days_before=before)

    found = posted(run_handler(handle_public_absence, event, _RULE))

    assert found.lines == [("abs", "441.95", "5")]
    assert found.decision == ("absence", "public_leave_unpaid", PAID_BY_CLAUSE, "0")
    assert found.inputs == {
        "first_day": "2026-03-02",
        "last_day": "2026-03-06",
        "deduction": "441.95",
        "paid": "0",
        "figurative_pay": "441.95",
    }
    assert found.source == section(_RULE)
    assert (found.outside_tfr, found.figurative) == (
        Decimal("-441.95"),
        Decimal("441.95"),
    )
    assert found.issues == []


@pytest.mark.parametrize(
    ("born", "before", "paid"),
    [(BORN, 26, 4), (BORN, 29, 1), (date(2023, 3, 6), 0, 4)],
    ids=["four-left", "one-left", "birthday-on-the-last-day"],
)
def test_a_leave_paid_in_part_is_refused(born: date, before: int, paid: int) -> None:
    """The days past the limit are another absence."""
    event = replace(_LEAVE, child_born_on=born, child_paid_days_before=before)

    with pytest.raises(InvalidInputError) as error:
        run_handler(handle_public_absence, event, _RULE)

    assert str(error.value).endswith(
        f"AbsenceEvent: the agreement pays {paid} of the 5 days of the sickness of "
        "the child; state the others as an absence of their own"
    )
    assert (error.value.field, error.value.feature) == (
        "AbsenceEvent.end_date",
        "absence",
    )


@pytest.mark.parametrize(
    ("born", "before", "facts"),
    [
        (None, 0, ["child_born_on"]),
        (BORN, None, ["child_paid_days_before"]),
        (None, None, ["child_born_on", "child_paid_days_before"]),
    ],
    ids=["birth", "days", "both"],
)
def test_a_fact_not_stated(
    born: date | None, before: int | None, facts: list[str]
) -> None:
    """The days are taken off meanwhile, and the run asks for the fact."""
    event = replace(_LEAVE, child_born_on=born, child_paid_days_before=before)

    effect = run_handler(handle_public_absence, event, _RULE)

    assert posted(effect).lines == [("abs", "441.95", "5")]
    assert [
        (i.code, i.fact, i.capability, i.status.value, i.cause, i.message)
        for i in effect.issues
    ] == [
        (
            "child_sickness_facts_unknown",
            fact,
            "absence",
            "incomplete",
            "fact",
            (
                "the agreement pays a number of days a year of the sickness of a "
                "child, up to a birthday: state the birth of the child and the days "
                f"of the year already paid to the two parents (AbsenceEvent.{fact}); "
                "the leave is deducted meanwhile"
            ),
        )
        for fact in facts
    ]


def test_without_a_clause_or_a_quota() -> None:
    """Neither posts a line."""
    other = clause(PublicLeave.MATERNITY)
    unpaid = replace(_LEAVE, child_paid_days_before=30)

    unread = posted(run_handler(handle_public_absence, _LEAVE, other))
    no_quota = posted(run_handler(handle_public_absence, unpaid, _RULE, pay=None))

    assert unread.issues == [("public_leave_clause_unread", "absence")]
    assert no_quota.issues == [("insured_absence_without_daily_quota", "absence")]
    assert (unread.lines, no_quota.lines) == ([], [])


@pytest.mark.parametrize(
    "event",
    [replace(_LEAVE, hourly_rate=Decimal(10)), replace(_LEAVE, reason=None)],
    ids=["rate-of-the-caller", "another-absence"],
)
def test_any_other_absence_is_deducted_as_ever(event: AbsenceEvent) -> None:
    """36 hours at 10.00, or five days of the ordinary absence."""
    event = replace(event, child_born_on=None, child_paid_days_before=None)

    found = run_handler(handle_public_absence, event, _RULE)

    amounts = [str(item.amount) for item in found.items]
    assert amounts == ["360.00" if event.hourly_rate else "441.96"]
    assert found.figurative_pay == 0
