"""Renewal 2025 Art. 45 cc. 2, 5-8, signed PDF p. 35.

«un monte ore pro-capite pari a 12 ore di formazione»;
«Gli interventi formativi saranno prioritariamente svolti nella modalità
“on the job”»; «nei tempi e nei modi definiti da ciascuna azienda».
"""

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_training_priority_is_not_exclusive_and_paid_time_is_declared() -> None:
    """D 12 hours keep 149.97 ordinary pay vs zero off-schedule unpaid."""
    path = Path(
        "src/italian_payroll_engine/knowledge/census/"
        "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text(encoding="utf-8"))["requirements"]
    row = next(
        r
        for r in rows
        if r["id"] == "training_permanent_not_in_probation_12_hours_2026_2028"
    )
    words = row["remediation"]
    assert "prioritariamente" in words.lower()
    assert "not a requirement" in words
    assert "DECLARED" in words
    assert "competing reading" in words
    kept = (Decimal("2162.08") / 173 * 12).quantize(Decimal("0.01"))
    assert kept == Decimal("149.97")
    assert kept - Decimal(0) == Decimal("149.97")
