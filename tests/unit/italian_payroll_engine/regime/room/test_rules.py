"""Who gives way when the taxable of a run cannot hold the pay taxed apart."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.regime.room.rules import SubstituteRoom, shared_room

_WANTED = SubstituteRoom(
    renewal=Decimal(100), minimum=Decimal(30), work_time=Decimal(200)
)


@pytest.mark.parametrize(
    ("taxable", "kept"),
    [
        ("330", (100, 30, 200)),
        ("500", (100, 30, 200)),
        # The supplements at 15% give way first.
        ("329.99", (100, 30, "199.99")),
        ("130", (100, 30, 0)),
        # Then the increment in the minimo, then the one paid as an event.
        ("110", (100, 10, 0)),
        ("60", (60, 0, 0)),
        ("0", (0, 0, 0)),
        ("-5", (0, 0, 0)),
    ],
)
def test_the_lower_rate_is_served_first(
    taxable: str, kept: tuple[int | str, ...]
) -> None:
    """The 5% keeps its pay, the 15% what is left."""
    room = shared_room(Decimal(taxable), _WANTED)
    assert (room.renewal, room.minimum, room.work_time) == tuple(
        Decimal(k) for k in kept
    )
