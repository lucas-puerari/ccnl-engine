"""The INAIL premium the employer accrues on the pay of the run.

The premium of the ordinary position is the taxable pay of the year times
the rate INAIL applies to the employer's position, per mille (art. 29 DPR
1124/1965; the INAIL basi di calcolo).  Its base is the one of the INPS
contributions: art. 12 L. 153/1969, as D.Lgs. 314/1997 art. 6 rewrote it,
for both.  The yearly self-assessment (autoliquidazione) settles the
premium on the pay of the year, which is the sum of the months: the run
accrues its month, an employer cost, never a deduction from the worker.

The rate is a fact of the employer's position
(``EmployerProfile.inail_rate``); where the sector sets one rate by law for
a category of workers (``YearRules.inail``: the operai agricoli), that rate
applies when the employer states none.  Domestic work owes no premium of
its own: the INPS hourly contribution holds the INAIL share (INPS circ.
9/2026 par. 3, coefficienti di ripartizione: INAIL 1,3100%), so a domestic
run takes a final ``inail_in_domestic_contribution`` decision whatever the
employer states.  Otherwise three cases follow:

- a rate, stated or set by the sector: the premium is accrued;
- :attr:`~italian_payroll_engine.contribution.inail.types.InailCoverage.NOT_APPLICABLE`
  stated by the employer, which prevails over a sector rate: no premium,
  and a final ``inail_not_applicable`` decision rules the capability out;
- neither: no premium, and a ``missing_fact`` ``inail_rate`` issue that
  leaves the employer cost unreliable and the net pay alone, since the
  premium is an employer cost only.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.inail.types import (
    INAIL_IN_DOMESTIC_CONTRIBUTION,
    INAIL_NOT_APPLICABLE,
    InailCoverage,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.limitation.types import ResultTotal
from italian_payroll_engine.pay_item.models import EmployerContributionItem
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _make_entry, _require_resolution

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["INAIL", "INAIL_RATE_UNKNOWN", "InailPremium", "inail_premium"]

#: Capability of the INAIL premium.
INAIL = "inail"
_KIND = "employer_contribution_item"
_RULE = "dpr-1124-1965-art29"
_PER_MILLE = Decimal(1000)

#: Neither the employer nor the sector states the rate of the position.
INAIL_RATE_UNKNOWN = CalculationIssue(
    code="inail_rate_unknown",
    capability=INAIL,
    message=(
        "the INAIL rate of the employer's position is not stated and the "
        "sector sets none for the worker's category: the employer cost leaves "
        "the INAIL premium out; state EmployerProfile.inail_rate, or "
        "InailCoverage.NOT_APPLICABLE when no premium is owed"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="inail_rate",
    totals=frozenset({ResultTotal.EMPLOYER_COST}),
)


@dataclass(frozen=True)
class InailPremium:
    """The premium the run accrues, with its entry, decision and issue."""

    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()


def insured_elsewhere(work: CCNLWorkRules | None) -> bool:
    """Whether the agreement names a different work-injury insurer.

    Returns:
        True only when the agreement has its own insurer bands.
    """
    insured = None if work is None else work.insured_absence
    return bool(insured and insured.injury and insured.injury.insurer_bands)


def inail_premium(ctx: RunContext, base: Decimal) -> InailPremium:
    """Return the INAIL premium of the run on its contribution ``base``.

    Returns:
        The item, entry and decision of ``base`` times the rate per mille,
        rounded to the cent; the decision that rules the premium out on a
        domestic run or when the employer owes none; the
        :data:`INAIL_RATE_UNKNOWN` issue when no rate is known.
    """
    if ctx.contract.year_rules.domestic_contributions is not None:
        return InailPremium(
            decisions=(_ruled_out(ctx, INAIL_IN_DOMESTIC_CONTRIBUTION, "domestic"),)
        )
    if insured_elsewhere(ctx.contract.ccnl.work_rules):
        return InailPremium(
            decisions=(_ruled_out(ctx, INAIL_NOT_APPLICABLE, "other_insurer"),)
        )
    employer = ctx.request.employer
    rate = None if employer is None else employer.inail_rate
    if rate is InailCoverage.NOT_APPLICABLE:
        return InailPremium(
            decisions=(_ruled_out(ctx, INAIL_NOT_APPLICABLE, rate.value),)
        )
    sector = ctx.contract.year_rules.inail
    if rate is None and sector is not None and ctx.worker_category is not None:
        share = sector.rate_by_category.get(ctx.worker_category)
        rate = None if share is None else share * _PER_MILLE
    if rate is None:
        return InailPremium(issues=(INAIL_RATE_UNKNOWN,))
    return _accrued(ctx, base, rate)


def _ruled_out(ctx: RunContext, reason: str, position: str) -> CalculationDecision:
    """Return the final decision of a run that accrues no premium of its own.

    Returns:
        The decision of ``reason``, recording the ``position`` that rules
        the premium out.
    """
    return CalculationDecision(
        capability=INAIL,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule=_RULE,
        rule_version=str(ctx.fiscal_year),
        inputs={"inail_position": position},
    )


def _accrued(ctx: RunContext, base: Decimal, rate: Decimal) -> InailPremium:
    """Return the premium of ``base`` at ``rate`` per mille.

    Returns:
        The item, ledger entry and decision of the premium, to the cent.
    """
    amount = money(base * rate / _PER_MILLE)
    item_id = f"inail_{ctx.run_id}"
    payment = ctx.contract.tctx.payment
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.policy_context)
    item = EmployerContributionItem(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=Decimal(1),
        amount=amount,
        source="DPR 1124/1965 art. 29",
    )
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        ctx.cp,
        payment,
        AccountKind.EMPLOYER_CONTRIBUTIONS,
        amount,
        policy_id=resolution.policy_id,
    )
    decision = CalculationDecision(
        capability=INAIL,
        status=CalculationStatus.FINAL,
        reason_code="inail_premium_accrued",
        rule=_RULE,
        rule_version=str(ctx.fiscal_year),
        inputs={"base": str(base), "rate_per_mille": str(rate)},
        amount=amount,
    )
    return InailPremium(items=(item,), entries=(entry,), decisions=(decision,))
