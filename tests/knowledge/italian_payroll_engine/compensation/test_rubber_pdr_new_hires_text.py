"""Signed 2020 Art. 24 Nota a verbale cc. 1-2, PDF p. 57."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_new_hire_company_premium_is_not_permanently_excluded() -> None:
    """Full after four years; prior pro rata is local."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/census"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text())["requirements"]
    text = next(row for row in rows if row["id"] == "bonus_pdr_legacy_cohorts")[
        "remediation"
    ]
    assert "16 April 2000" in text
    assert "alla fine del 4° anno" in text
    assert "secondo modalità definite a livello aziendale" in text
    assert "EUR 100 after year four" in text
    assert "not a national 25% annual step" in text
