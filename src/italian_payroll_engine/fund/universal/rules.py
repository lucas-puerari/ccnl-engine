"""Rate the employer owes a fund for every worker, enrolled or not.

Autoscuole art. 35: "si istituisce la quota contrattuale in favore di tutti
i lavoratori del settore pari all'1%, che per i dipendenti iscritti
incrementa la quota già fissata all'1,50%".  The rate is on the base of the
fund, the pay of the month the run pays (:class:`EmployerFund`), so a
partial month and part time scale it; a fund due on the twelve monthly
payments alone owes nothing on an extra month.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pension_fund.decision.rules import minimum_extra

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.fund.models import EmployerFund
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "contractual_clause",
    "universal_amount",
    "universal_fund",
    "universal_rules",
]


def universal_fund(ccnl: CCNL) -> EmployerFund | None:
    """Return the fund owed a rate for every worker.

    Returns:
        The first fund of the CCNL with a ``universal_rate``, or ``None``.
    """
    funds = ccnl.parameters.employer_funds
    return next((f for f in funds if f.universal_rate is not None), None)


def universal_amount(ctx: RunContext, fund: EmployerFund) -> Decimal | None:
    """Return the amount the run owes ``fund`` at its universal rate.

    Returns:
        The rate in force on the contractual minimum base of the fund,
        rounded to cents; ``None`` when no rate is in force.
    """
    series = fund.universal_rate
    period = None if series is None else series.period_at(ctx.contract.tctx.competence)
    if period is None or period.value is None:
        return None
    return money((ctx.chain.base + minimum_extra(ctx.chain, fund)) * period.value)


def universal_rules(ctx: RunContext, prefix: str) -> tuple[Rule, ...]:
    """Return the universal rate in force the run read.

    Returns:
        The rate of the fund, empty without a fund or a rate in force.
    """
    fund = universal_fund(ctx.contract.ccnl)
    if fund is None or fund.universal_rate is None:
        return ()
    period = fund.universal_rate.period_at(ctx.contract.tctx.competence)
    if period is None:
        return ()
    rule = f"{prefix}:employer_funds[{fund.code}].universal_rate[{period.valid_from}]"
    return ((rule, period.provenance or fund.provenance),)


def contractual_clause(ccnl: CCNL) -> tuple[str, RuleProvenance | None]:
    """Return the clause that owes a fund a contribution for every worker.

    Returns:
        The path of the clause in the parameters of the CCNL and its source:
        the monthly amount, or the universal rate of a fund.
    """
    fund = universal_fund(ccnl)
    if fund is not None:
        return f"employer_funds[{fund.code}].universal_rate", fund.provenance
    spec = ccnl.parameters.contractual_fund_contribution
    source = None if spec is None else spec.provenance
    return "contractual_fund_contribution", source
