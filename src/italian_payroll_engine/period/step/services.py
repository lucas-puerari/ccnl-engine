"""Steps of one run: events, amounts and decisions.

Each step reads the run context and the outputs of the steps before it; the
steps only orchestrate, the formulas live in the collaborators they call.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.attendance.services import attendance_award
from italian_payroll_engine.compensation.holiday_bonus.services import holiday_bonus
from italian_payroll_engine.compensation.hourly.services import (
    percentage_decisions,
    percentage_settlement,
)
from italian_payroll_engine.compensation.individual.rules import (
    individual_element_decisions,
)
from italian_payroll_engine.compensation.legacy_holiday.services import (
    legacy_holiday_payment,
)
from italian_payroll_engine.compensation.loyalty.services import loyalty_award
from italian_payroll_engine.compensation.meal.services import meal_benefit_decisions
from italian_payroll_engine.compensation.overrun.services import overrun_surcharge
from italian_payroll_engine.compensation.raccordo.services import erc_settlement
from italian_payroll_engine.compensation.season_end.services import season_end_bonus
from italian_payroll_engine.compensation.second_level.rules import (
    second_level_decisions,
)
from italian_payroll_engine.compensation.sunday_holiday.services import sunday_holiday
from italian_payroll_engine.compensation.una_tantum.services import (
    una_tantum_decisions,
)
from italian_payroll_engine.contribution.building.services import (
    building_decisions,
    building_reduced,
)
from italian_payroll_engine.contribution.ceiling.services import (
    IvsCeiling,
    ivs_ceiling_decision,
    run_ivs_ceiling,
)
from italian_payroll_engine.contribution.exemption.mothers.services import mother_cap
from italian_payroll_engine.contribution.exemption.services import (
    exempted,
    exemption_decisions,
)
from italian_payroll_engine.contribution.exemption.social.services import social_relief
from italian_payroll_engine.contribution.minimum_base.end.rules import with_end_pay
from italian_payroll_engine.contribution.minimum_base.services import run_minimum_base
from italian_payroll_engine.decision.rules import contract_decisions_for_run
from italian_payroll_engine.extra_month.decision.services import accrual_decisions
from italian_payroll_engine.extra_month.insurer.services import withheld_ratei
from italian_payroll_engine.extra_month.settlement.run.services import run_settlement
from italian_payroll_engine.fund.assistance.policies import assistance_decision
from italian_payroll_engine.fund.contractual.end_sum.services import end_sum
from italian_payroll_engine.fund.health.run.services import run_funds
from italian_payroll_engine.leave.insurer.services import withheld_ferie
from italian_payroll_engine.leave.permit.monetised.services import (
    monetised_permit_payment,
)
from italian_payroll_engine.leave.services import run_leave
from italian_payroll_engine.pay_item.rounding.policies import contribution_base
from italian_payroll_engine.pension_fund.decision.services import (
    pension_decision,
    pension_unresolved,
)
from italian_payroll_engine.period.amount.services import _compute_amounts
from italian_payroll_engine.period.context.request.window_terms.services import (
    window_chains,
)
from italian_payroll_engine.period.context.year_end.services import (
    bank_pay_change,
    year_end_pay_change,
)
from italian_payroll_engine.period.decision.override.services import (
    caller_supplied_decisions,
)
from italian_payroll_engine.period.decision.services import base_stage_decisions
from italian_payroll_engine.period.payslip.services import check_absences_within_pay
from italian_payroll_engine.period.step.input.death.services import (
    run_death_month_balance,
)
from italian_payroll_engine.period.step.input.services import (
    amounts_input,
    variable_events,
)
from italian_payroll_engine.seniority.services import (
    run_seniority,
    seniority_decision,
)
from italian_payroll_engine.severance.public.services import public_tfr_reduction
from italian_payroll_engine.severance.revaluation.services import (
    tfr_revaluation_decisions,
)
from italian_payroll_engine.sickness.month.validators import (
    WITH_UNPAID_ABSENCE,
)
from italian_payroll_engine.working_time.hourly.services import hourly_terms

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.amount.types import _PeriodAmounts
    from italian_payroll_engine.contribution.minimum_base.results import MinimumBase
    from italian_payroll_engine.contribution.results import ContributionBreakdown
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.irpef.results import TaxComputation
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan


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

    Unpaid absences above the pay of the run are rejected first.

    Returns:
        The totals, items and entries of events, settlements and leave.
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
    leave = run_leave(
        ctx, bank_pay_change(ctx), lambda year: year_end_pay_change(ctx, year)
    )
    ratei = withheld_ratei(ctx, events.totals)
    ferie = withheld_ferie(ctx, events.totals.insurer_ferie, leave.account)
    parts = (  # noqa: RUF005
        settlement,
        erc,
        reduction,
        hourly,
        run_funds(ctx).settlement,
        leave,
        sunday_holiday(ctx),
        loyalty_award(ctx),
        holiday_bonus(ctx),
        season_end_bonus(ctx),
        attendance_award(ctx),
        end_sum(ctx),
        run_death_month_balance(ctx),
        overrun_surcharge(ctx),
        ratei,
        ferie,
    ) + paid
    totals = with_end_pay(ctx, events.totals, (settlement, ratei), (leave, ferie))
    for part in parts:
        totals = part.added_to(totals)
    return RunEvents(
        totals,
        events.items + tuple(item for part in parts for item in part.items),
        events.entries + tuple(entry for part in parts for entry in part.entries),
    )


def run_amounts(ctx: RunContext, totals: _EventTotals) -> RunAmounts:
    """Compute contributions, taxable income, IRPEF and surtax of the run.

    Returns:
        The amounts on the minimum INPS base of the month, or on the actual
        base when the pay is less than the contributions on the minimum.
    """
    minimum = run_minimum_base(ctx, totals)
    run = _amounts_on(ctx, totals, minimum)
    borne = None if minimum is None else minimum.within_pay(run.amounts.inps_employee)
    return run if borne is minimum else _amounts_on(ctx, totals, borne)


def _amounts_on(
    ctx: RunContext, totals: _EventTotals, minimum: MinimumBase | None
) -> RunAmounts:
    """Compute the amounts of the run with ``minimum`` as its INPS minimum.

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
    amounts, breakdown = building_reduced(ctx, amounts, breakdown)
    return RunAmounts(
        amounts, breakdown, tax, plan, ivs, minimum, whole_euro=whole_euro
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
    return (
        base_stage_decisions(ctx, totals, run)
        + ivs_decision
        + accrual_decisions(ctx)
        + percentage_decisions(ctx)
        + contract_decisions_for_run(ctx, seniority_decision(ctx, run_seniority(ctx)))
        + ((pension,) if pension is not None else ())
        + ((assistance,) if assistance is not None else ())
        + tfr_revaluation_decisions(ctx)
        + (() if totals.renewal is None else (totals.renewal,))
        + run_funds(ctx).decisions
        + individual_element_decisions(ctx)
        + second_level_decisions(ctx)
        + totals.decisions
        + meal_benefit_decisions(ctx)
        + una_tantum_decisions(ctx)
        + exemption_decisions(ctx, run.contribution_breakdown)
        + building_decisions(ctx, run.contribution_breakdown)
        + amounts.decisions
        + caller_supplied_decisions(
            request.events,
            contract.ccnl,
            request.level_code,
            hourly_terms(ctx),
            request.weekly_rest_day,
        )
    )
