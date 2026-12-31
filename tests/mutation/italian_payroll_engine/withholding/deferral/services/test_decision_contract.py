"""The written conguaglio deferral and its public decision contract."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.irpef.declaration.inputs import (
    PriorYearTaxFacts,
    ShortfallDeferralRequest,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import POST_CONGUAGLIO_WITHHOLDING
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.inputs import PeriodInput
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.withholding.cap.services import CappedWithholding
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall
from italian_payroll_engine.withholding.deferral.services import (
    defer_shortfall,
    post_deferred,
)
from italian_payroll_engine.withholding.rules import WithholdingTopic, withholding_rule

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

from tests.mutation.italian_payroll_engine.withholding.deferral.builders import (
    opening_with_deferral,
)
from tests.unit.italian_payroll_engine.builders import EMPLOYER_50

pytestmark = pytest.mark.legal_scenario


def _context(
    *,
    final: bool = False,
    deferred: tuple[DeferredShortfall, ...] = (),
    version: str | None = None,
) -> RunContext:
    """Set up a 2026 December conguaglio with a written December request.

    Returns:
        A context containing the inputs relevant to the deferral decision.
    """
    return cast(
        "RunContext",
        SimpleNamespace(
            fiscal_year=2026,
            conguaglio=True,
            installment_run=SimpleNamespace(final=final),
            request=SimpleNamespace(
                prior_year=PriorYearTaxFacts(
                    shortfall_deferral=ShortfallDeferralRequest(date(2026, 12, 10))
                ),
                period_id=SimpleNamespace(year=2026, month=12),
            ),
            opening=SimpleNamespace(
                cash=SimpleNamespace(
                    obligations=EmploymentObligations(deferred_shortfall=deferred)
                )
            ),
            contract=SimpleNamespace(
                year_rules=SimpleNamespace(
                    year=2026,
                    ruleset=None
                    if version is None
                    else SimpleNamespace(version=version),
                )
            ),
        ),
    )


@pytest.mark.parametrize("version", [None, "2026.3"])
def test_written_request_defers_only_irpef_and_reports_the_other_debts(
    version: str | None,
) -> None:
    """Art. 23(3) DPR 600/1973 defers 300 EUR IRPEF, not 20 EUR surtax.

    December 2026 starts on the first; March 2027 is the first month of
    recovery, at 0.50 percent monthly. The 20 EUR surtax and 7 EUR credit
    recovery remain an issue, payable by 15 January absent another remedy.
    """
    ctx = _context(version=version)
    shortfall = WithholdingShortfall(
        irpef=Decimal(300), surtax=Decimal(20), credit_recovery=Decimal(7)
    )
    capped = CappedWithholding(
        amounts=cast("Any", SimpleNamespace(period_irpef=Decimal(0))),
        shortfall=shortfall,
    )
    result, deferred = defer_shortfall(ctx, capped)
    law = withholding_rule(WithholdingTopic.CONGUAGLIO, 2026)
    assert deferred == DeferredShortfall(
        tax_year=2026,
        signed_on=date(2026, 12, 10),
        deferred_from=date(2026, 12, 1),
        irpef=Decimal(300),
    )
    assert result == CappedWithholding(
        amounts=capped.amounts,
        shortfall=WithholdingShortfall(surtax=Decimal(20), credit_recovery=Decimal(7)),
        decisions=(
            CalculationDecision(
                capability="shortfall_deferral",
                status=CalculationStatus.FINAL,
                reason_code="shortfall_deferred",
                rule=law.rule,
                rule_version=version or "2026",
                inputs={
                    "signed_on": "2026-12-10",
                    "irpef_shortfall": Decimal(300),
                    "first_month": "2027-03",
                    "monthly_rate": Decimal("0.005"),
                },
                source=law.source,
                amount=Decimal(300),
            ),
        ),
        issues=(
            CalculationIssue(
                code="withholding_shortfall_unrecovered",
                capability="withholding_shortfall",
                message=(
                    "withholding_shortfall: 0 IRPEF, 20 surtax and 7 credit "
                    "recovery of the tax year were not withheld for lack of pay; "
                    f"{law.citation} requires the amount to be communicated "
                    "to the worker, who pays it by 15 January of the next year "
                    "unless a written deferral is agreed"
                ),
                status=CalculationStatus.PROVISIONAL,
                cause=IssueCause.CONDITION,
            ),
        ),
    )


def test_final_run_cannot_defer_the_300_euro_irpef() -> None:
    """Art. 23(3) requires later pay; the last run keeps 300 EUR due."""
    ctx = _context(final=True)
    capped = CappedWithholding(
        amounts=cast("Any", SimpleNamespace(period_irpef=Decimal(0))),
        shortfall=WithholdingShortfall(irpef=Decimal(300)),
    )
    result, deferred = defer_shortfall(ctx, capped)
    law = withholding_rule(WithholdingTopic.CONGUAGLIO, 2026)
    assert deferred is None
    assert result == CappedWithholding(
        amounts=capped.amounts,
        shortfall=capped.shortfall,
        decisions=(
            CalculationDecision(
                capability="shortfall_deferral",
                status=CalculationStatus.FINAL,
                reason_code="deferral_not_possible",
                rule=law.rule,
                rule_version="2026",
                inputs={"signed_on": "2026-12-10", "irpef_shortfall": Decimal(300)},
                source=law.source,
                amount=Decimal(0),
            ),
        ),
    )


def test_stale_debt_does_not_consume_the_pay_for_the_current_deferral() -> None:
    """Art. 23(3): 2024's unpaid 50 EUR is reported, not withheld in 2026.

    March 2026 can still withhold the 2025 principal of 300 EUR and
    three months at 0.50 percent, or 4.50 EUR interest, from 400 EUR pay.
    """
    opening = opening_with_deferral("300.00")
    current = opening.cash.obligations.deferred_shortfall[0]
    stale = DeferredShortfall(
        tax_year=2024,
        signed_on=date(2024, 12, 10),
        deferred_from=date(2024, 12, 1),
        irpef=Decimal(50),
    )
    obligations = replace(opening.cash.obligations, deferred_shortfall=(stale, current))
    opening = replace(opening, cash=replace(opening.cash, obligations=obligations))
    request = PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EMPLOYER_50,
        opening_state=opening,
    ).calculation_request()
    ctx = build_context(request, bundled_repository(), bundled_policies())
    result = post_deferred(ctx, Decimal(400))
    assert tuple(entry.amount for entry in result.entries) == (
        Decimal(300),
        Decimal("4.50"),
    )
    assert tuple(item.amount for item in result.items) == (
        Decimal(300),
        Decimal("4.50"),
    )
    assert result.remaining == ()
    assert tuple(decision.reason_code for decision in result.decisions) == (
        "deferred_shortfall_unrecovered",
        "deferred_shortfall_withheld",
    )
    assert tuple(decision.amount for decision in result.decisions) == (
        Decimal(50),
        Decimal("304.50"),
    )
    assert tuple(issue.code for issue in result.issues) == (
        "deferred_shortfall_unrecovered",
    )
    unpaid, withheld = result.decisions
    assert unpaid.status == CalculationStatus.PROVISIONAL
    assert unpaid.inputs == {"origin_tax_year": "2024"}
    assert result.issues[0].capability == "shortfall_deferral"
    assert withheld.inputs == {
        "origin_tax_year": "2025",
        "residual_before": Decimal(300),
        "principal": Decimal(300),
        "interest": Decimal("4.50"),
        "months": Decimal(3),
        "monthly_rate": Decimal("0.005"),
    }
    policy = ctx.resolver.resolve("employee_withholding_item", ctx.policy_context)
    assert policy is not None
    for item, entry in zip(result.items, result.entries, strict=True):
        assert item.quantity == Decimal(1)
        assert (entry.pay_item_id, entry.account, entry.policy_decision_id) == (
            item.item_id,
            AccountKind.ORDINARY_TAX,
            policy.policy_id,
        )
        assert entry.remittance_code == POST_CONGUAGLIO_WITHHOLDING


def test_refund_of_open_deferral_reports_the_remedy() -> None:
    """Art. 23(3): a 25 EUR refund cannot repay unpaid deferred tax.

    The 300 EUR principal is still deferred; the refund must first lower
    that debt manually rather than return IRPEF not yet withheld.
    """
    deferred = DeferredShortfall(
        tax_year=2026,
        signed_on=date(2026, 12, 10),
        deferred_from=date(2026, 12, 1),
        irpef=Decimal(300),
    )
    capped = CappedWithholding(
        amounts=cast("Any", SimpleNamespace(period_irpef=Decimal(-25))),
        shortfall=WithholdingShortfall(),
    )
    with pytest.raises(OutOfScopeError, match="refunds 25 IRPEF") as error:
        defer_shortfall(_context(deferred=(deferred,)), capped)
    assert error.value.reason == "shortfall_deferral_refund"
    assert error.value.feature == "shortfall_deferral"
    assert error.value.remediation == (
        "lower the deferred IRPEF by the refund and settle it manually"
    )
