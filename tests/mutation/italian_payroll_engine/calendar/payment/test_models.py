"""What a payment identifier accepts and how it refuses."""

from __future__ import annotations

from datetime import date
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.run.models import PayrollRunId
from tests.mutation.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable

_RUN = PayrollRunId.parse("2026-03-regular")


@pytest.mark.parametrize(
    ("build", "message", "field"),
    [
        (
            partial(PaymentId, _RUN, date(2026, 2, 28)),
            (
                "PaymentId.payment_date must be on or after the first day of the "
                "run month 2026-03-01; got datetime.date(2026, 2, 28)"
            ),
            "PaymentId.payment_date",
        ),
        (
            partial(PaymentId.parse, "2026-03-regular"),
            (
                "PaymentId must be a payment id such as "
                "'2026-12-regular@2027-01-13'; got '2026-03-regular'"
            ),
            "PaymentId",
        ),
        (
            partial(PaymentId.parse, "2026-03-regular@2026-03-32"),
            "PaymentId.payment_date must be an ISO date; got '2026-03-32'",
            "PaymentId.payment_date",
        ),
    ],
)
def test_a_payment_that_cannot_be_is_refused(
    build: Callable[[], object], message: str, field: str
) -> None:
    """The error names the part of the identifier and what it must be."""
    assert_refused(build, message, field, "payment")


def test_a_run_may_be_paid_on_the_first_day_of_its_month() -> None:
    """The first day of the run month is the earliest payment."""
    assert PaymentId.parse("2026-03-regular@2026-03-01") == PaymentId(
        _RUN, date(2026, 3, 1)
    )
