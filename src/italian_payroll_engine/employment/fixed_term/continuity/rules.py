"""The days of work a CCNL asks of a fixed-term worker before it pays him more.

Operai florovivaisti art. 62: the treatment of an illness and of an injury "non
spetta agli operai a tempo determinato che non abbiano raggiunto presso la stessa
azienda trenta giornate di lavoro continuative"; who has them has it "a partire dal
trentunesimo giorno dalla data di assunzione".

READING: the second sentence counts the days from the hire, so the thirty days are
those of the employment, one after the other, and not thirty days worked, which take
five weeks of six days.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from datetime import date

__all__ = ["CONTINUITY_ASSUMED", "short_service_notice"]

#: The days of work before the treatment are assumed, not stated.
CONTINUITY_ASSUMED = "continuous_work_assumed"
_WEEK, _WORKED = 7, 6


def short_service_notice(
    hired: date, first: date, from_day: int, capability: str
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a treatment that starts before the days could be worked.

    Args:
        hired: First day of the employment.
        first: First day the treatment is paid.
        from_day: Day of the employment that gives the right, the hire being 1.
        capability: Capability of the absence.

    Returns:
        One notice, which does not block the run, when from the hire to the eve of
        ``first`` a week of six days holds fewer days of work than those before
        ``from_day``; else nothing.
    """
    days = from_day - 1
    if (first - hired).days * _WORKED >= days * _WEEK:
        return ()
    return (
        CalculationIssue(
            code=CONTINUITY_ASSUMED,
            message=(
                f"the CCNL asks {days} days of work in a row before this treatment: "
                f"the run counts the days from the hire ({hired.isoformat()}), which "
                "hold fewer days worked, and does not know of a break between them"
            ),
            status=CalculationStatus.PROVISIONAL,
            capability=capability,
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )
