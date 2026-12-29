"""How much pay of a run the substitute taxes can take.

The renewal increments (5%, L. 199/2025 art. 1 c. 7) and the night, holiday
and shift supplements (15%, cc. 10-11) leave the ordinary taxable at their
gross.  The INPS of the worker on them stays on that taxable: in a month with
little or no other pay it would fall below zero.  The pay taxed apart is then
bounded by the taxable the run has with none of it taken out.

No text says which regime gives way.  The lower rate is served first, the
reading that favours the worker: the increments, those paid as an event and
then those in the minimo, and last the supplements, whose part left out of
the 15% does not use their yearly cap either.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

__all__ = ["SubstituteRoom", "shared_room"]

_ZERO = Decimal(0)


@dataclass(frozen=True, slots=True)
class SubstituteRoom:
    """The most each regime can tax in a run.

    Attributes:
        renewal: Renewal increments paid as events.
        minimum: Renewal increment inside the minimo.
        work_time: Night, holiday and shift supplements.
    """

    renewal: Decimal
    minimum: Decimal
    work_time: Decimal


def shared_room(taxable: Decimal, wanted: SubstituteRoom) -> SubstituteRoom:
    """Return what each regime taxes when ``taxable`` may not hold them all.

    Args:
        taxable: Taxable of the run with nothing taxed apart.
        wanted: What each regime would tax alone.

    Returns:
        ``wanted``, each part cut to what the ones before it leave.
    """
    left = max(taxable, _ZERO)
    renewal = min(wanted.renewal, left)
    minimum = min(wanted.minimum, left - renewal)
    return SubstituteRoom(
        renewal=renewal,
        minimum=minimum,
        work_time=min(wanted.work_time, left - renewal - minimum),
    )
