"""Signed 2020 Arts. 14-15, PDF pp. 40-41: shift average in festivities."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_shift_average_in_extra_holiday_quota() -> None:
    """The signed festivities wording adds EUR 4 per EUR 100 monthly average."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/census"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text())["requirements"]
    text = next(row for row in rows if row["id"] == "shift_work_average_for_leave")[
        "remediation"
    ]
    assert "agli effetti delle festività" in text
    assert "delle ferie, della tredicesima mensilità" in text
    assert "EUR 4.00" in text
    assert Decimal(100) / 25 == Decimal("4.00")
