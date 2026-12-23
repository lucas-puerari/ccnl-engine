"""The CCNL rate of a sick day whose worker rate is the INPS one.

A half pay is below the INPS 66.66%: the worker keeps the indemnity, and the
top-up is measured on the half pay.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.sickness.cumulation.rules import CcnlDay
from ccnl_engine.sickness.day.worker import rate_below_inps

_ZERO = Decimal(0)
_HALF = Decimal("0.5")
_INPS = Decimal("0.6666")
_ONE = Decimal(1)


def _day(rate: Decimal, *, uncovered_only: bool = False) -> CcnlDay:
    return CcnlDay(False, rate, _ONE, uncovered_only)


@pytest.mark.parametrize(
    ("day", "worker", "expected"),
    [
        (_day(_HALF), _INPS, _HALF),
        (_day(_ZERO), _INPS, _ZERO),
        (_day(_INPS), _INPS, None),
        (_day(_ONE), _ONE, None),
        (_day(_HALF), Decimal("0.7"), None),
        (_day(_ONE, uncovered_only=True), _INPS, _ZERO),
    ],
    ids=["half", "none", "the-inps-one", "full", "with-a-stay", "uncovered-only"],
)
def test_the_rate_below_the_indemnity(
    day: CcnlDay, worker: Decimal, expected: Decimal | None
) -> None:
    """Only a CCNL rate under the INPS one is kept apart."""
    assert rate_below_inps(day, worker, _INPS) == expected
