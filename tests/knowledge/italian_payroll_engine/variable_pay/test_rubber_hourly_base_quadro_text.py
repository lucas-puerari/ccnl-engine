"""Signed 2020 Arts. 12 cc. 8/11 and 19 c. 1, PDF pp. 39/45."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_quadro_allowance_in_shift_base_and_company_exception() -> None:
    """The signed pay list names function pay and preserves company exceptions."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/agreement"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    contract = json.loads(path.read_text())
    base = contract["work_rules"]["time_supplements"]["hourly_base_provenance"]
    assert "1° comma dell'art. 19" in base["location"]["quote"]
    signed_c1 = "indennità di funzione per la qualifica dei quadri"
    assert signed_c1 in base["location"]["quote"]
    assert "salvo diversa disposizione aziendale" in base["location"]["quote"]
    assert "Q function allowance" in base["transformation"]
    assert "salvo diversa disposizione aziendale" in base["transformation"]
    assert (Decimal(50) / 173 * 8 * Decimal("0.28")).quantize(
        Decimal("0.01")
    ) == Decimal("0.65")
    assert "EUR 5.16" in base["transformation"]
