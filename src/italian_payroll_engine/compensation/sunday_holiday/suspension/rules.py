"""The holidays that fall in an absence the worker's own conduct brings about.

Turismo art. 127 c. 6: the treatment of the holidays "non è dovuto nei casi
di coincidenza delle festività sopra elencate con uno dei giorni di
sospensione dal servizio o dalla retribuzione per provvedimenti
disciplinari".  L. 31 marzo 1954 n. 90 art. 2 lett. c) keeps the pay of the
statutory holidays in a "sospensione dal lavoro, a qualunque causa dovuta,
indipendente dalla volontà del lavoratore": not one the worker's own
conduct brings about.  Commercio art. 157 names, beside the suspension, the
unjustified absence and "ogni altra causa imputabile al lavoratore stesso"
(``unpaid_reasons``).

The clause withholds the quota of a holiday on the rest day.  A holiday on a
working day is in the monthly pay: the ``working_days`` of the suspension
count it among the days deducted.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from collections.abc import Collection, Iterable
    from datetime import date

    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )

__all__ = ["REASON_UNSTATED", "owed_days", "suspension_issue"]

#: Notice of a holiday in an absence whose reason is not stated.
REASON_UNSTATED = "holiday_absence_reason_unstated"

type _Found = list[tuple[str, date]]


def _in_absence(
    clause: SundayHolidayPay | None,
    found: _Found,
    events: Iterable[object],
    reasons: Collection[str | None],
) -> _Found:
    """Return the holidays of the clause that fall in an absence of ``reasons``.

    Returns:
        Those the clause leaves unpaid in a suspension.
    """
    codes = () if clause is None else clause.unpaid_in_suspension
    spans = [
        (e.event_date, e.end_date or e.event_date)
        for e in events
        if isinstance(e, AbsenceEvent) and e.reason in reasons
    ]
    return [
        (code, day)
        for code, day in found
        if code in codes and any(first <= day <= last for first, last in spans)
    ]


def owed_days(
    clause: SundayHolidayPay | None, found: _Found, events: Iterable[object]
) -> _Found:
    """Return the holidays of ``found`` a suspension does not take away.

    Returns:
        ``found`` without the holidays the clause leaves unpaid that fall in
        an absence of one of its ``unpaid_reasons``.
    """
    reasons = () if clause is None else clause.unpaid_reasons
    lost = _in_absence(clause, found, events, reasons)
    return [holiday for holiday in found if holiday not in lost]


def suspension_issue(
    clause: SundayHolidayPay | None,
    found: _Found,
    events: Iterable[object],
    capability: str,
) -> CalculationIssue | None:
    """Return the notice of a holiday paid in an absence without a reason.

    Returns:
        A provisional notice naming ``reason``, which does not block; ``None``
        when no holiday the clause can leave unpaid is in such an absence.
    """
    open_days = _in_absence(clause, found, events, (None,))
    if clause is None or not open_days:
        return None
    reasons = " or ".join(repr(reason) for reason in clause.unpaid_reasons)
    listed = ", ".join(day.isoformat() for _, day in open_days)
    return CalculationIssue(
        code=REASON_UNSTATED,
        capability=capability,
        message=(
            f"the holiday of {listed} falls in an absence without a reason and is "
            f"paid: the CCNL owes no holiday pay in an absence of reason {reasons}; "
            "state AbsenceEvent.reason if it is one"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.FACT,
        fact="reason",
        blocks=False,
    )
