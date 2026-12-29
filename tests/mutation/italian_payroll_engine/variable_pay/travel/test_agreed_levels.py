"""A level whose diaria is agreed outside the CCNL: Commercio's operatori di vendita.

Art. 183 pays the diaria "fatta eccezione per gli operatori di vendita":
levels OV1 and OV2 are paid the amount the event states, none without it,
with a notice naming the level; level 4 keeps the diaria without a notice.
"""

from __future__ import annotations

from decimal import Decimal

from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run


def test_the_notice_names_the_level() -> None:
    """The notice is provisional, does not block and names the worker's level."""
    result = _run(_trip(), ccnl=("commercio-confcommercio", "OV1"))

    (notice,) = (i for i in result.issues if i.code == "travel_diaria_agreed")
    assert not notice.blocks
    assert notice.message == (
        "the CCNL leaves the diaria of the worker's level to an agreement: the "
        "trasferta is paid no diaria; state the agreed amount as "
        "TravelAllowanceEvent.daily_amount"
    )


def test_another_level_keeps_the_diaria_without_a_notice() -> None:
    """Level 4 is paid twice the daily pay."""
    result = _run(_trip(), ccnl=("commercio-confcommercio", "4"))

    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    assert decision.inputs["daily_amount"] == Decimal("137.05")
    assert "travel_diaria_agreed" not in {i.code for i in result.issues}
