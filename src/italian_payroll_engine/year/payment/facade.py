"""The payments of a year plan and its next run, on the engine's facade.

A plan resolves the date of each run with the CCNL: an extra month paid on
its contractual day (Commercio: the quattordicesima on 1 July, the
tredicesima on 24 December), a date the plan names, an alternative
calendar.  :meth:`PlanFacade.plan_payments` returns those payments, and
:meth:`PlanFacade.calculate_next_period` computes the next run of the plan
from a state as the whole year computes it: stretches, ratei, suspensions
and tax-year order included, without rebuilding a ``PeriodInput`` by hand.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import localcontext
from typing import TYPE_CHECKING

from italian_payroll_engine.amount.policies import ENGINE_CONTEXT
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.input.services import competence_plan
from italian_payroll_engine.validators import require_instance
from italian_payroll_engine.year.competence.services import calculate_competence_year
from italian_payroll_engine.year.payment.closed.rules import check_closed_payments
from italian_payroll_engine.year.payment.sequence.validators import (
    validate_competence_order,
)
from italian_payroll_engine.year.payment.services import prepare_year

if TYPE_CHECKING:
    from italian_payroll_engine.assurance.policies import EngineMode
    from italian_payroll_engine.calendar.payment.models import PaymentId
    from italian_payroll_engine.pay_item.policies import PolicyResolver
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan

__all__ = ["PlanFacade"]


class PlanFacade:
    """The plan methods of :class:`~italian_payroll_engine.PayrollEngine`."""

    _repo: KnowledgeRepository
    _resolver: PolicyResolver
    _mode: EngineMode

    def plan_payments(self, plan: CompetenceYearPlan) -> tuple[PaymentId, ...]:
        """Return the calendar of the plan: every run with the day it is paid.

        The calendar is the inventory of the year, the runs a state already
        closed included; :meth:`remaining_payments` lists those still to
        compute.  It is checked as the calculation checks it: a plan the
        calculation refuses is refused here.

        Args:
            plan: The competence year.

        Returns:
            Each run with the day it is paid, in the order
            :meth:`calculate_competence_year` computes them (payment date,
            then run order on the same day); a run the bundle does not cover
            is left out (``uncovered_runs`` of the year).  Payment dates that
            close an earlier month after a later one, or move a run the
            opening state closed with another payment, raise the
            ``InvalidInputError`` of the calculation.
        """
        return self._executable(plan, None, remaining=False)

    def remaining_payments(
        self, plan: CompetenceYearPlan, state: PeriodState | None = None
    ) -> tuple[PaymentId, ...]:
        """Return the runs of the plan ``state`` has not closed, as they are paid.

        Args:
            plan: The competence year.
            state: The state to resume from; ``None`` takes
                ``plan.opening_state``.

        Returns:
            The payments still to compute, in calculation order; empty once
            ``state`` closed every run of the plan.  A ``state`` that is not a
            state, payment dates out of competence order, or a run ``state``
            closed with another payment raise ``InvalidInputError``.
        """
        require_instance(
            state, PeriodState, "state", feature="competence_year", optional=True
        )
        return self._executable(plan, state, remaining=True)

    def _executable(
        self, plan: CompetenceYearPlan, state: PeriodState | None, *, remaining: bool
    ) -> tuple[PaymentId, ...]:
        plan = competence_plan(plan)
        opening = state or plan.opening_state or PeriodState.zero()
        with localcontext(ENGINE_CONTEXT):
            prepared = prepare_year(plan, self._repo)
        validate_competence_order(
            prepared.payments, opening, "CompetenceYearPlan.payment_dates"
        )
        check_closed_payments(prepared.payments, opening)
        closed = set(opening.accrual.competence_runs) if remaining else set()
        payments = (
            p.payment for p in prepared.payments if p.payment.run_id not in closed
        )
        return tuple(
            sorted(payments, key=lambda p: (p.payment_date, p.run_id.order_key))
        )

    def calculate_next_period(
        self, plan: CompetenceYearPlan, state: PeriodState | None = None
    ) -> PeriodResult:
        """Compute the first run of the plan that ``state`` has not closed.

        The run is computed as :meth:`calculate_competence_year` computes it
        opened on ``state``: same payment, request and result.  Feed its
        ``closing_state`` back to compute the run after it.

        Args:
            plan: The competence year.
            state: The state the run opens with; ``None`` takes
                ``plan.opening_state``.

        Returns:
            The result of the run.

        Raises:
            InvalidInputError: When ``state`` is not a state or has closed
                every run of the plan.
        """
        require_instance(
            state, PeriodState, "state", feature="competence_year", optional=True
        )
        plan = competence_plan(plan)
        opening = plan.opening_state if state is None else state
        with localcontext(ENGINE_CONTEXT):
            year = calculate_competence_year(
                replace(plan, opening_state=opening),
                repo=self._repo,
                resolver=self._resolver,
                bundle_version=self._repo.bundle_version,
                mode=self._mode,
                limit=1,
            )
        if not year.period_results:
            msg = f"the state has closed every run of the plan of {plan.year}"
            raise InvalidInputError(msg, field="state", feature="competence_year")
        return year.period_results[0]
