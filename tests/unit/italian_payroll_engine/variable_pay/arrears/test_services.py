"""Separate arrears tax after mandatory employee contributions (TUIR art. 51)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.models import ApartArrears
from italian_payroll_engine.variable_pay.arrears.services import arrears_tax

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_PAYMENT = date(2026, 6, 29)


def _context(*, domestic: bool = False) -> RunContext:
    """Resolve a company or household employment for the payment month.

    Returns:
        The run context, including its withholding-agent classification.
    """
    request = PeriodCalculationRequest(
        ccnl_id="lavoro-domestico-convivente"
        if domestic
        else "metalmeccanico-federmeccanica",
        level_code="BS" if domestic else "C3",
        category=WorkerCategory.OPERAIO,
        period_id=PeriodId(2026, 6),
        payment_date=_PAYMENT,
        weekly_hours=WeeklyHours(_D(54 if domestic else 40)),
        employer=EmployerProfile(headcount=Headcount(1)),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _part(
    item_id: str,
    gross: str,
    *,
    rate: str | None = "0.23",
    unused: str | None = None,
    group: str | None = None,
) -> ApartArrears:
    """Build the part of an arrears event referred for separate taxation.

    Returns:
        The gross amount, agreed rate and any undrawn deductions.
    """
    return ApartArrears(
        item_id=item_id,
        gross=_D(gross),
        rate=None if rate is None else _D(rate),
        unused_deductions=None if unused is None else _D(unused),
        policy_id="arrears_policy",
        decision=CalculationDecision(
            capability="contract_renewal_arrears",
            status=CalculationStatus.INCOMPLETE
            if rate is None
            else CalculationStatus.FINAL,
            reason_code="separate_taxation",
            rule="tuir:art_21",
            rule_version="2026",
            inputs={"reference_period": "2025-04", "amount": _D(gross)},
        ),
        deduction_group=group,
    )


def test_contribution_shares_round_cumulatively_and_leave_the_notice_share() -> None:
    """€30.02 over €300: two €100 arrears take €10.01 and €10.00, not €20.02."""
    ctx = _context()
    arrears = (_part("first", "100"), _part("second", "100"))
    result = arrears_tax(ctx, arrears, _D("30.02"), _D(300))
    assert result.inps == _D("20.01")
    for entry, decision, part, inps, taxable in zip(
        result.entries,
        result.decisions,
        arrears,
        (_D("10.01"), _D("10.00")),
        (_D("89.99"), _D("90.00")),
        strict=True,
    ):
        # Both net amounts at 23% round to €20.70.
        assert entry.amount == decision.amount == _D("20.70")
        assert entry.account is AccountKind.SEPARATE_TAX
        assert entry.remittance_code == "1002"
        assert entry.entry_id == f"sep_tax_{part.item_id}"
        assert entry.pay_item_id == part.item_id
        assert entry.pay_item_kind == "contract_renewal_arrears"
        assert entry.policy_decision_id == part.policy_id
        assert (entry.competence_period, entry.payment_date) == (ctx.cp, _PAYMENT)
        assert decision.inputs == {
            "reference_period": "2025-04",
            "amount": _D(100),
            "employee_inps": inps,
            "taxable": taxable,
        }
        assert decision.reason_code == "separate_taxation"


@pytest.mark.parametrize(
    ("unused", "first", "second"),
    [
        ("22.99", "0.01", "23.00"),
        ("23.00", "0", "23.00"),
        ("23.01", "0", "22.99"),
    ],
)
def test_a_group_uses_deductions_only_once(
    unused: str, first: str, second: str
) -> None:
    """Art. 21 c. 4: a deduction offsets €23 gross tax before passing its balance on."""
    parts = (
        _part("first", "100", unused=unused, group="reinstatement"),
        _part("second", "100", unused=unused, group="reinstatement"),
        _part("other", "100", unused="3"),
    )
    result = arrears_tax(_context(), parts, _D(0), _D(300))
    expected = (_D(first), _D(second), _D(20))
    assert tuple(entry.amount for entry in result.entries) == expected
    assert tuple(decision.amount for decision in result.decisions) == expected


def test_zero_base_does_not_allocate_employee_contributions() -> None:
    """A zero arrears amount has no INPS and a zero separate taxable and tax."""
    result = arrears_tax(_context(), (_part("zero", "0"),), _D(0), _D(0))
    assert result.inps == _D(0)
    (entry,) = result.entries
    (decision,) = result.decisions
    assert entry.amount == decision.amount == _D(0)
    assert decision.inputs["taxable"] == decision.inputs["employee_inps"] == _D(0)


@pytest.mark.parametrize("domestic", [False, True])
def test_no_entry_when_the_rate_is_missing_or_the_employer_does_not_withhold(
    domestic: bool,
) -> None:
    """Both decisions keep the net taxable; only the household's decision is final."""
    part = _part("prior_year", "100", rate="0.23" if domestic else None)
    result = arrears_tax(_context(domestic=domestic), (part,), _D(9), _D(100))
    assert result.inps == _D(9)
    assert not result.entries
    (decision,) = result.decisions
    assert decision.inputs == {
        "reference_period": "2025-04",
        "amount": _D(100),
        "employee_inps": _D(9),
        "taxable": _D(91),
    }
    if domestic:
        assert decision.reason_code == "not_withholding_agent"
        assert decision.status is CalculationStatus.FINAL
        assert decision.amount == _D(0)
    else:
        assert decision.reason_code == "separate_taxation"
        assert decision.status is CalculationStatus.INCOMPLETE
        assert decision.amount is None
