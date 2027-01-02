"""A run with nil amounts for the tests of the period result."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.contribution.additional_ivs.rules import (
    MONTHLY_COMPONENT,
    SETTLEMENT_COMPONENT,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.irpef.results import TaxComputation, TaxLineItem
from italian_payroll_engine.period.posting.services import RunCredits, RunPostings
from italian_payroll_engine.period.step.services import RunAmounts, RunEvents
from italian_payroll_engine.tax_credit.recovery.services import CarriedRecoveries
from italian_payroll_engine.tax_credit.somma_esente.services import SommaEsenteOutcome
from italian_payroll_engine.withholding.cap.debt.services import NetPayDebt
from italian_payroll_engine.withholding.cap.services import CappedWithholding

__all__ = ["bare_run", "closing_postings", "ivs_breakdown", "rule_issue"]


def bare_run(events: RunEvents) -> tuple[RunAmounts, RunPostings, RunCredits]:
    """Build a run without amounts of its own around ``events``.

    Returns:
        The amounts, the postings of the event entries and empty credits.
    """
    zero = Decimal(0)
    amounts = _PeriodAmounts(
        monthly_gross=zero,
        inps_employee=zero,
        inps_employer=zero,
        tfr=TfrAccrual(quota=zero),
        period_irpef=zero,
        period_tratt=zero,
        period_surtax=zero,
        period_taxable=zero,
        period_substitute_tax=zero,
        pdr_eligible=zero,
        projected_taxable=Decimal(123),
    )
    line = TaxLineItem(
        name="irpef_gross", amount=zero, rule_id="irpef", fonte="art. 11 TUIR"
    )
    run = RunAmounts(
        amounts,
        ContributionBreakdown(zero, zero, ()),
        TaxComputation(zero, zero, zero, (line,)),
        None,
        None,
        None,
    )
    posted = RunPostings(
        amounts,
        (),
        events.entries,
        CappedWithholding(amounts, WithholdingShortfall()),
    )
    return run, posted, RunCredits(SommaEsenteOutcome(), CarriedRecoveries())


def rule_issue(code: str) -> CalculationIssue:
    """Return a provisional issue citing an article of the old TUIR.

    Returns:
        The issue named ``code``.
    """
    return CalculationIssue(
        code,
        "art. 11 TUIR",
        CalculationStatus.PROVISIONAL,
        cause=IssueCause.RULE,
    )


def ivs_breakdown(*, extra: bool = True) -> ContributionBreakdown:
    """Return the additional IVS of EUR 3 and 4 beside EUR 100 of another share.

    Returns:
        The breakdown, empty without ``extra``.
    """
    zero = Decimal(0)
    shares = ((MONTHLY_COMPONENT, 3), (SETTLEMENT_COMPONENT, 4), ("ivs_employee", 100))
    components = tuple(
        ContributionComponent(name, zero, zero, Decimal(amount))
        for name, amount in shares
        if extra
    )
    return ContributionBreakdown(zero, zero, components)


def closing_postings(
    shortfall: WithholdingShortfall,
) -> tuple[SimpleNamespace, SimpleNamespace]:
    """Return postings and credits whose every carried figure is recognisable.

    Returns:
        The stand-ins for ``RunPostings`` and ``RunCredits``.
    """
    posted = SimpleNamespace(
        entries=("entry",),
        amounts="amounts",
        capped=SimpleNamespace(shortfall=shortfall),
        deferred=SimpleNamespace(remaining="deferred"),
        personal=SimpleNamespace(withheld="withheld"),
        form730=SimpleNamespace(carried="form730"),
        net_pay_debt=NetPayDebt(carried=Decimal(9)),
    )
    carried = SimpleNamespace(remaining="carried")
    return posted, SimpleNamespace(somma="somma", carried=carried)
