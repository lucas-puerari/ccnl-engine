"""The daily rests of the first year, hours of work for the pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.public.rest.handlers import (
    handle_public_rest,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import LeaveHours, NursingRestEvent
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    BORN,
    WEEK,
    no_hourly_base,
    posted,
    run_handler,
)

#: The hour of February belongs to its run.
_RESTS = NursingRestEvent(
    (
        LeaveHours(date(2026, 2, 27), Decimal(1)),
        *(LeaveHours(day, Decimal(2)) for day in WEEK),
    ),
    BORN,
)


def test_the_hours_are_taken_off_and_paid_whole() -> None:
    """2,298.21 / 156 x 10 = 147.32, on five days; no clause is asked."""
    found = posted(run_handler(handle_public_rest, _RESTS))

    law = load_insured_absence_rates().nursing_rest.provenance.location
    assert law is not None
    assert found.lines == [("abs", "147.32", "10"), ("own", "147.32", "5")]
    assert found.decision == (
        "nursing_rests",
        "public_employer_pays",
        "ccnl/sanita-aran:work_rules.insured_absence",
        "147.32",
    )
    assert found.inputs == {
        "first_day": "2026-03-02",
        "last_day": "2026-03-06",
        "deduction": "147.32",
        "paid": "147.32",
        "figurative_pay": "0",
    }
    assert found.source == law.section
    assert found.issues == []
    assert found.outside_tfr == 0
    assert found.figurative == 0


def test_hours_of_unknown_value_leave_the_month_whole() -> None:
    """No line and no amount, and a notice: what is taken off is paid back."""
    found = posted(run_handler(handle_public_rest, _RESTS, ctx=no_hourly_base()))

    assert found.lines == []
    assert found.issues == [("public_leave_hours_paid_whole", "nursing_rests")]
    assert found.decision is not None
    assert found.decision[1] == "public_leave_hours_paid_whole"
    assert found.decision[3] == "None"
    assert found.inputs == {
        "first_day": "2026-03-02",
        "last_day": "2026-03-06",
        "hours_not_priced": "10",
    }


def test_without_a_quota_or_a_month() -> None:
    """The rests are not posted, or refused in their own name."""
    found = posted(run_handler(handle_public_rest, _RESTS, pay=None))

    assert found.lines == []
    assert found.issues == [("insured_absence_without_daily_quota", "nursing_rests")]
    with pytest.raises(InvalidInputError) as error:
        run_handler(handle_public_rest, _RESTS, employed=None)
    assert error.value.feature == "nursing_rests"
