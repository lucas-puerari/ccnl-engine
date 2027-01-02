"""Worker and short-absence facts for cumulative sickness treatment."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.balance.opening.rules import carries_nothing
from italian_payroll_engine.compensation.probation_exit.rules import (
    first_day_after_maximum,
)
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.calendar.holiday.models import NationalHolidays
    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.seniority.inputs import SeniorityFact


@dataclass(frozen=True)
class SicknessWorker:
    """Facts of the worker the cumulated sickness is counted with.

    Attributes:
        seniority: Recognised seniority, ``None`` when not known.
        hired_on: First day of the employment, ``None`` when not known.
        known_from: First day from which the recorded episodes list every
            sick day of the employment; ``None`` when they list all of them.
        history_carried: ``False`` when the run opened with a state that holds
            nothing of the payroll before it, and no illness.
        fixed_term: Whether the contract is fixed-term.
        probation_until: Last day of the periodo di prova, ``None`` when
            not stated.
        apprentice: Whether the contract is an apprenticeship.
        programme_months: Length in months of the whole apprenticeship,
            ``None`` when not stated.
        week_days: Working days of the full-time week, 5 or 6; ``None`` when
            not stated.  Read only by a cumulation in working days.
        holidays: National holidays, not working days; ``None`` for none.
        disabled: Whether the worker has a certified disability (the role
            ``certified_disability``); ``None`` when the roles are not stated.
        contract_months: Planned length in months of a fixed-term contract
            (``FixedTerm.planned_months``) or of an apprenticeship
            (``Apprentice.programme_months``); ``None`` when not stated.
        work_pattern: Days and months of a vertical or mixed part time;
            ``None`` for a horizontal part time or a full time.
        weekly_hours: Contracted weekly hours, ``None`` when not stated.
        hours_share: Weekly hours over those of a full time, one for a full
            time and when either is not stated.
        injury_spans: Recorded and current work injury spans, including the injury date.
        term_ends_on: Stated last day of the fixed term.
        employment_ends_on: Stated last day of employment, if it has ended.
    """

    seniority: SeniorityFact | None = None
    hired_on: date | None = None
    known_from: date | None = None
    history_carried: bool = True
    fixed_term: bool = False
    probation_until: date | None = None
    probation_limit_on: date | None = None
    apprentice: bool = False
    programme_months: int | None = None
    training_months_elapsed: int | None = None
    week_days: int | None = None
    holidays: NationalHolidays | None = None
    disabled: bool | None = None
    contract_months: int | None = None
    work_pattern: WorkPattern | None = None
    weekly_hours: Decimal | None = None
    hours_share: Decimal = Decimal(1)
    injury_spans: tuple[tuple[date, date], ...] = ()
    term_ends_on: date | None = None
    employment_ends_on: date | None = None

    def contract_days(self) -> int | None:
        """Return the agreed duration in conventional days or stated dates.

        Returns:
            Thirty days per stated month, inclusive dated days otherwise.
        """
        if self.contract_months is not None:
            return 30 * self.contract_months
        end = self.term_ends_on or self.employment_ends_on
        if self.hired_on is None or end is None:
            return None
        return max(1, (end - self.hired_on).days + 1)

    def protection_ends_on(self) -> date | None:
        """Return the last day of the contract, before any sickness limit.

        Returns:
            The stated or inferred expiry, capped by any actual end date.
        """
        end = self.term_ends_on
        if (
            end is None
            and self.hired_on is not None
            and self.contract_months is not None
        ):
            end = day_after_months(self.hired_on, self.contract_months) - timedelta(
                days=1
            )
        return min(filter(None, (end, self.employment_ends_on)), default=None)


@dataclass(frozen=True)
class ShortAbsence:
    """Rate of the first days of a short absence.

    Attributes:
        rate: The rate, ``1`` without a reduction.
        unknown: Whether an unstated exemption could change it.
    """

    rate: Decimal = Decimal(1)
    unknown: bool = False


#: The role of a worker with a certified disability (Confapi art. 55 point 3).
DISABLED = "certified_disability"


def disabled_of(roles: frozenset[str] | None) -> bool | None:
    """Return whether the roles state a certified disability.

    Returns:
        Whether :data:`DISABLED` is among ``roles``; ``None`` without roles.
    """
    return None if roles is None else DISABLED in roles


def worker_facts(
    worker: PeriodCalculationRequest | Employment,
    holidays: NationalHolidays,
    known_from: date | None = None,
) -> SicknessWorker:
    """Return the facts of ``worker`` a cumulated treatment is counted with.

    Args:
        worker: Who states the seniority, the employment, the contract, the
            week and the roles.
        holidays: National holidays.
        known_from: First day the recorded episodes are complete from.

    Returns:
        The seniority, the employment, the known sickness history, the
        probation, the week, the holidays, the disability and the planned
        length of a fixed-term or apprenticeship contract.
    """
    period = worker.employment_period
    contract = worker.contract_type
    hours = worker.weekly_hours
    return SicknessWorker(
        seniority=worker.seniority,
        hired_on=None if period is None else period.started_on,
        known_from=known_from,
        fixed_term=contract.type == "fixed_term",
        probation_until=None if period is None else period.probation_until,
        apprentice=contract.type == "apprentice",
        programme_months=getattr(contract, "programme_months", None),
        training_months_elapsed=getattr(contract, "months_elapsed", None),
        week_days=worker.full_time_week_days,
        holidays=holidays,
        disabled=disabled_of(worker.roles),
        contract_months=getattr(
            contract, "planned_months", getattr(contract, "programme_months", None)
        ),
        work_pattern=worker.work_pattern,
        weekly_hours=None if hours is None else hours.value,
        hours_share=part_time_ratio(worker) or Decimal(1),
        term_ends_on=getattr(contract, "term_ends_on", None),
        employment_ends_on=None if period is None else period.ended_on,
    )


def _history_carried(opening: PeriodState) -> bool:
    """Return whether the opening state can say how often the worker was ill.

    Returns:
        ``True`` with an illness recorded, else whether the state holds the
        runs or the balances of the payroll before it.
    """
    return bool(opening.accrual.sickness_episodes) or (
        opening.history_known and not carries_nothing(opening)
    )


def worker_of(ctx: RunContext) -> SicknessWorker:
    """Return the :func:`worker_facts` of the run.

    Returns:
        Those of its request, its holidays and its recorded history.
    """
    facts = worker_facts(
        ctx.request,
        ctx.repo.load_national_holidays(),
        ctx.opening.accrual.sickness_known_from,
    )
    rules = ctx.contract.ccnl.work_rules
    clause = None if rules is None else rules.probation_exit
    limit = None
    if clause is not None and clause.longest_days_by_level and facts.hired_on:
        limit = first_day_after_maximum(
            clause,
            facts.hired_on,
            ctx.contract.level.code,
            ctx.request.category,
            ctx.request.roles,
        )
    return replace(
        facts,
        probation_limit_on=limit,
        history_carried=_history_carried(ctx.opening),
        injury_spans=(
            *ctx.opening.accrual.injury_spans,
            *(
                (e.injury_on, e.ended_on)
                for e in ctx.request.events
                if isinstance(e, WorkInjuryEvent)
            ),
        ),
    )
