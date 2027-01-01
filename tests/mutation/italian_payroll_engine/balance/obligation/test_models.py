"""Which obligations can be carried."""

from __future__ import annotations

from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from tests.mutation.italian_payroll_engine.refusals import assert_refused


def _plan(kind: str) -> RecoveryPlan:
    return RecoveryPlan(kind, Decimal(80), Decimal(10), 8, 0)


def test_a_recovery_of_an_unknown_credit_is_refused() -> None:
    """The error lists the credits that are recovered."""
    assert_refused(
        partial(RecoveryObligation, 2026, _plan("bonus")),
        "RecoveryObligation.plan.kind must be one of ['somma_esente', "
        "'trattamento_integrativo', 'ulteriore_detrazione_lavoro']; got 'bonus'",
        "RecoveryObligation.plan.kind",
        "recovery",
    )


def test_two_recoveries_of_one_credit_of_a_year_are_refused() -> None:
    """The message lists the year and credit of each."""
    recovery = RecoveryObligation(2026, _plan("somma_esente"))

    with pytest.raises(ValueError, match="two recoveries") as refused:
        EmploymentObligations(recoveries=(recovery, recovery))

    assert str(refused.value) == (
        "EmploymentObligations.recoveries holds two recoveries of the same credit "
        "opened in the same tax year: [(2026, 'somma_esente'), "
        "(2026, 'somma_esente')]"
    )
