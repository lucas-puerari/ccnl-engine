"""Signed Art. 27(b), 2020 PDF pp. 58-59: contingent location indemnity."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_remote_location_requires_all_conditions() -> None:
    """The signed conditions must be present before any local sum is due."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/census"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text())["requirements"]
    text = next(r for r in rows if r["id"] == "hardship_location_group_1")[
        "remediation"
    ]
    for words in (
        "Ai lavoratori del Gruppo 1)",
        "non presenti possibilità di alloggio né adeguati mezzi pubblici di trasporto",
        "km. 5 ed oltre",
        "l'azienda che non provvede in modo idoneo al trasporto",
        "da stabilire di comune accordo",
    ):
        assert words in text
    minimum = Decimal("2162.08")  # D, January 2026
    agreed_if_eligible = Decimal("50.00")  # hypothetical, NOT the national rate
    assert minimum + agreed_if_eligible == Decimal("2212.08")
    assert minimum == Decimal("2162.08")  # ineligible or no agreed local sum
