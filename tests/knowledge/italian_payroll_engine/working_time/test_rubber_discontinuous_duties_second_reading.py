"""Signed Art. 11 p. 37: actual continuous duties defeat discontinuity."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

CENSUS = Path(__file__).resolve().parents[4] / (
    "src/italian_payroll_engine/knowledge/census/gomma-plastica-federazione-gomma-plastica.json"
)


def test_actual_duties_and_holiday_pay_are_stated() -> None:
    """The signed clarification and c. 5 are distinct from overtime bands."""
    census = json.loads(CENSUS.read_text())
    row = next(
        item
        for item in census["requirements"]
        if item["id"] == "overtime_discontinuous"
    )
    sentence = row["remediation"]
    assert "tolga di fatto il carattere della discontinuità" in sentence
    assert "thirteenth, ferie and holidays" in sentence
    # I 2026 minimum, Art. 18 /173; 41st weekday hour with continuous
    # duties earns the signed Art. 12 c. 4 first-band 18% premium.
    quota = Decimal("1614.73") / 173
    premium = (quota * Decimal("0.18")).quantize(Decimal("0.01"))
    assert premium == Decimal("1.68")
