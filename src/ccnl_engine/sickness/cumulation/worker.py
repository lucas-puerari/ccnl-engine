"""Worker and short-absence facts for cumulative sickness treatment."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.calendar.holiday.models import NationalHolidays
    from ccnl_engine.seniority.inputs import SeniorityFact


@dataclass(frozen=True)
class SicknessWorker:
    """Facts of the worker the cumulated sickness is counted with.

    Attributes:
        seniority: Recognised seniority, ``None`` when not known.
        hired_on: First day of the employment, ``None`` when not known.
        known_from: First day from which the recorded episodes list every
            sick day of the employment; ``None`` when they list all of them.
        fixed_term: Whether the contract is fixed-term.
        probation_until: Last day of the periodo di prova, ``None`` when
            not stated.
        apprentice: Whether the contract is an apprenticeship.
        programme_months: Length in months of the whole apprenticeship,
            ``None`` when not stated.
        week_days: Working days of the full-time week, 5 or 6; ``None`` when
            not stated.  Read only by a cumulation in working days.
        holidays: National holidays, not working days; ``None`` for none.
    """

    seniority: SeniorityFact | None = None
    hired_on: date | None = None
    known_from: date | None = None
    fixed_term: bool = False
    probation_until: date | None = None
    apprentice: bool = False
    programme_months: int | None = None
    week_days: int | None = None
    holidays: NationalHolidays | None = None


@dataclass(frozen=True)
class ShortAbsence:
    """Rate of the first days of a short absence.

    Attributes:
        rate: The rate, ``1`` without a reduction.
        unknown: Whether an unstated exemption could change it.
    """

    rate: Decimal = Decimal(1)
    unknown: bool = False
