"""Diagnostics for rejecting an incomplete tax-year closing state."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.balance.termination.models import TerminationState
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.year.tax_year.closing.rules import close_tax_year


def test_unbound_state_reports_tax_year_feature_and_remedy() -> None:
    """The error identifies the feature and explains which state to supply."""
    expected = (
        "cannot close a tax year from a state bound to no tax year: pass "
        "the closing state of the last run of the year"
    )
    with pytest.raises(InvalidInputError) as error:
        close_tax_year(PeriodState.zero())
    assert str(error.value) == expected
    assert error.value.feature == "tax_year"


@pytest.mark.parametrize(
    ("payments", "last"),
    [
        ((), "none"),
        (("2026-01-regular@2026-01-28",), "2026-01-regular@2026-01-28"),
        (
            ("2026-01-regular@2026-01-28", "2026-02-regular@2026-02-28"),
            "2026-02-regular@2026-02-28",
        ),
    ],
    ids=["no-payments", "one-payment", "two-payments"],
)
def test_incomplete_year_reports_last_payment_and_remedy(
    payments: tuple[str, ...], last: str
) -> None:
    """The rejection names the last payment, or none, and the planned schedule."""
    expected = (
        f"tax year 2026 is not complete: its last payment ({last}) did not settle "
        "the conguaglio; close the year after its last payment, or state "
        "the payments still planned (PeriodInput.planned_payments)"
    )
    paid = tuple(PaymentId.parse(p) for p in payments)
    closing = PeriodState(
        accrual=EmploymentAccrualState(competence_runs=tuple(p.run_id for p in paid)),
        cash=TaxCashState(tax_year=2026, payments=paid),
    )
    with pytest.raises(InvalidInputError) as error:
        close_tax_year(closing)
    assert str(error.value) == expected
    assert error.value.feature == "tax_year"


def test_the_next_year_carries_what_does_not_restart() -> None:
    """A year closed on December opens 2027 with the debt and the history.

    Cash restarts: no payment and no conguaglio.  The 25 of debt, the unknown
    history, the uncomputed November and the settled TFR are carried.
    """
    december = PaymentId.parse("2026-12-regular@2026-12-28")
    november = PayrollRun.regular(2026, 11).identifier
    obligations = EmploymentObligations(net_pay_debt=Decimal(25))
    closing = PeriodState(
        accrual=EmploymentAccrualState(competence_runs=(december.run_id,)),
        cash=TaxCashState(
            tax_year=2026,
            payments=(december,),
            conguaglio=december,
            obligations=obligations,
        ),
        history_known=False,
        uncomputed_runs=(november,),
        termination=TerminationState(tfr_settled_by=december.run_id),
    )

    opening = close_tax_year(closing)

    assert opening.cash == TaxCashState(tax_year=2027, obligations=obligations)
    assert opening.accrual == closing.accrual
    assert not opening.history_known
    assert opening.uncomputed_runs == (november,)
    assert opening.termination == closing.termination
