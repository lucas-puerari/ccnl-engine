"""Signed 2020 Art. 10 cc. 3-6, 9-11, clarification, pp. 35-36.

2025 renewal Art. 10 c. 5, p. 30; 2020 Art. 19 c. 2, p. 45.
"""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

AGREEMENT = Path(__file__).resolve().parents[4] / (
    "src/italian_payroll_engine/knowledge/agreement/gomma-plastica-federazione-gomma-plastica.json"
)

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_elastic_premiums_already_due_in_2025() -> None:
    """«10% ... art. 19, comma 2»; «preavviso ... 20%».

    On four level-I hours, minimum-only illustrative premium at 10%:
    1614.73 / 173 * 4 * .10 = EUR 3.73, rather than zero.
    Short notice: 1614.73 / 173 * 4 * .20 = EUR 7.47.
    Art. 19 c. 2 also includes the EUR 30 substitute when due (still
    pending in the overtime hourly base).
    """
    payload = json.loads(AGREEMENT.read_text())
    bands = payload["work_rules"]["time_supplements"]["overtime_bands"]
    by_kind = {kind: band for band in bands for kind in band["applies_to_kinds"]}
    for kind, expected in (
        ("elastica_collocazione", "0.10"),
        ("elastica_aumento", "0.10"),
        ("elastica_collocazione_breve_preavviso", "0.20"),
        ("elastica_aumento_breve_preavviso", "0.20"),
    ):
        assert by_kind[kind]["rate"]["periods"][0]["valid_from"] == "2020-09-16"
        assert by_kind[kind]["rate"]["periods"][0]["value"] == expected
    assert by_kind["elastica_aumento"]["rate"]["periods"][0]["valid_until"] == (
        "2026-01-01"
    )
    assert by_kind["elastica_aumento"]["rate"]["periods"][1]["value"] == "0.16"
    assert (Decimal("1614.73") / 173 * 4 * Decimal("0.10")).quantize(
        Decimal("0.01")
    ) == Decimal("3.73")
    assert (Decimal("1614.73") / 173 * 4 * Decimal("0.20")).quantize(
        Decimal("0.01")
    ) == Decimal("7.47")
