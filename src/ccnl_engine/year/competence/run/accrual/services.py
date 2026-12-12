"""The ratei a run of a year plan pays: its extra month and its settlements.

A year plan knows the days of the whole year and the hours of every stretch
(its timeline); it counts the ratei of an extra-month run, and those the
last run of an employment liquidates, on them and scales each rateo to
the hours it matured at
(:func:`~ccnl_engine.employment.change.services.rateo_scale`).  A plan
opened on a state reads the weight of the ratei so far from the state the
run opens with.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.employment.change.services import (
    hours_ratio,
    rateo_scale,
    stretch_ratio,
)
from ccnl_engine.extra_month.balance.models import prior_weight
from ccnl_engine.extra_month.days import absence_days
from ccnl_engine.extra_month.leave_share import with_leave_share
from ccnl_engine.extra_month.models import ExtraMonthAccrual

if TYPE_CHECKING:
    from collections.abc import Callable

    from ccnl_engine.balance.models import PeriodState
    from ccnl_engine.employment.inputs import Employment
    from ccnl_engine.extra_month.schedule.models import ExtraMonthSchedule
    from ccnl_engine.year.competence.inputs import CompetenceYearPlan
    from ccnl_engine.year.competence.run.services import YearPlan

__all__ = ["PlanRatei"]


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
        prior = prior_weight(self.history, schedule.kind, year)
        accrual = self._accrual(schedule, year, frozenset())
        if self.year_plan.leave_share is not None:
            scale = self._by_month(
                lambda outside: self._accrual(schedule, year, outside),
                self.year_plan.without(schedule.kind),
                prior,
            )
            return replace(accrual, scale=scale)
        scale = rateo_scale(
            lambda outside: self._accrual(schedule, year, outside),
            self.plan.timeline,
            self.employment,
            prior,
        )
        accrual = replace(accrual, scale=scale)
        return with_leave_share(
            accrual,
            self.year_plan.without(schedule.kind),
            self.year_plan.leave_share,
            self.plan.employment.work_pattern,
        )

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

        prior = prior_weight(self.history, settled.kind, settled.window.end.year)
        if year_plan.leave_share is not None:
            scale = self._by_month(counted, year_plan.without(settled.kind), prior)
            return replace(settled, scale=scale)
        scale = rateo_scale(counted, self.plan.timeline, self.employment, prior)
        return with_leave_share(
            replace(settled, scale=scale),
            year_plan.without(settled.kind),
            year_plan.leave_share,
            self.plan.employment.work_pattern,
        )

    def _by_month(
        self,
        accrual_of: Callable[[frozenset[date]], ExtraMonthAccrual],
        days: frozenset[date],
        prior: tuple[date, Decimal] | None,
    ) -> Decimal:
        """Return the scale of ratei paid at a share for a compulsory leave.

        Each month weighs its rateo by its hours and by the share the CCNL
        pays for a month the leave alone makes accrue, together: averaging
        the two over the window would weigh a leave at half time as one at
        full time.  The months up to the prior weight's day keep it.

        Args:
            accrual_of: The ratei with the given days not accruing.
            days: The days of the plan that accrue nothing.
            prior: The last day and the weight the state records.

        Returns:
            The weight over the ratei times the hours of the paying run.
        """
        whole = accrual_of(frozenset())
        if not whole.accrued:
            return Decimal(1)
        paid = hours_ratio(self.employment)
        window = whole.window
        start, weighted = window.start, Decimal(0)
        if prior is not None and prior[0] >= window.start:
            start, weighted = prior[0] + timedelta(days=1), prior[1]
        end = window.end if whole.ended_on is None else min(window.end, whole.ended_on)
        ratios = tuple((day, hours_ratio(e)) for day, e in self.plan.timeline)
        first = date(start.year, start.month, 1)
        while first <= end:
            last = date(first.year, first.month, monthrange(first.year, first.month)[1])
            others = absence_days(window.start, max(first, start) - timedelta(days=1))
            others |= absence_days(last + timedelta(days=1), window.end)
            month = accrual_of(others)
            if month.accrued:
                share = with_leave_share(
                    month,
                    days | others,
                    self.year_plan.leave_share,
                    self.plan.employment.work_pattern,
                ).scale
                ratio = stretch_ratio(ratios, max(first, start), min(last, end))
                weighted += month.accrued * ratio * share
            first = last + timedelta(days=1)
        return weighted / (whole.accrued * paid)
