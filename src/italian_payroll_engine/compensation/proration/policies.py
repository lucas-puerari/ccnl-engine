"""Which run posts the monthly pay of a month, and the employed days it pays."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.proration.results import RunProration
from italian_payroll_engine.run.models import PayrollRun, RunKind

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["PAYING_KINDS", "partial_span", "unposted"]

#: Who posts the monthly pay of an adjustment run's month.
_CORRECTED_RUN = "corrected_run"
#: Kinds of run that may post the monthly pay of their month.
PAYING_KINDS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})


def _posted_by(request: PeriodCalculationRequest, run_kind: RunKind) -> str | None:
    """Return the run that posts the monthly pay instead of this one.

    Returns:
        ``corrected_run`` for an adjustment, the regular run of the month
        for a termination run after it, ``None`` otherwise.
    """
    if run_kind is RunKind.ADJUSTMENT:
        return _CORRECTED_RUN
    if run_kind is not RunKind.TERMINATION:
        return None
    month = request.period_id
    regular = PayrollRun.regular(month.year, month.month).identifier
    closed = request.opening_state.accrual.competence_runs
    return str(regular) if regular in closed else None


def unposted(
    request: PeriodCalculationRequest, run_kind: RunKind
) -> RunProration | None:
    """Return the proration of a run that posts no monthly pay, if it is one.

    Returns:
        A proration naming the run that posts the monthly pay, or marking a
        month not worked; ``None`` when the run may post it.
    """
    posted_by = _posted_by(request, run_kind)
    if posted_by is not None:
        return RunProration(span=None, posted_by=posted_by)
    if _idle(request, run_kind):
        return RunProration(span=None, idle=True)
    return None


def _idle(request: PeriodCalculationRequest, run_kind: RunKind) -> bool:
    """Return whether the run would post the pay of a month not worked.

    Returns:
        ``True`` for a regular or termination run of a month outside the
        months of the work pattern; ``False`` for an extra-month run, whose
        rateo already leaves out the months not worked.
    """
    pattern = request.work_pattern
    return (
        run_kind in PAYING_KINDS
        and pattern is not None
        and not pattern.works_in(request.period_id.month)
    )


def partial_span(
    request: PeriodCalculationRequest, run_kind: RunKind
) -> tuple[date, date] | None:
    """Return the employed span of a partly employed month the run pays.

    Returns:
        ``None`` for an extra-month run, an untracked employment or a fully
        employed month.
    """
    period: EmploymentPeriod | None = request.employment_period
    month = request.period_id
    if (
        run_kind not in PAYING_KINDS
        or period is None
        or period.covers_month(month.year, month.month)
    ):
        return None
    return period.span_in_month(month.year, month.month)
