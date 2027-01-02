"""The variable elements that institutes paid on a full month's pay hold.

Half of the diaria fissa of an operatore di vendita
(:mod:`~italian_payroll_engine.variable_pay.travel.agreed.services`), the average
commissions of a worker paid by them
(:mod:`~italian_payroll_engine.variable_pay.commission.rules`) are not in the pay chain
of
a month: each institute adds them on its own window.  The normal pay of a CCNL may
hold the premiums of the regular shifts too: the average the caller states
(:mod:`~italian_payroll_engine.variable_pay.shift_premium.rules`), or that of a shift
cycle by
its role (:mod:`~italian_payroll_engine.variable_pay.shift_average.rules`).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.presence.rules import ferie_day_rate
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.prior_year.rules import (
    FERIE_ALLOWANCE,
    ferie_allowance,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.variable_pay.commission.rules import (
    extra_month_chain,
    extra_month_commission,
    leave_commission,
    monthly_commission,
    with_commission,
)
from italian_payroll_engine.variable_pay.commission.window.rules import (
    Window,
    role_leave_average,
    suspension_average,
)
from italian_payroll_engine.variable_pay.day_off.rules import day_off_pay
from italian_payroll_engine.variable_pay.shift_average.rules import (
    extra_month_average,
    extra_month_shift_pay,
    ferie_average,
    monthly_average,
    notice_average,
    with_days_off,
)
from italian_payroll_engine.variable_pay.shift_premium.rules import (
    extra_month_supplementary_average,
    monthly_shift_average,
    monthly_supplementary_average,
    shift_average_outside_tfr,
    thirteenth_presence_average,
    thirteenth_shift_average,
    with_shift_average,
)
from italian_payroll_engine.variable_pay.travel.agreed import services as diaria

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "absence_pay",
    "ferie_day_extra",
    "notice_shift_pay",
    "run_commission",
    "run_holiday_pay",
    "run_month_pay",
    "run_pay_share",
    "run_shift_average",
    "suspension_share",
]


def run_month_pay(
    chain: MonthlyPayChain,
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    kind: RunKind,
    fraction: Decimal,
    competence: date,
) -> MonthlyPayChain:
    """Return the chain of the run with the variable elements of an extra month.

    Args:
        chain: Pay chain of the run.
        ccnl: The CCNL of the run.
        request: The request of the run.
        kind: Kind of the run.
        fraction: Part of the extra month matured, 1 on a regular month.
        competence: Competence date of the run.

    Returns:
        ``chain`` itself on a regular month, which pays the elements as such.
    """
    paid = diaria.run_month_pay(chain, ccnl, request, kind)
    average = thirteenth_shift_average(ccnl, request, kind.value)
    paid = with_shift_average(paid, average, ccnl)
    paid = with_commission(
        paid,
        extra_month_supplementary_average(ccnl, request, kind.value),
        code="supplementary_average",
        description="deferred supplementary work in extra months",
    )
    paid = with_commission(
        paid,
        thirteenth_presence_average(ccnl, request, kind.value),
        code="thirteenth_presence_average",
        description="annual average of GPG night and risk allowances",
        tfr=False,
    )
    paid = extra_month_average(paid, ccnl, request, kind.value, fraction)
    paid = extra_month_chain(paid, ccnl, request, kind.value, competence)
    return with_commission(paid, extra_month_commission(ccnl, request, kind.value))


def absence_pay(
    chain: MonthlyPayChain,
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    competence: date,
    month: MonthlyPayChain,
    repo: KnowledgeRepository,
) -> MonthlyPayChain:
    """Return the chain of a month with the elements of its paid days off.

    Args:
        chain: Pay chain of the run.
        ccnl: The CCNL of the run.
        request: The request of the run, with its events.
        competence: Competence date of the run.
        month: Pay chain of a whole month.
        repo: The knowledge of the run, with the national holidays.

    Returns:
        ``chain`` with the diaria share and the commissions of the ferie and
        paid permits, the average shift premium of the ferie and holidays, and
        the ferie allowance of the year before.
    """
    paid = diaria.absence_pay(chain, ccnl, request, competence)
    holidays = repo.load_national_holidays().in_year(competence.year)
    paid = with_days_off(paid, ccnl, request, competence, month, holidays)
    rest = (
        event
        for event in request.events
        if isinstance(event, LeaveTakenEvent)
        and event.bucket in {LeaveBucket.FERIE, LeaveBucket.ROL}
    )
    rest_events = tuple(rest)
    rules = ccnl.work_rules
    if rules is not None and rules.shift_premiums_on_leave is not None:
        average = monthly_shift_average(ccnl, request)
        if average:
            paid = with_shift_average(
                paid, day_off_pay(ccnl, request, competence, average, rest_events), ccnl
            )
    average = monthly_supplementary_average(ccnl, request)
    if average:
        paid = with_commission(
            paid,
            day_off_pay(
                ccnl,
                request,
                competence,
                average,
                (event for event in rest_events if event.bucket is LeaveBucket.FERIE),
            ),
            code="supplementary_average",
            description="deferred supplementary work on ferie",
        )
    paid = with_commission(
        paid,
        ferie_allowance(ccnl, request, competence),
        code=FERIE_ALLOWANCE,
        description="ferie allowance on the variable pay of the year before",
        tfr=False,
    )
    return with_commission(paid, leave_commission(ccnl, request, competence))


def run_commission(ctx: RunContext, window: Window = Window.OTHER) -> Decimal:
    """Return the monthly commissions an institute of the run pays.

    Returns:
        The stated average of ``window``, zero without one.
    """
    return monthly_commission(ctx.contract.ccnl, ctx.request, window)


def _stated_shift_average(ctx: RunContext) -> Decimal:
    return monthly_shift_average(ctx.contract.ccnl, ctx.request)


def run_shift_average(ctx: RunContext) -> Decimal:
    """Return the monthly average premium of the shift cycle of the worker.

    Returns:
        That of the sickness, the injury, the maternity and the holidays on a
        Sunday.
    """
    return monthly_average(ctx.regular_chain, ctx.contract.ccnl, ctx.request)


def ferie_day_extra(ctx: RunContext) -> Decimal:
    """Return what a day of ferie left holds beyond its share of the monthly pay.

    The allowance in lieu is measured on the pay of the ferie taken (Court of
    Justice, C-350/06, par. 61; art. 7 Directive 2003/88).

    Returns:
        The daily allowances the CCNL puts in the ferie, the average shift
        premium and the average commissions of a role whose ferie hold them.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    competence = ctx.contract.tctx.competence
    daily = ferie_day_rate(
        ccnl.parameters.daily_presence_allowances, competence, request.held_roles
    )
    average = ferie_average(ctx.regular_chain, ccnl, request)
    average += role_leave_average(ccnl, request)
    return daily + day_off_pay(
        ccnl,
        request,
        competence,
        average + monthly_supplementary_average(ccnl, request),
        (),
        Decimal(1),
    )


