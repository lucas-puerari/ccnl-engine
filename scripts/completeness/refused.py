"""The census rows a CCNL refuses to compute, for want of a primary source.

A row in state ``refused`` is a clause the engine does not compute and stops on: the
run raises an error that names the missing text, so nobody is paid a guessed amount.
It is no open work, and never lets the CCNL be complete: the limitation it links is a
declared residual.  The state closes a row only when all three hold:

- the pair of the CCNL and the row is in :data:`ACCEPTED`: the maintainer decided on
  that case alone, and any other fails until a decision adds it here;
- the row links an ``unsourced`` limitation of the same CCNL, which lists the
  documents searched;
- a scenario of the row is a test that expects the run to stop
  (:func:`scripts.completeness.stops.expects_refusal`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from ccnl_engine.agreement.census.models import RuleState
from scripts.completeness.stops import expects_refusal

if TYPE_CHECKING:
    from collections.abc import Callable

    from ccnl_engine.agreement.census.models import Requirement

__all__ = ["ACCEPTED", "refused_errors"]

_UNIONCHIMICA: Final = "chimica-affini-pmi-unionchimica"

#: The pairs (CCNL, census row) the maintainer accepted, on 25 December 2026.
ACCEPTED: Final = frozenset({
    # The contingenza by level of art. 19 of the CCNL of 14 May 1994 is not held.
    (_UNIONCHIMICA, "piecework_group_four_minimum_five_percent"),
    # Annex 10 of the CCNL of 5 October 2006 is not held.
    (_UNIONCHIMICA, "worker_category_discontinuous_concia"),
})


def refused_errors(
    row: Requirement,
    ccnl_id: str,
    unsourced: frozenset[str],
    accepted: frozenset[tuple[str, str]] = ACCEPTED,
    stops: Callable[[str], bool] = expects_refusal,
) -> tuple[str, ...]:
    """Return why a ``refused`` row does not close.

    Args:
        row: The census row.
        ccnl_id: The CCNL of the census.
        unsourced: The ids of the ``unsourced`` limitations.
        accepted: The accepted pairs.
        stops: Whether a scenario expects the run to stop.

    Returns:
        One message per condition not met; empty for a row of another state.
    """
    if row.state is not RuleState.REFUSED:
        return ()
    own = {i for i in row.links.limitations if i.startswith(f"{ccnl_id}/")}
    checks = (
        ((ccnl_id, row.id) in accepted, "refused without a decision of the maintainer"),
        (bool(own & unsourced), "refused without an unsourced limitation of the CCNL"),
        (any(map(stops, row.scenarios)), "refused without a scenario that stops"),
    )
    return tuple(message for met, message in checks if not met)
