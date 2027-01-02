"""The days without pay of the runs of a plan, for the extra months."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.named.rules import with_named_leaves
from italian_payroll_engine.extra_month.qualification.services import (
    unknown_accrual_days,
)
from italian_payroll_engine.extra_month.unpaid.rules import unpaid_days

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.run.models import PayrollRun
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan

__all__ = ["plan_unpaid_days"]


def plan_unpaid_days(
    plan: CompetenceYearPlan, runs: Iterable[PayrollRun], ccnl: CCNL | None
) -> tuple[frozenset[date], frozenset[date]]:
    """Return the days without pay of a plan, and those not known.

    The hours of a day are those of the worker in the run of the absence: who
    went from forty hours a week to twenty is absent whole with four.

    Args:
        plan: The competence year.
        runs: Its runs.
        ccnl: The contract, whose clause takes the days off.

    Returns:
        The :func:`~italian_payroll_engine.extra_month.unpaid.rules.unpaid_days` and the
        :func:`~italian_payroll_engine.extra_month.qualification.services.unknown_accrual_days`
        of every run.
    """
    unpaid: frozenset[date] = frozenset()
    unknown: frozenset[date] = frozenset()
    for run in runs:
        facts = plan.facts_by_run.get(run.run_id)
        if facts is None or not facts.events:
            continue
        worker = plan.employment_for(run, plan.payment_for(run).payment_date)
        events = (
            facts.events
            if ccnl is None
            else with_named_leaves(facts.events, ccnl, worker.level_code)
        )
        unpaid |= unpaid_days(events, ccnl, worker)
        unknown |= unknown_accrual_days(events, ccnl, worker)
    return unpaid, unknown
