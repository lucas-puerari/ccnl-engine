"""UNEBA: the diaria of a mission and of a transfer of residence.

CCNL UNEBA 2023-2025, signed text (sha256
5d70e03494dc0a1cdacd1b9f68d0faaf89c87809c41fe9cfa446f76c41f13cbc).

- Art. 58 (PDF p. 63): "una diaria non inferiore al doppio della retribuzione
  giornaliera", "ridotta di un terzo" without the night, 10% less past a month
  and for habitual travel.  4S, 1,542.86 x 2 / 26 = 118.68; 79.12; 106.81; both
  71.21.
- Art. 59 (p. 64): the same diaria for the worker and for each dependent person
  who lives with him, "ridotta a 3/5 per i figli": 118.68 x 2 + 71.21 x 2.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

pytestmark = pytest.mark.census("uneba-uneba")


def _daily(**changes: object) -> Decimal:
    result = _run(_trip(**changes), ccnl=("uneba-uneba", "4S"))
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    value = decision.inputs["daily_amount"]
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("changes", "daily"),
    [
        ({}, "118.68"),
        ({"overnight": False}, "79.12"),
        ({"habitual_travel": True}, "106.81"),
        ({"mission_over_month": True, "overnight": False}, "71.21"),
    ],
    ids=["night-away", "no-night", "habitual", "long-no-night"],
)
def test_the_diaria_of_a_mission(changes: dict[str, object], daily: str) -> None:
    """Twice the daily pay and its reductions."""
    assert _daily(**changes) == Decimal(daily)


@pytest.mark.parametrize(
    ("changes", "daily"),
    [({}, "118.68"), ({"dependants": 1, "dependent_children": 2}, "379.78")],
    ids=["alone", "family"],
)
def test_the_diaria_of_a_transfer(changes: dict[str, object], daily: str) -> None:
    """The worker, a dependent spouse and two children."""
    assert _daily(relocation=True, **changes) == Decimal(daily)
