"""Pay the surcharge of the days a fixed term goes on past its agreed term.

The days are those of the calendar, "ogni giorno di continuazione del
rapporto", each a thirtieth of the monthly pay of a full month: a month of
thirty days past the tenth adds 40% of the pay of the month.  A day whose pay
is not due (an unpaid absence) adds nothing.
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.compensation.holiday_bonus.services import pays_month
from italian_payroll_engine.compensation.overrun.results import OverrunSurcharge
from italian_payroll_engine.compensation.overrun.rules import (
    converted_on,
    in_scope,
    overrun_days,
    short_service,
    surcharge_units,
)
from italian_payroll_engine.compensation.sunday_holiday.rules import monthly_pay
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["CONVERTED", "PAST_TERM", "overrun_surcharge"]

_KIND = "fixed_allowance_earning"
_RULE = "law/fixed-term-overrun:dlgs81-2015-art22"
_MONTH_DAYS = 30
#: Notice code of a contract the law has made permanent.
CONVERTED = "fixed_term_converted"
#: Notice code of a month worked past the stated term.
PAST_TERM = "fixed_term_past_its_term"


def _notice(term: date, permanent: date, last: date) -> CalculationIssue:
    """Return the notice of a month past ``term``, which ends on ``last``.

    Returns:
        A notice that does not block: the contract is permanent when
        ``permanent`` has come, else the surcharge rests on ``term``.
    """
    code = PAST_TERM
    told = "each day past it takes the surcharge of D.Lgs. 81/2015 art. 22 c. 1"
    if permanent <= last:
        code = CONVERTED
        told = (
            f"from {permanent.isoformat()} the contract is permanent and is to be "
            "stated so, with no surcharge from that day (D.Lgs. 81/2015 art. 22 c. 2)"
        )
    return CalculationIssue(
        code=code,
        message=(
            f"the employment goes on past {term.isoformat()}, the term stated: "
            f"{told}; if the contract was extended or renewed, state its new "
            "term in FixedTerm.term_ends_on"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        capability="base_salary",
        blocks=False,
    )


def _posted(ctx: RunContext, term: date, days: tuple[date, ...]) -> OverrunSurcharge:
    units = surcharge_units(term, days)
    monthly = monthly_pay(ctx.regular_chain, frozenset())
    amount = money(monthly / _MONTH_DAYS * units)
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.policy_context)
    treatment = _treatment_from_resolution(resolution)
    item_id, payment = f"fixed_term_overrun_{ctx.run_id}", ctx.contract.tctx.payment
    item = FixedAllowanceEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=Decimal(len(days)),
        amount=amount,
        source="Continuazione oltre il termine: D.Lgs. 81/2015 art. 22",
    )
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        ctx.cp,
        payment,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=resolution.policy_id,
    )
    decision = CalculationDecision(
        capability="base_salary",
        status=CalculationStatus.FINAL,
        reason_code="fixed_term_overrun",
        rule=_RULE,
        rule_version=str(ctx.fiscal_year),
        inputs={
            "term_ends_on": term.isoformat(),
            "days": Decimal(len(days)),
            "days_of_pay": units,
            "monthly": monthly,
        },
        amount=amount,
    )
    return OverrunSurcharge(
        items=(item,),
        entries=(entry,),
        decisions=(decision,),
        amount=amount,
        taxed=(treatment.inps, treatment.tfr, treatment.irpef),
    )


def overrun_surcharge(ctx: RunContext) -> OverrunSurcharge:
    """Return the surcharge of the days of the month past the agreed term.

    Returns:
        Nothing on a run that does not pay the month, for a contract art. 22
        is not for or a month within the term; else the surcharge, with the
        notice that names the term.
    """
    request = ctx.request
    terms, period = request.contract_type, request.employment_period
    if (
        not isinstance(terms, FixedTerm)
        or terms.term_ends_on is None
        or period is None
        or not in_scope(ctx)
        or not pays_month(ctx)
    ):
        return OverrunSurcharge()
    term, month = terms.term_ends_on, request.period_id
    first = max(date(month.year, month.month, 1), period.started_on)
    last = date(month.year, month.month, monthrange(month.year, month.month)[1])
    last = last if period.ended_on is None else min(last, period.ended_on)
    if last <= term or short_service(terms, period.started_on, last):
        return OverrunSurcharge()
    unpaid = {
        day
        for event in request.events
        if isinstance(event, AbsenceEvent) and event.no_pay_due
        for day in event.days
    }
    days = overrun_days(period.started_on, term, first, last)
    paid = tuple(day for day in days if day not in unpaid)
    surcharge = _posted(ctx, term, paid) if paid else OverrunSurcharge()
    permanent = converted_on(period.started_on, term)
    return surcharge.with_notice(_notice(term, permanent, last))
