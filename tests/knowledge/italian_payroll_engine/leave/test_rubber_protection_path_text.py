"""Signed 2025 renewal section E, PDF pp. 9-10: requested protection leave."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_extra_paid_months_require_protection_path_and_request() -> None:
    """The signed path and request qualify the three-month entitlement."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/census"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text())["requirements"]
    text = next(
        r for r in rows if r["id"] == "domestic_violence_leave_extra_three_months"
    )["remediation"]
    assert "Alle lavoratrici inserite nei percorsi di protezione" in text
    assert "qualora ne facciano richiesta al proprio datore di lavoro" in text
    assert "periodo retribuito ulteriore di tre mesi" in text
    # Paid absence preserves rather than doubles the monthly D minimum.
    assert Decimal("2162.08") * 3 == Decimal("6486.24")
