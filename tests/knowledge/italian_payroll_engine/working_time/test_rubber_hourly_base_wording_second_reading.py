"""Signed Art. 12 c. 8, 2020 p. 39: 'elementi retributivi'."""

from __future__ import annotations

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
ROOT = Path(__file__).resolve().parents[4] / "src/italian_payroll_engine/knowledge"
SLUG = "gomma-plastica-federazione-gomma-plastica.json"


def test_signed_hourly_base_sentence_is_not_computivi() -> None:
    """«quote orarie degli elementi retributivi di cui al 1° comma dell'art. 19».

    Art. 19 c. 1: «indennità di funzione per la qualifica dei quadri»;
    Art. 12 c. 11: «salvo diversa disposizione aziendale».
    """
    agreement = json.loads((ROOT / "agreement" / SLUG).read_text())
    census = json.loads((ROOT / "census" / SLUG).read_text())
    rows = {r["id"]: r for r in census["requirements"]}
    base = agreement["work_rules"]["time_supplements"]["hourly_base_provenance"]
    assert "elementi retributivi" in base["location"]["quote"]
    assert "computivi" not in base["location"]["quote"]
    assert "not 'computivi'" in rows["overtime_weekday_41_48"]["remediation"]
    allowance_part = (Decimal(50) / 173 * 8 * Decimal("0.28")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    assert allowance_part == Decimal("0.65")
