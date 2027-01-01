"""The payslips of a year settle the 730-4 statement of the worker.

Chimica D1 from January 2026; the statement is received on 20 June: the
July pay settles it first.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.pay_item.facade import (
    CompetencePeriod,
    EmployeeWithholdingItem,
    TaxRefundItem,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.withholding.assistance.inputs import (
    Form730Installment,
    Form730Kind,
    Form730Line,
    Form730Settlement,
)
from italian_payroll_engine.withholding.assistance.services import settle_form730

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
_K = Form730Kind


def _settlement_context(*installments: Form730Installment) -> RunContext:
    """Build a July run with carried installments and identifiable policies.

    Returns:
        A context containing the inputs used by settlement.
    """
    resolver = SimpleNamespace(
        resolve=lambda kind, context: SimpleNamespace(policy_id=f"policy-{kind}")
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=RunKind.REGULAR,
            run_id="july",
            cp=CompetencePeriod(year=2026, month=7),
            resolver=resolver,
            policy_context=None,
            request=SimpleNamespace(
                period_id=SimpleNamespace(year=2026, month=7),
                payment_date=date(2026, 7, 31),
                tax_returns=(),
            ),
            opening=SimpleNamespace(
                cash=SimpleNamespace(obligations=SimpleNamespace(form730=installments))
            ),
        ),
    )


def _installment(amount: str, interest: str = "0") -> Form730Installment:
    """Make a July IRPEF installment.

    Returns:
        The specified principal and interest.
    """
    return Form730Installment(
        _K.IRPEF_BALANCE, 2026, 7, Decimal(amount), Decimal(interest)
    )


def test_a_debt_paid_whole_is_one_line_and_one_decision() -> None:
    """A principal withholding under its policy, nothing carried.

    The decision records the DM 164/1999 article and the run year.
    """
    result = settle_form730(_settlement_context(_installment("10")), Decimal(10))
    (item,) = result.items
    (entry,) = result.entries
    assert isinstance(item, EmployeeWithholdingItem)
    assert entry.entry_id == "form730_irpef_balance_principal_july"
    assert entry.policy_decision_id == "policy-employee_withholding_item"
    assert result.carried == ()
    (decision,) = result.decisions
    assert decision.rule == "dm-164-1999-art19"
    assert decision.rule_version == "2026"


def test_refund_line_has_refund_identifier_and_policy() -> None:
    """A refund uses the refund item kind and its resolved policy."""
    result = settle_form730(_settlement_context(_installment("-10")), Decimal(0))
    (item,) = result.items
    (entry,) = result.entries
    assert isinstance(item, TaxRefundItem)
    assert entry.entry_id == "form730_irpef_balance_refund_july"
    assert entry.pay_item_kind == "tax_refund_item"
    assert entry.policy_decision_id == "policy-tax_refund_item"


def test_zero_principal_still_settles_interest() -> None:
    """An installment with zero principal can still have interest due."""
    result = settle_form730(_settlement_context(_installment("0", "2")), Decimal(2))
    assert len(result.entries) == 1
    assert result.entries[0].amount == Decimal(2)
    assert result.entries[0].remittance_code == "1630"


def test_unpaid_interest_is_included_in_the_carried_residual() -> None:
    """Two euros of interest and ten of principal less one paid leave eleven."""
    result = settle_form730(_settlement_context(_installment("10", "2")), Decimal(1))
    (carried,) = result.carried
    assert carried.amount == Decimal(11)
    assert carried.interest == Decimal("0.04")


_STATEMENT = Form730Settlement(
    date(2026, 6, 20), (Form730Line(_K.IRPEF_BALANCE, Decimal(100)),)
)


def test_a_statement_of_june_is_withheld_on_the_july_pay() -> None:
    """The month after the receipt settles it."""
    ctx = cast("SimpleNamespace", _settlement_context())
    ctx.request.tax_returns = (_STATEMENT,)

    result = settle_form730(cast("RunContext", ctx), Decimal(500))

    (item,) = result.items
    assert item.amount == Decimal(100)
    assert result.carried == ()


def test_an_extra_month_run_carries_the_installments_as_they_are() -> None:
    """The 730-4 is settled on the monthly pay alone."""
    installment = _installment("10")
    ctx = cast("SimpleNamespace", _settlement_context(installment))
    ctx.run_kind = RunKind.THIRTEENTH

    result = settle_form730(cast("RunContext", ctx), Decimal(500))

    assert result.carried == (installment,)
    assert (result.items, result.entries, result.decisions) == ((), (), ())
