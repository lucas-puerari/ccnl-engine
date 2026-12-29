"""Signed multieweek deduction, dated health route, and recovery conditions."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
ROOT = Path(__file__).resolve().parents[4]
SLUG = "gomma-plastica-federazione-gomma-plastica.json"


def _data() -> tuple[dict[str, Any], dict[str, Any]]:
    """Read both compared knowledge records.

    Returns:
        The agreement and census rows by identifier.
    """
    agreement = json.loads(
        (ROOT / "src/italian_payroll_engine/knowledge/agreement" / SLUG).read_text()
    )
    census = json.loads(
        (ROOT / "src/italian_payroll_engine/knowledge/census" / SLUG).read_text()
    )
    return agreement, {row["id"]: row for row in census["requirements"]}


def test_multweek_uses_forty_hour_reference() -> None:
    """Art. 20 c. 10 retains forty hours despite a variable weekly schedule."""
    agreement, census = _data()
    text = agreement["work_rules"]["absence_rules"]["provenance"]["transformation"]
    assert "multieweek schedule" in text
    assert "40 weekly hours" in text
    assert "40 weekly hours" in census["base_salary_unpaid_absence"]["remediation"]
    assert (Decimal("2162.08") / 184 * 8).quantize(Decimal("0.01")) == Decimal("94.00")
    assert (Decimal("2162.08") / Decimal("220.8") * 8).quantize(
        Decimal("0.01")
    ) == Decimal("78.34")


def test_company_health_route_needs_2023_scheme() -> None:
    """Title IV C.8 cannot route a later scheme's EUR 14 away from FASG&P."""
    agreement, census = _data()
    fund = next(
        x
        for x in agreement["parameters"]["health_funds"]
        if x["code"] == "fasg_p_company"
    )
    text = fund["provenance"]["transformation"]
    assert "operating on 1 January 2023" in text
    assert "national scheme by default" in text
    assert (
        "1 January 2023"
        in census["healthcare_contribution_company_scheme"]["remediation"]
    )
    assert fund["employer"]["monthly"]["periods"][0]["value"] == "14.00"


def test_recovery_requires_cause_agreement_and_daily_limit() -> None:
    """Art. 32 permits the normal rate only for qualifying recovered hours."""
    agreement, census = _data()
    note = next(
        x for x in agreement["coverage"]["notes"] if "Art. 32, base" in x["text"]
    )
    text = note["provenance"]["transformation"]
    assert "force majeure or interruptions agreed by the territorial unions" in text
    assert "one hour daily" in text
    assert "nonworking weekdays for rotating shifts" in text
    assert (
        "territorial unions" in census["base_salary_work_interruption"]["remediation"]
    )
    assert (Decimal("1614.73") / 173).quantize(Decimal("0.01")) == Decimal("9.33")
