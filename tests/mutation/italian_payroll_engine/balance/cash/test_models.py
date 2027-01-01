"""What a tax-year cash state refuses, and how it says so."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall
from tests.mutation.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable

_JANUARY = PaymentId.parse("2026-01-regular@2026-01-27")
_FEBRUARY = PaymentId.parse("2026-02-regular@2026-02-27")
_MARCH = PaymentId.parse("2026-03-regular@2026-03-27")
_APRIL_EARLY = PaymentId.parse("2026-04-regular@2026-04-01")
_CARRIED = EmploymentObligations(
    deferred_shortfall=(
        DeferredShortfall(2027, date(2027, 12, 1), date(2027, 12, 1), Decimal(10)),
    )
)


@pytest.mark.parametrize(
    ("build", "message", "field"),
    [
        (
            partial(TaxCashState, payments=(_JANUARY,)),
            "TaxCashState.payments requires a tax_year",
            "TaxCashState.payments",
        ),
        (
            partial(TaxCashState, 2026, (_JANUARY, _FEBRUARY), _JANUARY),
            (
                "conguaglio '2026-01-regular@2026-01-27' must be the last payment "
                "of the tax year that takes a withholding slot"
            ),
            "TaxCashState.conguaglio",
        ),
        (
            partial(TaxCashState, 2026, obligations=_CARRIED),
            (
                "obligations include one opened in 2027, after the tax year of "
                "the state (2026)"
            ),
            "TaxCashState.obligations",
        ),
        (
            partial(TaxCashState, 2026, (_JANUARY, _JANUARY)),
            (
                "payment '2026-01-regular@2026-01-27': run '2026-01-regular' is "
                "already paid in this tax year; a retry of a payment must open "
                "with the state before it"
            ),
            "TaxCashState.payments",
        ),
        (
            partial(
                TaxCashState(2026, (_JANUARY, _FEBRUARY, _MARCH)).check_next_payment,
                PaymentId.parse("2026-01-thirteenth@2026-01-05"),
            ),
            (
                "payment '2026-01-thirteenth@2026-01-05' is dated before payment "
                "'2026-03-regular@2026-03-27', already closed: the payments of a "
                "tax year close in payment order, because each withholding reads "
                "the totals of the payments made before it"
            ),
            "TaxCashState.payments",
        ),
    ],
)
def test_an_impossible_cash_state_is_refused(
    build: Callable[[], object], message: str, field: str
) -> None:
    """The error names the field and the payment or year that breaks it."""
    assert_refused(build, message, field, "tax_cash_state")


def test_the_obligations_and_conguaglio_of_the_year_are_kept() -> None:
    """The last slot payment settles, and an obligation may open in the year."""
    state = TaxCashState(2027, (), obligations=_CARRIED)
    settled = TaxCashState(2026, (_JANUARY, _APRIL_EARLY), _APRIL_EARLY)

    assert (state.obligations, settled.conguaglio) == (_CARRIED, _APRIL_EARLY)
