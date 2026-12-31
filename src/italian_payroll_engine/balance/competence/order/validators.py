"""Order in which the competence runs of an employment close."""

from __future__ import annotations

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId, RunKind

__all__ = ["check_next"]

_FEATURE = "accrual_state"
_FIELD = "EmploymentAccrualState.competence_runs"


def check_next(closed: tuple[PayrollRunId, ...], run_id: PayrollRunId) -> None:
    """Check that ``run_id`` can close after the runs ``closed``.

    Raises:
        InvalidInputError: When ``run_id``, or the extra month of its year
            paid in another month, is in ``closed``; when it is a
            regular month and a later regular month of its competence year
            is in ``closed``; or when a termination run of its competence
            year is in ``closed`` and ``run_id`` is not an adjustment.
    """
    twin = next((r for r in closed if r.payment_key == run_id.payment_key), None)
    if twin is not None:
        msg = (
            f"run '{run_id}' is already closed as '{twin}': a run closes once, "
            "an extra month once per year whatever its month"
        )
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
    if run_id.kind is RunKind.ADJUSTMENT:
        return
    same_year = [r for r in closed if r.year == run_id.year]
    termination = next((r for r in same_year if r.kind is RunKind.TERMINATION), None)
    if termination is not None:
        msg = (
            f"run '{run_id}' cannot close: the termination run '{termination}' "
            "ended the employment this state belongs to, and only an "
            "adjustment run closes after it.  A rehire is a new employment: "
            "open its first run with PeriodState.zero() and the employment "
            "period of the rehire; the income and the days of the earlier "
            "employment are then not merged into its withholding"
        )
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
    blocking = []
    if run_id.kind is RunKind.REGULAR:
        blocking = [
            r for r in same_year if r.kind is RunKind.REGULAR and r.month > run_id.month
        ]
    if blocking:
        msg = (
            f"run '{run_id}' is out of order: run '{blocking[0]}' of competence "
            f"year {run_id.year} is already closed"
        )
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