def notice_shift_pay(
    ctx: RunContext, chain: MonthlyPayChain, payments: Decimal
) -> tuple[Decimal, Decimal]:
    """Return the average shift premium of the notice indemnity.

    Art. 2121 c.c. counts "ogni altro compenso di carattere continuativo": it is
    that of a worker on shifts when the employment ends.

    Args:
        ctx: The run that closes the employment.
        chain: Pay chain of the month in force at the end.
        payments: Monthly payments of a year of the CCNL.

    Returns:
        ``(monthly, unpaid)``: the average of a month, and what the extra months
        of a year leave out of it: all of it but the part of the tredicesima.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    average = notice_average(chain, ccnl, request)
    thirteenth, _ = extra_month_shift_pay(chain, ccnl, request, "thirteenth")
    return average, average * (payments - 12) - thirteenth


def run_holiday_pay(ctx: RunContext) -> Decimal:
    """Return the monthly variable elements a holiday on a Sunday pays.

    Returns:
        The average commissions and the average shift premiums.
    """
    return run_commission(ctx) + _stated_shift_average(ctx) + run_shift_average(ctx)


def run_pay_share(ctx: RunContext, window: Window = Window.OTHER) -> Decimal:
    """Return the monthly variable elements an institute of the run pays.

    Returns:
        The diaria share, the average commissions of ``window`` and the average
        shift premiums.
    """
    commission = run_commission(ctx, window)
    return diaria.run_pay_share(ctx) + commission + _stated_shift_average(ctx)


def suspension_share(ctx: RunContext) -> Decimal:
    """Return the monthly variable elements the TFR of a suspension holds.

    The one source of what art. 2120 c. 3 c.c. adds to the base for the days away:
    :func:`~italian_payroll_engine.variable_pay.reflection.policies.suspension_tfr`
    takes the
    part of the days.

    Returns:
        The diaria share, the average shift premiums and the average commissions,
        also of a worker whose absences are paid without them (Alimentaristi
        cooperative art. 57); no premiums where the TFR leaves them out.  A cycle
        by its role is in the TFR (Chimica art. 42, "indennità di turno").
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    average = suspension_average(ccnl, request) or Decimal(0)
    shifts = _stated_shift_average(ctx) - shift_average_outside_tfr(ccnl, request)
    return diaria.run_pay_share(ctx) + average + shifts + run_shift_average(ctx)
