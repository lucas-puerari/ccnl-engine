"""The ratei a run of a year plan pays: its extra month and its settlements.

A year plan knows the days of the whole year and the hours of every stretch
(its timeline); it counts the ratei of an extra-month run, and those the
last run of an employment liquidates, on them and scales each rateo to
the hours and the leave share it matured at
(:func:`~italian_payroll_engine.extra_month.weight.rules.window_weight`).  A plan
opened on a state reads the weight of the ratei so far from the state the
run opens with.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.change.services import hours_ratio
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import prior_weight
from italian_payroll_engine.extra_month.leave_share.rules import with_leave_share
from italian_payroll_engine.extra_month.reduced_pay.rules import with_reduced_pay
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.weight.rules import window_weight

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
    from italian_payroll_engine.year.competence.run.services import YearPlan

__all__ = ["PlanRatei"]

_ONE = Decimal(1)


@dataclass(frozen=True)
class PlanRatei:
    """The ratei of the runs of a year plan.

    Attributes:
        plan: The competence year.
        year_plan: Its runs, days and accrual rule.
        employment: The employment of the run that pays the ratei.
        history: The state whose recorded weight counts, ``None`` for a
            plan from scratch.
    """

    plan: CompetenceYearPlan
    year_plan: YearPlan
    employment: Employment
    history: PeriodState | None

    def _accrual(
        self, schedule: ExtraMonthSchedule, year: int, outside: frozenset[date]
    ) -> ExtraMonthAccrual:
        year_plan = self.year_plan
        return ExtraMonthAccrual.of(
            schedule,
            year,
            self.plan.employment.employment_period,
            non_accruing_days=year_plan.without(schedule.kind) | outside,
            rule=year_plan.accrual_rule,
            unknown_days=year_plan.unknown_accrual,
            pattern=self.plan.employment.work_pattern,
        )

    def rateo(self, schedule: ExtraMonthSchedule, year: int) -> ExtraMonthAccrual:
        """Return the rateo of the extra-month run of ``schedule``.

        Returns:
            The accrual of the year, scaled to its hours and its leave share.
        """
        paid = hours_ratio(self.employment)
        prior = prior_weight(self.history, schedule.kind, year, paid)
        scale = self._scale(
            lambda outside: self._accrual(schedule, year, outside),
            self.year_plan.without(schedule.kind),
            prior,
        )
        return replace(self._accrual(schedule, year, frozenset()), scale=scale)

    def settlement(self, settled: ExtraMonthAccrual) -> ExtraMonthAccrual:
        """Return ``settled``, liquidated at the end of the employment, scaled.

        Returns:
            The accrual scaled to its hours and its leave share.
        """
        year_plan = self.year_plan
        pattern = self.plan.employment.work_pattern
        window = settled.window
        # The months a vertical part time does not work accrue nothing, as
        # in the count of the ratei settled: the weight divides by the same.
        idle = (
            frozenset()
            if pattern is None
            else pattern.idle_days(window.start, window.end)
        )

        def counted(outside: frozenset[date]) -> ExtraMonthAccrual:
            days = year_plan.without(settled.kind) | outside | idle
            rule = settled.rule
            return replace(
                settled,
                months=rule.qualifying_months(
                    window, ended_on=settled.ended_on, non_accruing_days=days
                ),
                day_units=rule.day_units(
                    window, ended_on=settled.ended_on, non_accruing_days=days
                ),
            )

        paid = hours_ratio(self.employment)
        prior = prior_weight(self.history, settled.kind, settled.window.end.year, paid)
        scale = self._scale(counted, year_plan.without(settled.kind), prior)
        return replace(settled, scale=scale)

    def _scale(
        self,
        accrual_of: Callable[[frozenset[date]], ExtraMonthAccrual],
        days: frozenset[date],
        prior: tuple[date, Decimal] | None,
    ) -> Decimal:
        """Return the factor that pays the ratei at their hours and share.

        Each month weighs its rateo by the hours of its days and by the
        share the CCNL pays for a month the compulsory leave alone makes
        accrue, together
        (:func:`~italian_payroll_engine.extra_month.weight.rules.window_weight`):
        averaging the two over the window would weigh a leave at half time
        as one at full time.  The months up to the prior weight's day keep
        it.

        Args:
            accrual_of: The ratei with the given days not accruing.
            days: The days of the plan that accrue nothing.
            prior: The last day and the weight the state records.

        Returns:
            The weight over the ratei times the hours of the paying run;
            ``1`` when neither the hours nor a leave share change it.
        """
        paid = hours_ratio(self.employment)
        ratios = tuple((day, hours_ratio(e)) for day, e in self.plan.timeline)
        leave = self.year_plan.leave_share
        reduced = (
            self.year_plan.reduced_pay_days
            if accrual_of(frozenset()).kind is ExtraMonthKind.THIRTEENTH
            else {}
        )
        if (
            prior is None
            and leave is None
            and not reduced
            and all(r == paid for _, r in ratios)
        ):
            return _ONE
        pattern = self.plan.employment.work_pattern

        def share(month: ExtraMonthAccrual, others: frozenset[date]) -> Decimal:
            adjusted = with_leave_share(month, days | others, leave, pattern)
            return with_reduced_pay(adjusted, reduced, days | others).scale

        weight = window_weight(accrual_of, ratios, prior, share)
        return weight.scale(paid)
