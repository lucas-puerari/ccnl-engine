"""Paired default cases for certified sickness and injury wage facts."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    WorkerCategory,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from italian_payroll_engine import PeriodInput
    from italian_payroll_engine.events import WorkEvent

_FIRST = date(2026, 1, 12)
_LAST = date(2026, 1, 17)


def _with_worker(
    base: PeriodInput,
    agreement: str,
    level: str,
    event: WorkEvent,
    *,
    fixed: bool = False,
) -> PeriodInput:
    """Set only the worker's agreement, contract and the event for a pair.

    Returns:
        The synthetic payroll fixture.
    """
    return replace(
        base,
        employment=replace(
            base.employment,
            ccnl_id=agreement,
            level_code=level,
            category=WorkerCategory.OPERAIO
            if fixed or level == "IIIB"
            else WorkerCategory.IMPIEGATO,
            contract_type=FixedTerm(planned_months=12) if fixed else Permanent(),
            employment_period=EmploymentPeriod(date(2025, 6, 1)),
            roles=frozenset({"florovivaista"}) if fixed else frozenset(),
        ),
        employer=replace(base.employer, extra_legem_fund_member=False),
        facts=replace(
            base.facts,
            events=(event,),
            ordinary_hours_worked=ContributableHours(Decimal(120)) if fixed else None,
        ),
    )


def comparator_cases[C](
    base: PeriodInput, pair: Callable[[PeriodInput, PeriodInput, str], C]
) -> Mapping[str, tuple[C, ...]]:
    """Contrast each certified comparator with its fallback.

    Returns:
        One metamorphic default case per relevant public input.
    """
    sick = SicknessEpisode("certified", _FIRST, _LAST)
    injury = WorkInjuryEvent(
        _FIRST,
        _LAST,
        contractual_wage_by_year={2026: Decimal(100)},
        top_up_days_in_year=0,
    )
    options: tuple[tuple[str, str, str, str, Any, Any, bool], ...] = (
        (
            "SicknessEpisode",
            "prior_normal_net_monthly_pay",
            "scuole-private-agidae",
            "L4",
            sick,
            Decimal(1300),
            False,
        ),
        (
            "SicknessEpisode",
            "waiting_monthly_global_addition",
            "panificazione-assipan",
            "IIIB",
            sick,
            Decimal(0),
            False,
        ),
        (
            "WorkInjuryEvent",
            "insurer_net_daily_pay",
            "cooperative-consorzi-agricoli",
            "4",
            injury,
            Decimal(70),
            False,
        ),
        (
            "WorkInjuryEvent",
            "continuous_work_days_before",
            "cooperative-consorzi-agricoli",
            "4",
            injury,
            30,
            True,
        ),
    )
    return {
        f"{owner}.{name}": (
            pair(
                _with_worker(
                    base, ccnl, level, replace(event, **{name: value}), fixed=fixed
                ),
                _with_worker(base, ccnl, level, event, fixed=fixed),
                name,
            ),
        )
        for owner, name, ccnl, level, event, value, fixed in options
    }
