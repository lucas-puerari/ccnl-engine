"""Hand checks against signed Art. 39, Art. 57 and the 2023/2025 renewals."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
ROOT = Path(__file__).resolve().parents[4]
NAME = "gomma-plastica-federazione-gomma-plastica.json"


def test_protection_leave_two_renewals_are_a_declared_choice() -> None:
    """The signed additional months admit a cumulative worker-favourable reading."""
    rows = json.loads(
        (ROOT / "src/italian_payroll_engine/knowledge/census" / NAME).read_text()
    )["requirements"]
    text = next(
        row["remediation"]
        for row in rows
        if row["id"] == "domestic_violence_leave_extra_two_months"
    )
    assert "per un ulteriore periodo retribuito di due mesi" in text
    assert "per un periodo retribuito ulteriore di tre mesi fermo restando" in text
    assert "DECLARED" in text
    assert "3+2+3" in text
    assert "3+3" in text
    minimum = Decimal("2162.08")
    assert minimum * 5 == Decimal("10810.40")
    assert minimum * 3 == Decimal("6486.24")
    assert minimum * (5 - 3) == Decimal("4324.16")


def test_unpaid_sickness_leave_is_neutral_for_both_counts() -> None:
    """The ten-month unpaid leave is neutral for retention and observation."""
    rows = json.loads(
        (ROOT / "src/italian_payroll_engine/knowledge/census" / NAME).read_text()
    )["requirements"]
    text = next(
        row["remediation"] for row in rows if row["id"] == "sickness_rolling_36_months"
    )
    assert "periodo neutro" in text
    assert "né ai fini del calcolo del periodo di conservazione del posto" in text
    assert "né dell'arco temporale di 36 mesi" in text
    assert "cannot pause" in text
    assert (Decimal("2162.08") / 26 * Decimal(2) / 3).quantize(
        Decimal("0.01")
    ) == Decimal("55.44")


def test_historical_termination_amounts_are_conditional_not_repaid() -> None:
    """The historical credits cannot be granted twice on termination."""
    path = ROOT / "src/italian_payroll_engine/knowledge/agreement" / NAME
    agreement = json.loads(path.read_text())
    text = next(
        note["text"]
        for note in agreement["coverage"]["notes"]
        if note["text"].startswith("HISTORIC TFR")
    )
    assert "in force and not in probation on 31 March 1977" in text
    assert "in force and not in probation on 14 July 1980" in text
    assert "Amounts already paid must not be paid again" in text
    assert Decimal("28.41") + Decimal("64.56") == Decimal("92.97")
    assert Decimal("92.97") - Decimal("28.41") == Decimal("64.56")
