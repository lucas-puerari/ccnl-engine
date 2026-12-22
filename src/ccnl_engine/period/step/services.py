"""Steps of one run: events, amounts and decisions.

Each step reads the run context and the outputs of the steps before it;
the credits and the postings follow in :mod:`.period._posting`. The steps
only orchestrate: the inputs they gather come from :mod:`._pipeline_inputs`
and the formulas live in the collaborators they call.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.holiday_bonus.services import holiday_bonus
from ccnl_engine.compensation.hourly.services import (
    percentage_decisions,
    percentage_settlement,
)
from ccnl_engine.compensation.individual.rules import individual_element_decisions
from ccnl_engine.compensation.legacy_holiday.services import legacy_holiday_payment
from ccnl_engine.compensation.loyalty.notice import loyalty_award
from ccnl_engine.compensation.meal.services import meal_benefit_decisions
from ccnl_engine.compensation.raccordo.services import erc_settlement
from ccnl_engine.compensation.renewal_minimum.services import (
    renewal_minimum,
    renewal_settlement,
)
from ccnl_engine.compensation.rest_extension.ratei.services import (
    ratei_only_exclusion,
)
from ccnl_engine.compensation.second_level.rules import second_level_decisions
from ccnl_engine.compensation.sunday_holiday.services import sunday_holiday
from ccnl_engine.compensation.una_tantum.decisions import una_tantum_decisions
from ccnl_engine.contribution.ceiling.services import (
    IvsCeiling,
    ivs_ceiling_decision,
    run_ivs_ceiling,
)
from ccnl_engine.contribution.exemption.mothers import mother_cap
from ccnl_engine.contribution.exemption.services import exempted, exemption_decisions
from ccnl_engine.contribution.exemption.social import social_relief
from ccnl_engine.contribution.minimum_base.services import run_minimum_base
from ccnl_engine.decision.rules import contract_decisions_for_run
from ccnl_engine.extra_month.decision.services import accrual_decisions
from ccnl_engine.extra_month.settlement.run import run_settlement
from ccnl_engine.fund.assistance.policies import assistance_decision
from ccnl_engine.fund.health.run import run_funds
from ccnl_engine.leave.permit.monetised import monetised_permit_payment
from ccnl_engine.leave.services import run_leave
from ccnl_engine.pay_item.rounding.policies import contribution_base
from ccnl_engine.pension_fund.decision.services import (
    pension_decision,
    pension_unresolved,
)
from ccnl_engine.period.amount.services import _compute_amounts
from ccnl_engine.period.context.request.window_terms import window_chains
from ccnl_engine.period.decision.override.services import caller_supplied_decisions
from ccnl_engine.period.decision.services import base_stage_decisions
from ccnl_engine.period.payslip.services import check_absences_within_pay
from ccnl_engine.period.step.input.services import (
    amounts_input,
    variable_events,
)
from ccnl_engine.seniority.services import (
    run_seniority,
    seniority_decision,
)
from ccnl_engine.severance.public.services import public_tfr_reduction
from ccnl_engine.severance.revaluation.services import (
    tfr_revaluation_decisions,
)
from ccnl_engine.severance.settlement.services import settle_terminations
from ccnl_engine.sickness.month.validators import (
    WITH_UNPAID_ABSENCE,
)
from ccnl_engine.termination.services import termination_charges
from ccnl_engine.working_time.hourly.services import hourly_terms

_NO_QUOTA = Decimal(0)

if TYPE_CHECKING:
    from ccnl_engine.amount.types import _PeriodAmounts
    from ccnl_engine.contribution.minimum_base.results import MinimumBase
    from ccnl_engine.contribution.results import ContributionBreakdown
    from ccnl_engine.decision.models import CalculationDecision
    from ccnl_engine.event.total.handlers import _EventTotals
    from ccnl_engine.irpef.results import TaxComputation
    from ccnl_engine.ledger.models import LedgerEntry
    from ccnl_engine.pay_item.facade import PayItem
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.tax_credit.recovery.models import RecoveryPlan


@dataclass(frozen=True)
class RunEvents:
    """Variable events and extra-month settlements of the run."""

    totals: _EventTotals
    items: tuple[PayItem, ...]
    entries: tuple[LedgerEntry, ...]


@dataclass(frozen=True)
class RunAmounts:
    """Amounts of the run with their INPS and IRPEF computations."""

    amounts: _PeriodAmounts
    contribution_breakdown: ContributionBreakdown
    tax_computation: TaxComputation
    recovery_plan: RecoveryPlan | None
    ivs_ceiling: IvsCeiling | None
    minimum_base: MinimumBase | None
    whole_euro: bool = True

    def inps_base(self, actual: Decimal) -> Decimal:
        """Return the INPS base of the run: ``actual`` raised to the minimum.

        Returns:
            ``actual``, or the minimum base of the run when it is higher,
            rounded to the whole euro (:func:`contribution_base`).
        """
        minimum = self.minimum_base
        raised = actual if minimum is None else minimum.raise_to_minimum(actual)
        return contribution_base(raised, whole_euro=self.whole_euro)


def run_events(ctx: RunContext) -> RunEvents:
    """Post the variable events and the extra-month settlements of the run.

    Unpaid absences that deduct more than the pay of the run are rejected
    before the settlements, the leave of the run among them, are merged.

    Returns:
        The event totals with the settled bases and the leave account
        added, and the items and entries of events and settlements.
    """
    events = RunEvents(*variable_events(ctx))
    settlement = run_settlement(ctx, window_chains(ctx))
    erc = erc_settlement(ctx)
    hourly = percentage_settlement(ctx)
    reduction = public_tfr_reduction(ctx, events.totals)
    check_absences_within_pay(
        events.entries,
        ctx.monthly_gross,
        with_sickness=any(i.code == WITH_UNPAID_ABSENCE for i in events.totals.issues),
    )
    paid = (*legacy_holiday_payment(ctx), monetised_permit_payment(ctx))
    leave = run_leave(ctx)
    extension = ratei_only_exclusion(ctx, settlement.items + leave.items)
    parts = (  # noqa: RUF005
        settlement,
        erc,
        reduction,
        hourly,
        renewal_settlement(ctx),
        run_funds(ctx).settlement,
        leave,
        extension,
        sunday_holiday(ctx),
        loyalty_award(ctx),
        holiday_bonus(ctx),
    ) + paid
    totals = events.totals
    for part in parts:
        totals = part.added_to(totals)
    return RunEvents(
        totals,
        events.items + tuple(item for part in parts for item in part.items),
        events.entries + tuple(entry for part in parts for entry in part.entries),
    )


def run_amounts(ctx: RunContext, totals: _EventTotals) -> RunAmounts:
    """Compute contributions, taxable income, IRPEF and surtax of the run.

    The surtax and family deduction rules are loaded only when the employer
    is a withholding agent and the request declares a residence or a family
    composition.

    Returns:
        The amounts of the run and their computations.
    """
    request, fiscal_year = ctx.request, ctx.fiscal_year
    withholds = ctx.withholding_agent
    needs_surtax = withholds and (
        request.regione is not None or request.comune_belfiore is not None
    )
    surtax_rules = ctx.repo.load_surtax_rules(fiscal_year) if needs_surtax else None
    family_rules = (
        ctx.repo.load_family_deduction_rules(fiscal_year)
        if withholds and request.family_composition is not None
        else None
    )
    minimum = run_minimum_base(ctx, totals.inps_base)
    actual = ctx.monthly_gross + totals.inps_base
    inps = ctx.contract.year_rules.inps
    whole_euro = inps is None or inps.base_whole_euro
    ivs = run_ivs_ceiling(
        ctx,
        contribution_base(
            actual if minimum is None else minimum.raise_to_minimum(actual),
            whole_euro=whole_euro,
        ),
    )
    inp = amounts_input(
        ctx,
        totals,
        surtax_rules,
        family_rules,
        ivs_ceiling_applies=ivs is not None and ivs.applies,
        inps_minimum=None if minimum is None else minimum.minimum,
    )
    inp = replace(inp, mother_cap=mother_cap(ctx), social_relief=social_relief(ctx))
    computed = _compute_amounts(inp)
    amounts, breakdown, tax, plan = computed
    amounts, breakdown = exempted(ctx, amounts, breakdown)
    return RunAmounts(
        amounts, breakdown, tax, plan, ivs, minimum, whole_euro=whole_euro
    )


def run_tfr_settlement(
    ctx: RunContext, events: RunEvents, run: RunAmounts
) -> RunEvents:
    """Add the TFR settlements the engine computes to the events of the run.

    A settlement without a caller payout needs the TFR the run accrues, so
    it follows the amounts; it changes none of them (the TFR is taxed
    apart from the ordinary IRPEF of the run).

    Returns:
        ``events`` with the items, entries, decisions and issues of the
        computed settlements and of the termination charges.
    """
    tfr = run.amounts.tfr
    whole = tfr.to_pension_fund and not tfr.kept_amount
    quota = _NO_QUOTA if whole else tfr.kept_amount
    effect = settle_terminations(ctx, quota, run_to_pension_fund=whole)
    end = termination_charges(ctx, events.items, run.amounts.apart_inps, effect.rate)
    if not effect.decisions and not end.decisions and not end.issues:
        return events
    totals = events.totals
    return RunEvents(
        replace(
            totals,
            decisions=totals.decisions + effect.decisions + end.decisions,
            issues=totals.issues + effect.issues + end.issues,
        ),
        events.items + effect.items + end.items,
        events.entries + effect.entries + end.entries,
    )


def run_decisions(
    ctx: RunContext, totals: _EventTotals, run: RunAmounts
) -> tuple[CalculationDecision, ...]:
    """Return the base stage, contract, event and tax decisions of the run.

    Returns:
        The base stage decisions, the extra-month ratei counted, the
        percentages on the hours worked, the contract decisions, the
        pension fund, the assistance contribution, the TFR revaluation, the
        renewal regime, then the events, amounts and caller-supplied values.
    """
    request, contract, amounts = ctx.request, ctx.contract, run.amounts
    year = contract.tctx.competence.year
    pension = pension_decision(
        contract.ccnl, amounts.pension, year, unknown=pension_unresolved(ctx)
    )
    assistance = assistance_decision(contract.ccnl, amounts.assistance, year)
    ivs = run.ivs_ceiling
    ivs_decision = () if ivs is None else (ivs_ceiling_decision(ctx, ivs),)
    renewal = renewal_minimum(ctx)
    return (
        base_stage_decisions(ctx, totals, run)
        + ivs_decision
        + accrual_decisions(ctx)
        + percentage_decisions(ctx)
        + contract_decisions_for_run(ctx, seniority_decision(ctx, run_seniority(ctx)))
        + ((pension,) if pension is not None else ())
        + ((assistance,) if assistance is not None else ())
        + tfr_revaluation_decisions(ctx)
        + (() if renewal is None else (renewal.decision,))
        + run_funds(ctx).decisions
        + individual_element_decisions(ctx)
        + second_level_decisions(ctx)
        + totals.decisions
        + meal_benefit_decisions(ctx)
        + una_tantum_decisions(ctx)
        + exemption_decisions(ctx, run.contribution_breakdown)
        + amounts.decisions
        + caller_supplied_decisions(
            request.events,
            contract.ccnl,
            request.level_code,
            hourly_terms(ctx),
            request.weekly_rest_day,
        )
    )
