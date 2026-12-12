"""One run of a year plan, computed on the four paths a caller can take.

A run can be computed as part of its competence year, of its tax year, of
the plan resumed from the state the run before it closed, or on its own
from that state.  On the same facts and payments the four must agree:
amounts, closing state, decisions and blockers.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from ccnl_engine import PayrollEngine, PeriodInput, TaxYearPlan
from ccnl_engine.balance.models import PeriodState

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine import CompetenceYearPlan, PeriodResult

ENGINE = PayrollEngine.bundled()

__all__ = ["ENGINE", "FourPaths", "four_paths"]


@dataclass(frozen=True)
class FourPaths:
    """The same run on each path.

    Attributes:
        competence: In its competence year.
        tax: In its tax year, opened on the plan's opening state.
        resumed: First run of the plan resumed from the state before it.
        single: Computed alone on the state before it.
    """

    competence: PeriodResult
    tax: PeriodResult
    resumed: PeriodResult
    single: PeriodResult

    def all(self) -> dict[str, PeriodResult]:
        """Return the four results by path.

        Returns:
            ``competence``, ``tax``, ``resumed`` and ``single``.
        """
        return {
            "competence": self.competence,
            "tax": self.tax,
            "resumed": self.resumed,
            "single": self.single,
        }

    def gross(self) -> dict[str, Decimal]:
        """Return the gross of each path.

        Returns:
            The gross by path.
        """
        return {name: result.period_gross for name, result in self.all().items()}

    def summaries(self) -> dict[str, tuple[object, ...]]:
        """Return what each path must agree on.

        Returns:
            Gross, net, payability, closing state, the decisions with their
            amounts and the blockers, by path.
        """
        return {name: _summary(result) for name, result in self.all().items()}


def _summary(result: PeriodResult) -> tuple[object, ...]:
    decisions = sorted(
        (d.capability, d.reason_code, d.status.value, str(d.amount))
        for d in result.decisions
    )
    blockers = sorted(
        (b.code.value, str(b.feature), str(b.detail)) for b in result.blockers
    )
    return (
        result.period_gross,
        result.period_net,
        result.is_payable,
        result.closing_state,
        tuple(decisions),
        tuple(blockers),
    )


def four_paths(plan: CompetenceYearPlan, run_id: str) -> FourPaths:
    """Compute the run ``run_id`` of ``plan`` on the four paths.

    Args:
        plan: A competence year whose runs are all paid in its tax year.
        run_id: The run, e.g. ``"2026-12-thirteenth"``.

    Returns:
        The run on each path.
    """
    year = ENGINE.calculate_competence_year(plan)
    runs = [r.run.run_id if r.run else "" for r in year.period_results]
    index = runs.index(run_id)
    competence = year.period_results[index]
    tax = ENGINE.calculate_tax_year(
        TaxYearPlan(
            plan.year,
            (replace(plan, opening_state=None),),
            opening_state=plan.opening_state,
        )
    ).period_results[index]
    before = (
        year.period_results[index - 1].closing_state
        if index
        else plan.opening_state or PeriodState.zero()
    )
    resumed = ENGINE.calculate_competence_year(
        replace(plan, opening_state=before)
    ).period_results[0]
    run = competence.run
    assert run is not None
    single = ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=competence.payment_date,
            employment=plan.employment_for(run, competence.payment_date),
            employer=plan.employer,
            facts=plan.facts_for(run),
            current_year=plan.current_year,
            prior_year=plan.prior_year,
            opening_state=before,
        )
    )
    return FourPaths(competence, tax, resumed, single)
