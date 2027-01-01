"""Pay items and ledger entries of the base lines of a July 2026 run.

A base salary of 1,000, a fixed allowance 'IND' of 50 and a trattamento
integrativo recovered of 30 (paid as -30 on the payslip).  The recovery is the
one line whose kind has no eager policy lookup.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.services import _build_pay_items, _project_ledger
from italian_payroll_engine.pay_item.facade import (
    BaseSalaryEarning,
    FixedAllowanceEarning,
    TaxCreditItem,
)
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext, PolicyResolver
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.allowance.models import Allowance

_ZERO = Decimal(0)
_PAID = date(2026, 7, 31)
_PERIOD = PeriodId(2026, 7)


def _amounts(*, tratt: Decimal = _ZERO) -> _PeriodAmounts:
    zero = _ZERO
    return _PeriodAmounts(
        monthly_gross=zero,
        inps_employee=zero,
        inps_employer=zero,
        tfr=TfrAccrual(quota=zero),
        period_irpef=zero,
        period_tratt=tratt,
        period_surtax=zero,
        period_taxable=zero,
        period_substitute_tax=zero,
        pdr_eligible=zero,
    )


def _chain() -> MonthlyPayChain:
    allowance = cast("Allowance", SimpleNamespace(code="IND", in_kind=False))
    return MonthlyPayChain(
        base=Decimal(1000),
        seniority=_ZERO,
        allowances=((allowance, Decimal(50)),),
    )


def _policy(resolver: PolicyResolver, kind: str, context: PolicyContext) -> str:
    """Return the policy id the resolver gives ``kind`` on ``context``.

    Returns:
        The policy id of the rule that resolves ``kind``.
    """
    resolution = resolver.resolve(kind, context)
    assert resolution is not None
    return resolution.policy_id


def test_the_pay_items_carry_one_quantity_and_the_signed_recovery() -> None:
    """Each line is one unit; the recovery keeps its -30 on the pay item."""
    items = {
        item.item_id: item
        for item in _build_pay_items(
            _amounts(tratt=Decimal(-30)), _chain(), _PERIOD, _PAID
        )
    }

    base = items["base_salary_2026_07"]
    allowance = items["allowance_IND_2026_07"]
    recovery = items["tratt_integ_2026_07"]
    assert isinstance(base, BaseSalaryEarning)
    assert (base.quantity, base.amount) == (Decimal(1), Decimal(1000))
    assert isinstance(allowance, FixedAllowanceEarning)
    assert (allowance.quantity, allowance.amount, allowance.allowance_code) == (
        Decimal(1),
        Decimal(50),
        "IND",
    )
    assert isinstance(recovery, TaxCreditItem)
    assert (recovery.quantity, recovery.amount) == (Decimal(1), Decimal(-30))


def test_the_entries_are_tagged_by_the_period_when_no_run_tag_is_given() -> None:
    """Without a run tag the entries are tagged 2026_07 and carry policies.

    The base salary, an eager kind, takes its policy from the resolver, and so
    does the recovery, a non-eager kind; the recovery is a positive credit
    recovery.
    """
    resolver = load_policy_resolver()
    context = PolicyContext(year=2026, as_of=_PAID)
    entries = {
        entry.entry_id: entry
        for entry in _project_ledger(
            _amounts(tratt=Decimal(-30)),
            _chain(),
            _PERIOD,
            _PAID,
            resolver,
            context,
        )
    }

    base = entries["cash_earnings_2026_07"]
    recovery = entries["tratt_integ_recovery_2026_07"]
    assert base.policy_decision_id == _policy(resolver, "base_salary_earning", context)
    assert recovery.account is AccountKind.CREDIT_RECOVERIES
    assert recovery.amount == Decimal(30)
    assert recovery.policy_decision_id == _policy(resolver, "tax_credit_item", context)
