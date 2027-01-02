"""Worker and service facts used to price a monthly pay chain."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.seniority.inputs import SeniorityFact


@dataclass(frozen=True, slots=True, kw_only=True)
class ChainWorker:
    """The worker's classification, hire date and hours used for scaling."""

    roles: frozenset[str]
    category: WorkerCategory | None
    hired_on: date | None
    weekly_hours: Decimal | None
    full_time_weekly_hours: Decimal | None


@dataclass(frozen=True, slots=True, kw_only=True)
class ChainSeniority:
    """Service at pricing, including distinct increment and career clocks."""

    months: int | None
    increment_months: int | None
    level_started_on: date | None
    fact: SeniorityFact | None
    career_months: int | None
    award_clock: tuple[int, int] | None = None
    ended_on: date | None = None
