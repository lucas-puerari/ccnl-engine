"""Checks that every fact of a competence year plan reaches a payslip."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.run.models import PayrollRun
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan

__all__ = ["reject_facts_of_unpaid_runs", "reject_unknown_runs"]


def reject_unknown_runs(plan: CompetenceYearPlan, runs: tuple[PayrollRun, ...]) -> None:
    """Reject ``plan.periods`` and ``plan.payment_dates`` naming no run of ``runs``.

    Raises:
        InvalidInputError: When either names a run the year does not compute.
    """
    run_ids = {run.run_id for run in runs}
    for name, named in (
        ("periods", plan.facts_by_run.keys()),
        ("payment_dates", plan.dated_runs),
    ):
        unknown = sorted(set(named) - run_ids)
        if unknown:
            msg = (
                f"{name} names {unknown}, not a run of {plan.year} for this "
                f"calendar and employment (runs: {sorted(run_ids)})"
            )
            raise InvalidInputError(
                msg, field=f"CompetenceYearPlan.{name}", feature="tax_year"
            )


def reject_facts_of_unpaid_runs(
    plan: CompetenceYearPlan,
    runs: tuple[PayrollRun, ...],
    paid: tuple[PayrollRun, ...],
    ended_on: date,
) -> None:
    """Reject facts of a run the termination leaves unpaid.

    Raises:
        InvalidInputError: When ``plan.periods`` names a run of ``runs``
            missing from ``paid``.
    """
    paid_ids = {run.run_id for run in paid}
    unpaid = sorted(
        run.run_id
        for run in runs
        if run.run_id not in paid_ids and run.run_id in plan.facts_by_run
    )
    if not unpaid:
        return
    last = paid[-1].run_id
    msg = (
        f"periods names {unpaid}, not paid: the contractual payment falls "
        f"after the termination on {ended_on.isoformat()}, so {last} "
        f"settles its ratei; put the facts on {last}"
    )
    raise InvalidInputError(msg, field="CompetenceYearPlan.periods", feature="tax_year")
