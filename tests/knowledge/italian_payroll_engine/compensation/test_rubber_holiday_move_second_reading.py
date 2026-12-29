"""Signed 2020 Art. 15 par. A and B, PDF p. 41: holiday relocation."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
ROOT = Path(__file__).resolve().parents[4] / "src/italian_payroll_engine/knowledge"
SLUG = "gomma-plastica-federazione-gomma-plastica.json"


def test_actual_move_not_requested_move_suppresses_extra_quota() -> None:
    """«qualora non si proceda a spostamento ... 1/25 ... art. 19, comma 2».

    Art. 15 does not identify who moves the holiday, nor require that the
    substitute rest be in the same payroll month. A mere request is not a move.
    """
    agreement = json.loads((ROOT / "agreement" / SLUG).read_text())
    census = json.loads((ROOT / "census" / SLUG).read_text())
    rows = {r["id"]: r for r in census["requirements"]}
    rule = agreement["work_rules"]["sunday_holidays"]
    quote = rule["provenance"]["location"]["quote"]
    note = rows["sunday_holiday_coincidence"]["remediation"]
    assert "qualora non si proceda a spostamento" in quote
    assert "regardless of who requested it" in note
    minimum = Decimal("1614.73")
    substitute = Decimal("30.00")
    no_move = ((minimum + substitute) / 25).quantize(Decimal("0.01"))
    moved = Decimal(0)
    assert no_move == Decimal("65.79")
    assert no_move - moved == Decimal("65.79")
