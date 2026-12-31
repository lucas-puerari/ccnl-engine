"""When the yearly amounts of a fund are charged, and to whom."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["PARTIAL_YEAR_VARIANT", "partial_year_paths", "yearly_share"]

#: Day of January after which an enrolment owes twelfths (FIA reg. art. 6).
_ENROLMENT_DAY = 10
#: Variant of the CCNL limitation on a yearly fund in a year served in part.
PARTIAL_YEAR_VARIANT = "health_fund_partial_year"


def partial_year_paths(ctx: RunContext) -> frozenset[str]:
    """Return the limitation path of a yearly fund in a year served in part.

    A fund charged whole in named months (``charged_in_month`` or
    ``charged_in_months``) is exact for a year served whole; the run of a
    worker hired after 1 January or leaving within the year of the run
    traverses ``<ccnl id>/health_fund_partial_year`` (a limitation only
    the CCNLs that declare it report).  A fund with ``enrolment_twelfths``
    settles the hiring and the dismissal: only another end in the year
    traverses it.

    Returns:
        The path, or nothing.
    """
    period = ctx.request.employment_period
    funds = ctx.contract.ccnl.parameters.health_funds
    if period is None or not any(f.charged_yearly for f in funds):
        return frozenset()
    year = ctx.contract.tctx.competence.year
    ended = period.ended_on
    leaves = ended is not None and ended.year == year
    if all(f.enrolment_twelfths for f in funds if f.charged_yearly):
        open_end = leaves and period.ended_by is not TerminationCause.DISMISSAL
    else:
        open_end = leaves or period.started_on > date(year, 1, 1)
    if not open_end:
        return frozenset()
    return frozenset({f"{ctx.contract.ccnl.meta.ccnl_id}/{PARTIAL_YEAR_VARIANT}"})


def yearly_share(fund: ContractualFund, ctx: RunContext) -> Decimal | None:
    """Return the share of the yearly amounts the run is charged.

    Returns:
        ``None`` for a fund charged a twelfth every month; otherwise the
        share of the month (zero in a month not charged), after the hiring
        and the dismissal of a fund with ``enrolment_twelfths``; zero for a
        worker hired in the year of a fund owed for the staff of the year
        before; one in the month a ``late_entry_whole`` fund first owes who
        came after the month charged, and at the end for who leaves before it
        (``leaver_whole``); zero all the year for such a fund when
        ``Employment.funds_paid_this_year`` names it.
    """
    day = ctx.contract.tctx.competence
    charged = fund.charged_on(day)
    if charged is None:
        return None
    if fund.charged_on_thirteenth and charged:
        charged = ctx.run_kind is RunKind.THIRTEENTH
    given = fund.late_entry_whole and fund.code in (
        ctx.request.funds_paid_this_year or ()
    )
    share = Decimal(1) / fund.yearly_parts if charged and not given else Decimal(0)
    period = ctx.request.employment_period
    if period is None or given:
        return share
    if not fund.enrolment_twelfths:
        return _staff_share(fund, ctx, period, share)
    return _enrolment_share(fund, period, day, share)


def _enrolment_share(
    fund: ContractualFund, period: EmploymentPeriod, day: date, share: Decimal
) -> Decimal:
    """Return the yearly charge settled at enrolment or dismissal.

    Returns:
        Remaining twelfths on late enrolment, remaining instalments on
        dismissal, or the ordinary ``share``.
    """
    start, end = period.started_on, period.ended_on
    if start.year == day.year and start > date(day.year, 1, _ENROLMENT_DAY):
        months_left = Decimal(12 - start.month)
        return months_left / 12 if day.month == start.month else Decimal(0)
    dismissed = period.ended_by is TerminationCause.DISMISSAL
    if end is None or not dismissed or (end.year, end.month) != (day.year, day.month):
        return share
    later = sum(1 for month in fund.charged_in_months if month > day.month)
    return share + Decimal(later) / fund.yearly_parts


def _staff_share(
    fund: ContractualFund, ctx: RunContext, period: EmploymentPeriod, share: Decimal
) -> Decimal:
    """Return the ``share`` of a fund charged whole, after a hiring or an end.

    Returns:
        One in the month a ``late_entry_whole`` fund first owes, or in that of
        the end for a ``leaver_whole`` one; zero for who a ``prior_year_staff``
        fund leaves out.
    """
    day = ctx.contract.tctx.competence
    if _enters_late(fund, period, day) or _leaves_before(fund, period, day):
        return Decimal(1)
    if fund.first_day_staff and period.started_on > date(day.year, 1, 1):
        return Decimal(0)
    if fund.prior_year_staff and period.started_on.year == day.year:
        return Decimal(0)
    return share


def _enters_late(fund: ContractualFund, period: EmploymentPeriod, day: date) -> bool:
    """Return whether the fund first owes the worker in the month of ``day``.

    Returns:
        True in the month of the hiring, or of the day after the prova, when
        it comes after the month of the year the fund is charged in; never
        without ``late_entry_whole``.
    """
    if not fund.late_entry_whole:
        return False
    entered = period.started_on
    if fund.excludes_probation and period.probation_until is not None:
        entered = max(entered, period.probation_until + timedelta(days=1))
    if (entered.year, entered.month) != (day.year, day.month):
        return False
    charged = present(fund.charged_in_month).period_at(day)
    return charged is not None and 0 < present(charged.value) < entered.month


def _leaves_before(fund: ContractualFund, period: EmploymentPeriod, day: date) -> bool:
    """Return whether the employment ends in the month of ``day``, not yet charged.

    Returns:
        True when the end comes before the month of the year the fund is
        charged in; never without ``leaver_whole``.  Who leaves in the prova is
        not covered
        (:func:`~italian_payroll_engine.fund.health.coverage.rules.excluded`).
    """
    end = period.ended_on
    if not fund.leaver_whole or end is None:
        return False
    if (end.year, end.month) != (day.year, day.month):
        return False
    charged = present(fund.charged_in_month).period_at(day)
    return charged is not None and end.month < present(charged.value)
