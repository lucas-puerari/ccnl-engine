"""Signed Art. 57 p. 87 enumerates the whole TFR pay base."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

AGREEMENT = Path(__file__).resolve().parents[4] / (
    "src/italian_payroll_engine/knowledge/agreement/gomma-plastica-federazione-gomma-plastica.json"
)


def test_closed_tfr_list_does_not_stop_at_shift_and_mensa() -> None:
    """The signed list also includes piecework and notice-indemnity components."""
    agreement = json.loads(AGREEMENT.read_text())
    note = agreement["coverage"]["notes"][12]["text"]
    for element in (
        "seniority increments",
        "quadro function allowance",
        "production premium",
        "piecework",
        "discontinuous pay through 48 weekly hours",
        "thirteenth pay and notice indemnity",
    ):
        assert element in note
    # The note's example already counted I's EUR 30 result substitute.
    base = sum(map(Decimal, ("1614.73", "30", "80", "20")))
    assert base == Decimal("1744.73")
    assert base + Decimal(20) == Decimal("1764.73")
