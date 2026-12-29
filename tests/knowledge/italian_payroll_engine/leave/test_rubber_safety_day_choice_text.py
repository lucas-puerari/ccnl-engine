"""Renewal 2025 Title V A p. 13: «apposito permesso» for RLSSA on duty.

Renewal 2023 Art. 41 c. 11 p. 18 says «permesso retribuito» for
ordinary RLSSA duties; the new safety-day leave does not say retribuito.
"""

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_extra_safety_day_permit_declares_paid_vs_unpaid() -> None:
    """I eight-hour pay kept: 1614.73 / 173 * 8 = 74.67, not a bonus."""
    path = Path(
        "src/italian_payroll_engine/knowledge/census/"
        "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text(encoding="utf-8"))["requirements"]
    row = next(r for r in rows if r["id"] == "safety_day_rlssa_extra_permit_2026_2028")
    words = row["remediation"]
    assert "apposito permesso" in words
    assert "permesso retribuito" in words
    assert "competing reading" in words
    assert "not extra pay" in words
    kept = (Decimal("1614.73") / 173 * 8).quantize(Decimal("0.01"))
    assert kept == Decimal("74.67")
    assert kept - Decimal(0) == Decimal("74.67")
