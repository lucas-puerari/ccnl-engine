"""Pay the bonus of the end of the season with the run that closes it.

Terme Federterme art. 38.  The worker is one hired for the season
(:func:`~italian_payroll_engine.compensation.seasonal.rules.seasonal_engagement`).  The
bonus is taxed pay with contributions, out of the TFR base.  Of the absences
in a fraction of a month, those stated on the closing run for whose days no
pay is due are taken off; the engine keeps no list of those of the month of
the hire.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.compensation.holiday_bonus.services import (
    HolidayBonusSettlement,
)
from italian_payroll_engine.compensation.season_end.rules import season_months
from italian_payroll_engine.compensation.seasonal.rules import seasonal_engagement
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _make_entry, _require_resolution

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["CODE", "season_end_bonus"]

_KIND = "fixed_allowance_earning"
#: Allowance code of the bonus on the payslip.
CODE = "PREMIO_FINE_STAGIONE"


def season_end_bonus(ctx: RunContext) -> HolidayBonusSettlement:
    """Return the bonus the run pays, with its earning, entry and decision.

    Returns:
        Nothing for a CCNL without the clause, a run that does not close the
        employment, a worker not hired for the season or a level the clause
        does not name; else the amount of the months of the contract.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    clause, period = ccnl.parameters.season_end_bonus, request.employment_period
    if (
        clause is None
        or period is None
        or period.ended_on is None
        or not ctx.closes_employment
        or not seasonal_engagement(ccnl, request)
    ):
        return HolidayBonusSettlement()
    series = clause.rate_of(request.level_code)
    if series is None:
        return HolidayBonusSettlement()
    rule, version = _ccnl_rule(ccnl, ctx.contract.tctx.competence.year)
    with rule_scope(ruleset=rule, feature="base_salary"):
        monthly = series.value_at(period.ended_on)
    absent = frozenset(
        day
        for e in request.events
        if isinstance(e, AbsenceEvent) and (e.no_pay_due or e.suspends_accrual)
        for day in e.days
    )
    months = season_months(
        period.started_on, period.ended_on, absent, clause.day_divisor
    )
    amount = money(monthly * months)
    policy_id = _require_resolution(ctx.resolver, _KIND, ctx.policy_context).policy_id
    item_id, payment = f"season_end_{ctx.run_id}", ctx.contract.tctx.payment
    item = FixedAllowanceEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=months,
        amount=amount,
        source="Premio di fine stagione",
        allowance_code=CODE,
    )
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        ctx.cp,
        payment,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=policy_id,
    )
    decision = CalculationDecision(
        capability="base_salary",
        status=CalculationStatus.FINAL,
        reason_code="season_end_bonus_paid",
        rule=f"{rule}:parameters.season_end_bonus",
        rule_version=version,
        source=clause.provenance.location,
        inputs={"months": months, "monthly": monthly},
        amount=amount,
    )
    return HolidayBonusSettlement(
        items=(item,),
        entries=(entry,),
        decisions=(decision,),
        amount=amount,
        taxed=(True, False, True),
    )
