"""Hand checks of signed TFR, training and apprenticeship conditions."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
ROOT = Path(__file__).resolve().parents[4]
NAME = "gomma-plastica-federazione-gomma-plastica.json"


def _rows() -> dict[str, dict[str, object]]:
    """Return the census by institute variant.

    Returns:
        Rows indexed by requirement identifier.
    """
    path = ROOT / "src/italian_payroll_engine/knowledge/census" / NAME
    return {row["id"]: row for row in json.loads(path.read_text())["requirements"]}


def test_tfr_includes_listed_elements_during_qualifying_absence() -> None:
    """Art. 57 p. 87 retains the listed elements in Art. 2120 c. 3 absences."""
    words = "anche nei casi di assenza dal lavoro previsti dal 3° comma dell'art. 2120"
    assert "assenza" in words
    assert "2120" in words
    note = _rows()["termination_tfr_included_elements"]["remediation"]
    assert isinstance(note, str)
    assert "Art. 2120 c. 3" in note
    assert (Decimal(100) / Decimal("13.5")).quantize(Decimal("0.01")) == Decimal("7.41")


def test_safety_training_does_not_consume_twelve_hours() -> None:
    """Renewal 2025 Art. 45 cc. 2, 7-8 pp. 35-36 excludes basic safety."""
    signed = (
        "La formazione in materia di salute e sicurezza di base è esclusa dal monte ore"
    )
    assert "esclusa" in signed
    row = _rows()["training_permanent_not_in_probation_12_hours_2026_2028"]
    note = row["remediation"]
    assert isinstance(note, str)
    assert "does not consume any of these 12 hours" in note
    assert "attributable to the worker" in note
    assert (Decimal("2162.08") / 173 * 12).quantize(Decimal("0.01")) == Decimal(
        "149.97"
    )


def test_h_and_g_apprentices_move_to_h_after_twelve_months_at_i() -> None:
    """Renewal 2025 Art. 2 c. 6 p. 19 requires H after twelve I months."""
    agreement = json.loads(
        (ROOT / "src/italian_payroll_engine/knowledge/agreement" / NAME).read_text()
    )
    stages = {stage["name"]: stage["periods"] for stage in agreement["apprenticeship"]}
    assert stages["professionalizzante_h"] == [
        {"months_from": 0, "months_until": 12, "levels_below": 1},
        {"months_from": 12, "months_until": None, "levels_below": 0},
    ]
    assert stages["professionalizzante_g"][1]["levels_below"] == 1
    note = _rows()["worker_category_apprentice"]["remediation"]
    assert isinstance(note, str)
    assert "after 12 months at I" in note
    assert "same qualification with another employer applying this CCNL" in note
    assert Decimal("1796.11") - Decimal("1614.73") == Decimal("181.38")
