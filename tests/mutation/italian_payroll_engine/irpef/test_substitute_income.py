"""Income under a substitute tax the run gathers for the trattamento integrativo."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

from italian_payroll_engine.irpef import services

_D = Decimal


def test_every_part_of_the_year_is_counted_once() -> None:
    """State, run and slots to come: 1 + 2 + 4 + 8 + 16 + 32 + 64 = 127."""
    inp = cast(
        "Any",
        SimpleNamespace(
            opening=SimpleNamespace(
                earnings=SimpleNamespace(
                    renewal_taxed=_D(1), nurse_overtime_taxed=_D(64)
                ),
                work_time_regime=SimpleNamespace(used=_D(2)),
                fringe=SimpleNamespace(pdr=_D(4)),
            ),
            substitute_pay=_D(16),
            upcoming_substitute=_D(32),
        ),
    )

    assert services._substitute_income(inp, _D(8)) == _D(127)
