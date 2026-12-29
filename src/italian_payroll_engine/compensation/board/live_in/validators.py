"""Check that a run values one board of a live-in worker."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.board.price.inputs import BoardTakenEvent

if TYPE_CHECKING:
    from collections.abc import Iterable

__all__ = ["live_in_errors"]


def live_in_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Return why one run states more than one board of a live-in worker.

    Each such event is valued for the whole month: a second one charges the
    board, or adds it to the TFR base, twice.

    Returns:
        One reason when the run states more than one; empty otherwise.
    """
    boards = [e for e in events if isinstance(e, BoardTakenEvent) and e.live_in]
    if len(boards) < 2:
        return ()
    kinds = ", ".join(str(e.live_in) for e in boards)
    reason = (
        f"{len(boards)} BoardTakenEvent state live_in in one run ({kinds}): "
        "each values the whole month, state one"
    )
    return (reason,)
