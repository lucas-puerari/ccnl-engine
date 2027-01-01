"""Residual leave payable only on a qualifying end of the employment."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.deadline.models import PermitDeadline
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.settlement.models import SettlementTerms
from italian_payroll_engine.leave.settlement.rules import reduction_cashout_due
from italian_payroll_engine.leave.settlement.services import settle_leave
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext

if TYPE_CHECKING:
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination

_ACCOUNT = LeaveAccount((
    LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(260), Decimal(120)),
))


def _rules() -> LeaveRules:
    work_rules = load_ccnl("universita-aran").work_rules
    assert work_rules is not None
    assert work_rules.leave_rules is not None
    return work_rules.leave_rules


def _basis() -> LeaveTermination:
    basis = _rules().termination
    assert basis is not None
    return basis


def _terms(basis: LeaveTermination, *, eligible: bool | None = None) -> SettlementTerms:
    rules = _rules().model_copy(update={"termination": basis})
    return SettlementTerms(
        leave=LeaveTerms(rules, "ccnl/x", "1"),
        monthly_pay=Decimal(2600),
        hourly_divisor=Decimal(156),
        part_time_ratio=None,
        competence_period=CompetencePeriod(year=2026, month=10),
        payment_date=date(2026, 10, 27),
        tag="2026-10-regular",
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=date(2026, 10, 1)),
        leave_cashout_eligible=eligible,
    )


def test_reduction_cashout_requires_an_exit_clause() -> None:
    """The separate bank is not due without a rule or at ordinary permit expiry."""
    basis = _basis()
    terms = _terms(basis)
    clause = basis.model_copy(update={"reduction_cashout": basis.provenance})
    enabled = _terms(clause)
    assert reduction_cashout_due(enabled)
    assert not reduction_cashout_due(terms)
    bank = LeaveAccount().credited(
        LeaveBucket.WORKING_TIME_REDUCTION, 2026, Decimal(12), exact=True
    )
    assert settle_leave(bank, _terms(basis, eligible=True)).items == ()
    deadline = PermitDeadline(carry_until_month=2, buckets=(LeaveBucket.EX_FESTIVITA,))
    assert not reduction_cashout_due(replace(enabled, deadline=deadline))
    assert not reduction_cashout_due(
        replace(enabled, leave=replace(enabled.leave, rules=None))
    )
    no_basis = _rules().model_copy(update={"termination": None})
    assert not reduction_cashout_due(
        replace(enabled, leave=replace(enabled.leave, rules=no_basis))
    )


@pytest.mark.parametrize("eligible", [None, False], ids=["undeclared", "excluded"])
def test_the_residual_is_not_paid_without_a_qualifying_end(
    eligible: bool | None,
) -> None:
    """140 twelfths of a day, 11.67 days, stay in the account with a notice."""
    basis = _basis()
    assert basis.provenance is not None
    location = basis.provenance.location
    assert location is not None

    settlement = settle_leave(_ACCOUNT, _terms(basis, eligible=eligible))

    assert settlement.account is _ACCOUNT
    assert settlement.items == ()
    decision = settlement.decision
    assert decision is not None
    assert decision.status is CalculationStatus.PROVISIONAL
    assert decision.reason_code == "leave_cashout_ineligible"
    assert decision.inputs == {"ferie_residual": Decimal(140) / 12}
    assert decision.amount == 0
    assert settlement.issues == (
        CalculationIssue(
            code="leave_cashout_eligibility_not_declared",
            capability="termination_residual_leave",
            message=(
                f"{location.section}: unspent leave is payable only on a qualifying "
                "termination; declare EmploymentPeriod.leave_cashout_eligible "
                "when service needs or an impossibility not attributable to the "
                "worker prevented its use"
            ),
            status=CalculationStatus.PROVISIONAL,
            source=location,
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )


def test_a_rule_without_a_source_still_names_its_clause() -> None:
    """The notice needs no location to say what the caller must declare."""
    basis = _basis().model_copy(update={"provenance": None})

    settlement = settle_leave(_ACCOUNT, _terms(basis))

    (notice,) = settlement.issues
    assert notice.message.startswith("termination clause: unspent leave is payable")
    assert notice.source is None


def test_a_qualifying_end_pays_the_residual() -> None:
    """Declared eligible, or with a rule that asks nothing: the days are paid."""
    free = _basis().model_copy(update={"requires_cashout_eligibility": False})

    declared = settle_leave(_ACCOUNT, _terms(_basis(), eligible=True))
    unconditional = settle_leave(_ACCOUNT, _terms(free))

    assert declared.items
    assert not any(
        issue.code == "leave_cashout_eligibility_not_declared"
        for issue in (*declared.issues, *unconditional.issues)
    )
    assert [item.amount for item in declared.items] == [
        item.amount for item in unconditional.items
    ]


def test_a_deadline_during_the_employment_asks_no_eligibility() -> None:
    """The clause is about the end of the employment, not a yearly deadline."""
    deadline = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert deadline is not None
    assert deadline.leave_rules is not None
    terms = replace(_terms(_basis()), deadline=deadline.leave_rules.permit_deadline)
    assert terms.deadline is not None

    codes = {issue.code for issue in settle_leave(_ACCOUNT, terms).issues}

    assert "leave_cashout_eligibility_not_declared" not in codes
