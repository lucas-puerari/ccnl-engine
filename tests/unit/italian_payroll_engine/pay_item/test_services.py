"""Shared pay-item service safeguards."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.policies import (
    ContributionAxis,
    CostAxis,
    PolicyContext,
    PolicyResolution,
    PolicyResolver,
    TaxAxis,
    TfrAxis,
)
from italian_payroll_engine.pay_item.services import (
    _apply_extra_month_policy,
    _require_resolution,
    _sum_ledger,
    _treatment_from_resolution,
)
from italian_payroll_engine.pay_item.treatment.models import EventTreatment


def test_missing_policy_error_identifies_kind_and_date() -> None:
    """A missing rule identifies the requested kind and the policy date."""
    resolver = PolicyResolver([])
    context = PolicyContext(2026, date(2026, 1, 1))
    expected = "No policy rule found for pay-item kind 'unknown' on 2026-01-01"

    with pytest.raises(DataIntegrityError) as error:
        _require_resolution(resolver, "unknown", context)

    assert str(error.value) == expected


@pytest.mark.parametrize(
    ("run_kind", "seniority"), [("thirteenth", Decimal(30)), ("fourteenth", Decimal(0))]
)
def test_extra_month_excludes_seniority_only_from_the_named_run(
    run_kind: str, seniority: Decimal
) -> None:
    """The chain excludes its €30 seniority from the fourteenth only."""
    chain = MonthlyPayChain(
        Decimal(1000), Decimal(30), (), seniority_excluded_from=frozenset({14})
    )

    assert _apply_extra_month_policy(chain, run_kind, Decimal(1)).seniority == seniority


def test_extra_month_doubles_base_at_twice_the_current_hours() -> None:
    """An extra month accrued at twice the current hours pays twice €500."""
    chain = MonthlyPayChain(Decimal(500), Decimal(0), ())

    extra = _apply_extra_month_policy(chain, "thirteenth", Decimal(2))

    assert extra.base == Decimal(1000)


def test_empty_ledger_returns_a_decimal_zero() -> None:
    """A total with no postings still uses the ledger's decimal money type."""
    total = _sum_ledger((), AccountKind.CASH_EARNINGS)

    assert isinstance(total, Decimal)
    assert total == Decimal(0)


def test_substitute_tax_treatment_does_not_enter_ordinary_irpef() -> None:
    """The substitute tax base replaces ordinary IRPEF, not INPS or TFR."""
    resolution = PolicyResolution(
        policy_id="substitute",
        policy_version="1",
        effective_from=date(2026, 1, 1),
        effective_until=None,
        tax=TaxAxis.SUBSTITUTE,
        contribution=ContributionAxis.INCLUDED,
        tfr=TfrAxis.INCLUDED,
        cost=CostAxis.EMPLOYEE_CASH,
        legal_basis="Test policy",
    )

    assert _treatment_from_resolution(resolution) == EventTreatment(
        inps=True, tfr=True, irpef=False, substitute=True
    )
