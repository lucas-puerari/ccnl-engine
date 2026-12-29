"""Signed Arts. 27 a (p. 58), 19 (p. 45) and 57 (p. 87), 2020."""

import json
from decimal import Decimal
from pathlib import Path

_AGREEMENT = (
    Path(__file__).resolve().parents[4]
    / "src/italian_payroll_engine/knowledge/agreement"
    / "gomma-plastica-federazione-gomma-plastica.json"
)
_CENSUS = Path(__file__).resolve().parents[4] / (
    "src/italian_payroll_engine/knowledge/census/"
    "gomma-plastica-federazione-gomma-plastica.json"
)


def test_cash_indemnity_declared_against_other_excess_reading() -> None:
    """«eventuali altre eccedenze sul minimo» may include Art. 27's indemnity."""
    agreement = json.loads(_AGREEMENT.read_text())
    census = json.loads(_CENSUS.read_text())
    row = next(r for r in census["requirements"] if r["id"] == "cash_handling_group_1")
    review = next(
        r
        for r in agreement["verification"]["reviews"]
        if r["id"] == "2026-12-27-ai-rubber-cash-indemnity-reading"
    )
    assert "eventuali altre eccedenze sul minimo contrattuale" in row["remediation"]
    assert review["checked"] == [
        "census.cash_handling_group_1",
        "levels[*].fixed_allowances[GP_CASH]",
    ]
    monthly = (Decimal("2162.08") * Decimal("0.08")).quantize(Decimal("0.01"))
    assert monthly == Decimal("172.97")
    assert (monthly / Decimal("13.5")).quantize(Decimal("0.01")) == Decimal("12.81")
    assert (monthly / 173 * 8 * Decimal("0.25")).quantize(Decimal("0.01")) == Decimal(
        "2.00"
    )
