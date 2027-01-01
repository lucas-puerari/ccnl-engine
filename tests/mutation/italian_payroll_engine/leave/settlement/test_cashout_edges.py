"""Zero balances, deadline inputs and independently resolved cashout bases."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.deadline.models import PermitDeadline
from italian_payroll_engine.leave.settlement.services import settle_leave
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.policies import ContributionAxis, TaxAxis
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.types import present
from tests.mutation.italian_payroll_engine.leave.settlement.test_services import _terms

_D = Decimal
_BUCKET = LeaveBucket.EX_FESTIVITA


@pytest.mark.parametrize(
    ("hours", "extra", "amount", "reason"),
    [
        (0, None, 0, "no_residual_leave"),
        (2, 2, 36, "residual_leave_paid"),
    ],
)
def test_deadline_requests_hourly_elements_only_when_a_residual_is_payable(
    hours: int, extra: int | None, amount: int, reason: str
) -> None:
    """Two hours at (€1,680/168 + €2) times 1.5 pay €36; zero asks for nothing."""
    terms = replace(
        _terms(),
        monthly_pay=_D(1680),
        deadline=PermitDeadline(
            carry_until_month=6, buckets=(_BUCKET,), hourly_elements=True
        ),
        hourly_pay_elements=None if extra is None else _D(extra),
        hours_shares={_BUCKET: _D("1.5")},
        recover_excess=True,
    )
    account = LeaveAccount((
        LeaveBalance(_BUCKET, 2026, _D(24), _D(0 if hours else 24)),
    ))
    result = settle_leave(account, terms)
    assert (result.decision.amount, result.decision.reason_code) == (_D(amount), reason)
    assert result.decision.inputs["hourly_pay_elements"] == _D(extra or 0)
    if hours:
        (item,) = result.items
        assert (item.quantity, item.amount) == (_D(2), _D(36))
        assert result.decision.inputs["ex_festivita_hours_share"] == _D("1.5")
    else:
        assert not result.items


def test_leave_already_paid_with_hours_preserves_the_account() -> None:
    """An exhausted balance is carried unchanged, with no second payment."""
    terms = _terms()
    account = LeaveAccount((LeaveBalance(_BUCKET, 2025, _D(72), _D(72)),))
    result = settle_leave(
        account, replace(terms, leave=replace(terms.leave, with_hours=True))
    )
    assert result.account == account
    assert result.decision.reason_code == "leave_paid_with_hours"
    assert not result.items


def test_reduction_cashout_uses_resolved_policy_and_reports_its_basis() -> None:
    """Three reduction hours at €10 pay €30; a policy may exclude both bases."""
    terms = _terms()
    rules = present(terms.leave.rules)
    basis = present(rules.termination).model_copy(
        update={"reduction_cashout": RuleProvenance(status=ProvenanceStatus.ASSUMED)}
    )
    resolution = present(terms.resolver.resolve("leave_settlement_item", terms.context))
    resolver = Mock()
    resolver.resolve.return_value = replace(
        resolution, tax=TaxAxis.EXEMPT, contribution=ContributionAxis.EXCLUDED
    )
    rules = rules.model_copy(update={"termination": basis})
    account = LeaveAccount((
        LeaveBalance(LeaveBucket.WORKING_TIME_REDUCTION, 2026, _D(36), _D(0)),
    ))
    result = settle_leave(
        account,
        replace(
            terms,
            leave=replace(terms.leave, rules=rules),
            monthly_pay=_D(1680),
            resolver=resolver,
        ),
    )
    (item,) = result.items
    assert (item.quantity, item.amount) == (_D(3), _D(30))
    assert (result.inps_base, result.irpef_base) == (_D(0), _D(0))
    (issue,) = result.issues
    assert (issue.code, issue.blocks) == (
        "working_time_reduction_cashout_reading",
        False,
    )
