"""The extraordinary leave of art. 42 D.Lgs. 151/2001 an administration pays."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.public.extraordinary.handlers import (
    handle_public_extraordinary,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import ExtraordinaryLeaveEvent
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    WEEK,
    context,
    posted,
    run_handler,
)

_LAW = load_insured_absence_rates().extraordinary_leave


def _leave(last_pay: str | None) -> ExtraordinaryLeaveEvent:
    return ExtraordinaryLeaveEvent(
        date(2026, 2, 26),
        WEEK[-1],
        last_fixed_pay=None if last_pay is None else Decimal(last_pay),
    )


@pytest.mark.parametrize(
    ("last_pay", "paid"),
    [
        # 441.95 x 13/12.
        ("2298.21", "478.78"),
        # 57,836.96 / 1.238 / 12 = 3,893.17 a month, over 2,298.21.
        ("5000", "748.66"),
    ],
    ids=["last-pay", "ceiling"],
)
def test_the_leave_is_paid_on_the_last_pay(last_pay: str, paid: str) -> None:
    """From the 1st to the 6th of March; the whole pay leaves the TFS base."""
    found = posted(run_handler(handle_public_extraordinary, _leave(last_pay)))

    location = _LAW.provenance.location
    assert location is not None
    assert found.lines == [("abs", "441.95", "5"), ("own", paid, "6")]
    assert found.decision == (
        "extraordinary_leave",
        "public_employer_pays",
        "ccnl/sanita-aran:work_rules.insured_absence",
        paid,
    )
    assert found.inputs == {
        "first_day": "2026-03-01",
        "last_day": "2026-03-06",
        "deduction": "441.95",
        "paid": paid,
        "figurative_pay": "0",
    }
    assert found.source == location.section
    assert found.issues == []
    assert found.outside_tfr == Decimal("-441.95")
    assert found.figurative == 0


def test_a_last_pay_not_stated() -> None:
    """The pay of the run is taken, and the run asks for the last one."""
    effect = run_handler(handle_public_extraordinary, _leave(None))

    assert posted(effect).lines[1] == ("own", "478.78", "6")
    (issue,) = effect.issues
    assert (issue.code, issue.fact, issue.capability, issue.message) == (
        "extraordinary_last_pay_unknown",
        "last_fixed_pay",
        "extraordinary_leave",
        (
            "the administration pays the extraordinary leave on the last pay of fixed "
            "and continuous items (ExtraordinaryLeaveEvent.last_fixed_pay), which the "
            "leave does not state; the pay of the run is taken meanwhile"
        ),
    )


def test_a_year_without_a_ceiling() -> None:
    """441.95 x 5,000 / 2,298.21 x 13/12 = 1,041.63, uncapped, with an issue."""
    insured = context().insured
    assert insured is not None
    law = _LAW.model_copy(update={"yearly_totals": ()})
    rates = insured.rates.model_copy(update={"extraordinary_leave": law})

    effect = run_handler(handle_public_extraordinary, _leave("5000"), rates=rates)

    assert posted(effect).lines[1] == ("own", "1041.63", "6")
    (issue,) = effect.issues
    assert (issue.code, issue.fact, issue.message) == (
        "extraordinary_leave_ceiling_unknown",
        None,
        (
            "the bundle holds no yearly ceiling of the leave for 2026: the days are "
            "paid uncapped"
        ),
    )


def test_without_a_quota_or_a_month() -> None:
    """The leave is not posted, or refused in its own name."""
    event = _leave("2298.21")
    found = posted(run_handler(handle_public_extraordinary, event, pay=None))

    assert found.lines == []
    assert found.issues == [
        ("insured_absence_without_daily_quota", "extraordinary_leave")
    ]
    with pytest.raises(InvalidInputError) as error:
        run_handler(handle_public_extraordinary, event, employed=None)
    assert error.value.feature == "extraordinary_leave"
