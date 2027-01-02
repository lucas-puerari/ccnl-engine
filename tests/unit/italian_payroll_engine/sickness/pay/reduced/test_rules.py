"""The conglobated amount left out of a reduced sickness target only."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.reduced.rules import reduced_exclusion


@pytest.mark.parametrize(
    ("kind", "worker", "ccnl", "expected"),
    [
        (SickDayKind.INDEMNIFIED, "0.5", None, "4.1325"),
        (SickDayKind.INDEMNIFIED, "1", "0.5", "4.1325"),
        (SickDayKind.INDEMNIFIED, "0.5", "0", "0"),
        (SickDayKind.INDEMNIFIED, "1", None, "0"),
        (SickDayKind.CARENZA, "0.5", None, "0"),
    ],
)
def test_only_a_positive_reduced_target_has_an_exclusion(
    kind: SickDayKind, worker: str, ccnl: str | None, expected: str
) -> None:
    """Use the contractual rate and leave quarter-month amounts unrounded."""
    day = date(2026, 9, 1)
    segment = SickDaySegment(
        day,
        day,
        181,
        kind,
        Decimal(0),
        Decimal(worker),
        ccnl_rate=None if ccnl is None else Decimal(ccnl),
    )

    assert reduced_exclusion(
        segment, Decimal(1), Decimal("16.53"), Decimal("0.25")
    ) == Decimal(expected)
