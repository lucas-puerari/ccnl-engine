"""Signed sickness eligibility and control duties for the rubber agreement."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
ROOT = Path(__file__).resolve().parents[4]
SLUG = "gomma-plastica-federazione-gomma-plastica.json"


def _rows() -> dict[str, dict[str, Any]]:
    """Return the census requirements by identifier.

    Returns:
        The requirement records indexed by identifier.
    """
    census = json.loads(
        (ROOT / "src/italian_payroll_engine/knowledge/census" / SLUG).read_text()
    )
    return {row["id"]: row for row in census["requirements"]}


def test_group_three_control_and_thirteenth_conditions() -> None:
    """Art. 39 cc. 7 and 9 and clarification 3 limit the employer treatment."""
    text = _rows()["sickness_operai"]["remediation"]
    assert "probation or CIG" in text
    assert "up to ten days" in text
    assert "hospital or previously verified days" in text
    assert "thirteenth month" in text
    assert (Decimal("2162.08") / 26).quantize(Decimal("0.01")) == Decimal("83.16")


def test_groups_one_two_lose_treatment_only_on_qualifying_breach() -> None:
    """A disqualified day is not an ordinary two-thirds-pay day."""
    text = _rows()["sickness_impiegati_quadri"]["remediation"]
    assert "probation and CIG" in text
    assert "forfeits all economic treatment" in text
    assert "except hospital days" in text
    assert Decimal("83.16") * 2 / 3 == Decimal("55.44")
    assert Decimal("55.44") / 2 == Decimal("27.72")


def test_apprentice_in_cig_has_no_employer_top_up() -> None:
    """Renewal 2025 Art. 2 c. 10 requires both absence of CIG and probation."""
    text = _rows()["sickness_apprentice"]["remediation"]
    assert "out of probation and not in CIG" in text
    assert "never" not in text
    assert (Decimal("1614.73") / 26 * Decimal("0.75")).quantize(
        Decimal("0.01")
    ) == Decimal("46.58")
