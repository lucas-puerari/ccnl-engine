"""Increments matured across a change of cadence on a date."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.seniority.cadence.models import CadenceChange
    from italian_payroll_engine.seniority.inputs import SeniorityFact

__all__ = ["count_across_change", "months_before_change"]


def months_before_change(
    change: CadenceChange | None, fact: SeniorityFact | None
) -> int | None:
    """Return the months of service completed on the day before the change.

    The service is the one of ``fact``: its start is read back from its
    months and date, so a fact stated on any date gives the same months.
    A seniority recognised on hiring (anzianita convenzionale, the service
    at an outgoing contractor) counts as continuous service from that
    start.  ``fact.earned`` prices the increments already matured but does
    not move the schedule: the start alone dates the next increment.

    Returns:
        The completed months on the eve of ``change.changed_on``; ``None``
        without a change, without a fact, or for a service that starts on
        or after ``changed_on`` (no increment was in progress).
    """
    if change is None or fact is None:
        return None
    return fact.service_months_on(change.changed_on - timedelta(days=1))


def count_across_change(
    *,
    months: int,
    cadence_months: int,
    previous_cadence_months: int,
    months_at_change: int | None,
    maximum: int,
) -> int:
    """Return the increments matured after ``months`` of service.

    Before the change every increment follows ``previous_cadence_months``
    from the start of the service.  The one in progress on the eve of the
    change, at ``months_at_change``, still matures at that cadence; every
    later one ``cadence_months`` after the previous one.

    Args:
        months: Months of service of the run.
        cadence_months: Months between increments after the change.
        previous_cadence_months: Months between increments before it.
        months_at_change: Months completed on the eve of the change;
            ``None`` when the service started after it.
        maximum: Most increments the worker can mature.

    Returns:
        The matured increments, at most ``maximum``.
    """
    if months_at_change is None:
        count = months // cadence_months
    else:
        matured = months_at_change // previous_cadence_months
        in_progress = (matured + 1) * previous_cadence_months
        if months < in_progress:
            count = months // previous_cadence_months
        else:
            count = matured + 1 + (months - in_progress) // cadence_months
    return min(count, maximum)
