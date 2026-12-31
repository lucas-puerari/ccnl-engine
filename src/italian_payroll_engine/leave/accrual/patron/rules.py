"""The patron saint day on which permits that replace it accrue.

Logistica Confetra art. 60 c. 7: "E' facoltà dell'azienda sostituire per il
personale viaggiante la festività del Santo Patrono [...] con 10 ore di
permessi retribuiti in ragione di anno. I permessi matureranno al momento
della festività in questione."  The hours accrue whole on the patron day of
an employer that chose them (``EmployerProfile.options``), for a worker
employed that day and not on an absence that suspends the accrual: the
holiday they replace would not be paid to a worker hired later, gone
earlier or on unpaid leave.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.employer.option.models import (
    PATRON_PERMITS,
    PATRON_REPLACED,
)
from italian_payroll_engine.employer.option.rules import option_choice

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.employer.option.models import EmployerOption
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["PatronDay", "patron_permit_day"]

_FEBRUARY = 2


@dataclass(frozen=True)
class PatronDay:
    """The patron saint day of an employer that replaced it with permits.

    Attributes:
        day: The patron day of the month on which the permits accrue,
            ``None`` when the month accrues none.
        stated: Whether the employer states its patron day
            (``EmployerProfile.patron_saint_day``): unstated, no month
            accrues the permits and the balance is not exact.
    """

    day: date | None
    stated: bool = True


def _dated(patron: str, year: int) -> date:
    """Return the patron day ``MM-DD`` in ``year``.

    A patron of 29 February falls on 28 February in a common year, the
    closest day of the same month.

    Returns:
        The date.
    """
    month, day = (int(part) for part in patron.split("-"))
    if month == _FEBRUARY:
        day = min(day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def patron_permit_day(
    declared: Mapping[str, EmployerOption],
    employer: EmployerProfile,
    month: date,
    period: EmploymentPeriod | None,
    suspended: frozenset[date],
) -> PatronDay | None:
    """Return the patron day the permits of a month accrue on.

    Args:
        declared: Employer options of the CCNL.
        employer: The employer of the run.
        month: Any day of the competence month.
        period: The employment, ``None`` when not stated: every day counts.
        suspended: Days of absences that suspend the accrual.

    Returns:
        ``None`` when the employer keeps the patron holiday; else the patron
        day when it falls in ``month``, within the employment and outside
        ``suspended``, a day of ``None`` otherwise.
    """
    if option_choice(declared, employer.options, PATRON_PERMITS) != PATRON_REPLACED:
        return None
    patron = employer.patron_saint_day
    if patron is None:
        return PatronDay(None, stated=False)
    day = _dated(patron, month.year)
    within = period is None or (
        period.started_on <= day and (period.ended_on is None or day <= period.ended_on)
    )
    if day.month != month.month or not within or day in suspended:
        return PatronDay(None)
    return PatronDay(day)
