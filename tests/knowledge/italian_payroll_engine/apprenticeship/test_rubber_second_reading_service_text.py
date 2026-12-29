"""Hand checks against signed apprenticeship and seniority clauses."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")

ROOT = Path(__file__).resolve().parents[4]
SLUG = "gomma-plastica-federazione-gomma-plastica.json"


def test_renewal_reductions_and_old_cohort_are_not_added() -> None:
    """R25 Art. 2 cc. 18-19 pp. 21-22; Art. 70 p. 38."""
    rows = json.loads(
        (ROOT / "src/italian_payroll_engine/knowledge/census" / SLUG).read_text()
    )["requirements"]
    row = next(item for item in rows if item["id"] == "worker_category_apprentice")
    words = row["remediation"]
    assert "EQF 4/5" in words
    assert "EQF 6/7" in words
    assert "do NOT add" in words
    assert "2026-01-01" in words
    # «ridotta ... di 6 mesi, 6 mesi, 12 mesi»; prior certified service
    # «entro un massimo di 6 mesi»; «prevale la maggiore riduzione».
    assert 36 - max(12, 6) == 24
    assert 36 - 6 == 30
    # D destination, F training level on the January 2026 minimum table.
    assert Decimal("2162.08") - Decimal("2021.12") == Decimal("140.96")


def test_confirmed_service_and_promotion_do_not_restart_steps() -> None:
    """Base Art. 2 c. 14 p. 22 / R25 c. 12 p. 20; Art. 23 p. 51."""
    agreement = json.loads(
        (ROOT / "src/italian_payroll_engine/knowledge/agreement" / SLUG).read_text()
    )
    rows = json.loads(
        (ROOT / "src/italian_payroll_engine/knowledge/census" / SLUG).read_text()
    )["requirements"]
    seniority = next(item for item in rows if item["id"] == "seniority_biennial_levels")
    promotion = next(
        item for item in rows if item["id"] == "seniority_level_change_keeps_matured"
    )
    assert (
        "periodo di apprendistato" in seniority["remediation"]
        or "apprenticeship period" in seniority["remediation"]
    )
    assert "EUR 16.53" in seniority["remediation"]
    assert (
        agreement["parameters"]["seniority_increments"]["apprentice_amount"]["periods"][
            0
        ]["value"]
        == "0.00"
    )
    # «Il quoziente indicherà il numero intero e la frazione ... da maturare».
    assert "fractional" in promotion["remediation"]
    assert Decimal("10.33") * 3 + Decimal("11.88") == Decimal("42.87")
