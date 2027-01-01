"""The payslips of a year settle the 730-4 statement of the worker.

Chimica D1 from January 2026; the statement is received on 20 June: the
July pay settles it first.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    CompetencePeriod,
    EmployeeWithholdingItem,
    TaxRefundItem,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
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
    assert entry.remittance_code == "4731"
    assert entry.account == AccountKind.ORDINARY_TAX
    assert item.quantity == Decimal(1)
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
    assert entry.remittance_code == "1631"
    assert entry.account == AccountKind.CREDITS
    assert entry.amount == item.amount == Decimal(10)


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
    assert (carried.kind, carried.year, carried.month) == (_K.IRPEF_BALANCE, 2026, 8)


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


def _regular_context(month: int, *installments: Form730Installment) -> RunContext:
    """Build a regular run with an imported 730-4 balance.

    Returns:
        The run context with the bundled posting policies.
    """
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, month),
        payment_date=date(2026, month, 28),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employer=EmployerProfile(headcount=Headcount(50)),
        opening_state=PeriodState(
            cash=TaxCashState(obligations=EmploymentObligations(form730=installments))
        ),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def test_refunds_and_net_pay_fund_successive_debts() -> None:
    """Net pay of 4 plus refunds of 3 and 4 make 11 available.

    After 2 interest and 4 principal for IRPEF, the remaining 5 pay
    1 interest and 4 principal on the regional surtax debt of 8.
    """
    ctx = _regular_context(
        7,
        _installment("-3"),
        Form730Installment(_K.MUNICIPAL_SURTAX, 2026, 7, Decimal(-4)),
        _installment("4", "2"),
        Form730Installment(_K.REGIONAL_SURTAX, 2026, 7, Decimal(8), Decimal(1)),
    )
    result = settle_form730(ctx, Decimal(4))

    assert tuple((entry.remittance_code, entry.amount) for entry in result.entries) == (
        ("1631", Decimal(3)),
        ("3797", Decimal(4)),
        ("1630", Decimal(2)),
        ("4731", Decimal(4)),
        ("3790", Decimal(1)),
        ("3803", Decimal(4)),
    )
    (decision,) = result.decisions
    assert decision.amount == Decimal(11) - Decimal(7)
    assert decision.inputs == {"withheld": "11", "refunded": "7", "carried": "4"}


def test_regional_surtax_debt_posts_to_the_surtax_account() -> None:
    """A 730 regional surtax is not ordinary tax and uses the dated policy."""
    installment = Form730Installment(_K.REGIONAL_SURTAX, 2026, 7, Decimal(10))
    result = settle_form730(_regular_context(7, installment), Decimal(10))

    (entry,) = result.entries
    assert entry.account == AccountKind.SURTAX
    assert entry.policy_decision_id == "it/contribution/employee"


@pytest.mark.parametrize(
    ("month", "status", "carries_to_december"),
    [
        pytest.param(11, CalculationStatus.FINAL, True, id="november-carries"),
        pytest.param(12, CalculationStatus.PROVISIONAL, False, id="december-reports"),
    ],
)
def test_only_december_reports_unpaid_debt_to_the_worker(
    month: int, status: CalculationStatus, carries_to_december: bool
) -> None:
    """DM 164/1999 art. 19: 2 paid on 7 leaves 5 for December or the worker."""
    installment = Form730Installment(_K.IRPEF_BALANCE, 2026, month, Decimal(7))
    result = settle_form730(_regular_context(month, installment), Decimal(2))

    (decision,) = result.decisions
    assert decision.status == status
    if carries_to_december:
        # 5 euros at 0.4% adds 2 cents to the next installment.
        assert result.carried == (
            Form730Installment(_K.IRPEF_BALANCE, 2026, 12, Decimal(5), Decimal("0.02")),
        )
        assert result.issues == ()
    else:
        assert result.carried == ()
        (issue,) = result.issues
        assert issue.code == "form730_debt_unrecovered"
        assert issue.status == CalculationStatus.PROVISIONAL
        assert issue.cause == IssueCause.CONDITION


def test_regular_run_preserves_future_installments_when_nothing_is_due() -> None:
    """An August debt does not post on a regular July run."""
    future = Form730Installment(_K.IRPEF_BALANCE, 2026, 8, Decimal(10))
    result = settle_form730(_regular_context(7, future), Decimal(20))

    assert result.carried == (future,)
    assert (result.items, result.entries, result.decisions, result.issues) == (
        (),
        (),
        (),
        (),
    )
