"""Who and how many days the paid absences of a CCNL are for.

Multiservizi art. 34 point 2: "per le ore perdute, per le quali gli operai non
vengono trattenuti a disposizione [...] sarà corrisposto per la prima giornata
di sospensione il 70% della retribuzione tabellare": the operai alone, and the
first day alone.  An ``AbsenceEvent`` of that reason for another worker, or
longer, has no share: the run asks to state it as an absence without it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.paid.models import AbsenceReason
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.event.types import WorkEvent

__all__ = ["within_their_clause"]


def _reason_outside_clause(
    event: AbsenceEvent,
    clause: AbsenceReason,
    category: WorkerCategory | None,
    roles: frozenset[str],
) -> str | None:
    """Explain why this absence is outside its named clause.

    Returns:
        The reason for rejection, or ``None`` if the clause applies.
    """
    limit = clause.longest_days
    if clause.categories and category not in clause.categories:
        names = ", ".join(c.value for c in clause.categories)
        return f"is for {names} alone, not for {category or 'an unstated category'}"
    if clause.roles and not clause.roles.intersection(roles):
        return f"is for roles {', '.join(sorted(clause.roles))} alone"
    if clause.valid_until is not None and event.days[-1] >= clause.valid_until:
        return f"ended before {clause.valid_until}"
    if limit is not None and len(event.days) > limit:
        return f"covers {limit} day(s), not the {len(event.days)} stated"
    return None


def within_their_clause(
    events: tuple[WorkEvent, ...],
    ccnl: CCNL,
    category: WorkerCategory | None,
    roles: frozenset[str] = frozenset(),
) -> tuple[WorkEvent, ...]:
    """Refuse an absence whose clause is not for the worker or for its days.

    Returns:
        ``events``, each absence with a reason within its clause.

    Raises:
        InvalidInputError: When the reason of an absence is for other worker
            categories, or for fewer calendar days than it has.
    """
    work = ccnl.work_rules
    rules = None if work is None else work.absence_rules
    clauses = {} if rules is None else {r.reason: r for r in rules.reasons}
    for event in events:
        if not isinstance(event, AbsenceEvent) or event.reason is None:
            continue
        clause = clauses.get(event.reason)
        if clause is None:
            continue
        why = _reason_outside_clause(event, clause, category, roles)
        if why is None:
            continue
        path = "AbsenceEvent.reason"
        msg = (
            f"{path} {event.reason!r} on {event.event_date}: the clause of the "
            f"CCNL {why}; state the other days as an absence without a reason"
        )
        raise InvalidInputError(msg, field=path, feature="absence")
    return events
