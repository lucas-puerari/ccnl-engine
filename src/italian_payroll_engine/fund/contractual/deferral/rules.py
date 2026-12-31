"""Contribution of a new hire that starts from the fourth month (Prevedi).

Accord of 4 July 2025 with the addendum of 15 July 2025, for the workers
hired from 1 October 2025: the contractual contribution "è dovuto solo per i
rapporti di lavoro che abbiano una durata superiore a tre mesi", a fraction
of a month under 15 days not counted and one of 15 or more counted whole
(point 1); it is paid "a decorrere dal quarto mese", that month paying the
first three too (point 2); an employment of up to three months receives at
its end a sum in its place (point 3); a worker who already paid more than the
contractual contribution into the fund in an earlier employment owes it from
the first month (point 4).
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.services import standard_calendar
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.qualification.services import (
    worker_accrual_rule,
)
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.fund.contractual.deferral.models import (
        ContributionDeferral,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "NewHire",
    "counted_months",
    "deferral_issue",
    "deferred_ratei",
    "new_hire",
]


@dataclass(frozen=True)
class NewHire:
    """Where a run stands in the first months of a new hire.

    Attributes:
        rule: The deferral of the CCNL.
        months: Months counted from the hire to the end of the run's month,
            or to the last day of work in it.
        counts: Whether the month of the run is one of them.
    """

    rule: ContributionDeferral
    months: int
    counts: bool

    @property
    def waiting(self) -> bool:
        """Whether the contribution is not owed yet."""
        return self.months <= self.rule.months

    @property
    def catches_up(self) -> bool:
        """Whether the run pays the months that waited too."""
        return self.counts and self.months == self.rule.months + 1


def _month_end(year: int, month: int) -> date:
    return date(year, month, calendar.monthrange(year, month)[1])


def counted_months(start: date, end: date, minimum_days: int) -> int:
    """Return the months of an employment from ``start`` to ``end``.

    Returns:
        The calendar months with at least ``minimum_days`` days of it.
    """
    count, first = 0, start
    while first <= end:
        last = min(_month_end(first.year, first.month), end)
        count += (last - first).days + 1 >= minimum_days
        years, month = divmod(first.month, 12)
        first = date(first.year + years, month + 1, 1)
    return count


def _covered(ctx: RunContext) -> tuple[ContributionDeferral, EmploymentPeriod] | None:
    """Return the deferral and the employment of a worker it covers.

    Returns:
        ``None`` for a CCNL without the clause, an unknown day of hire and
        a worker hired before the clause.
    """
    spec = ctx.contract.ccnl.parameters.contractual_fund_contribution
    period = ctx.request.employment_period
    rule = None if spec is None else spec.deferral
    if rule is None or period is None or period.started_on < rule.hired_from:
        return None
    return rule, period


def new_hire(ctx: RunContext) -> NewHire | None:
    """Return where the run stands in the deferral of the contribution.

    Returns:
        ``None`` for a worker the clause does not cover or who already paid
        more into the fund (``Employment.paid_into_fund_before``).
    """
    covered = _covered(ctx)
    if covered is None or ctx.request.paid_into_fund_before:
        return None
    rule, period = covered
    month = ctx.request.period_id
    end = _month_end(month.year, month.month)
    if period.ended_on is not None:
        end = min(end, period.ended_on)
    minimum = rule.month_minimum_days
    first = max(date(month.year, month.month, 1), period.started_on)
    return NewHire(
        rule,
        months=counted_months(period.started_on, end, minimum),
        counts=counted_months(first, end, minimum) == 1,
    )


def deferred_ratei(ctx: RunContext) -> int:
    """Return the ratei of the extra months a new hire was paid while waiting.

    The contribution is owed on the extra months "in relazione ai ratei
    maturati" (CNCE vademecum): those paid in a month before the run waited
    with it, and the fourth month pays them too.

    Returns:
        The ratei, zero when no extra month was paid since the hire.
    """
    request, ccnl = ctx.request, ctx.contract.ccnl
    period, now = present(request.employment_period), request.period_id
    rule = worker_accrual_rule(ccnl, request.level_code, request.category)
    ratei = 0
    for year in range(period.started_on.year, now.year + 1):
        for extra in standard_calendar(
            ccnl, year, ctx.contract.tctx.competence
        ).extra_months:
            hired = (period.started_on.year, period.started_on.month)
            if hired <= (year, extra.payment_month) < (now.year, now.month):
                ratei += ExtraMonthAccrual.of(extra, year, period, rule=rule).months
    return ratei


def deferral_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a new hire whose earlier contributions are unknown.

    Returns:
        A provisional, non-blocking notice in the months the answer changes,
        up to the fourth; ``None`` otherwise.
    """
    if ctx.request.paid_into_fund_before is not None:
        return None
    hire = new_hire(ctx)
    if hire is None or not (hire.waiting or hire.catches_up):
        return None
    return CalculationIssue(
        code="fund_contributions_before_unknown",
        capability="pension_fund_contribution",
        message=(
            "the contractual fund contribution of a new hire starts from the "
            f"month after the first {hire.rule.months}, unless the worker already "
            "paid the TFR or a percentage into the fund in an earlier employment: "
            "computed as if not; state Employment.paid_into_fund_before"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.FACT,
        fact="paid_into_fund_before",
        blocks=False,
    )
