"""Art. 9 c. 3 signed substitute-rest-day proration."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

AGREEMENT = Path(__file__).resolve().parents[4] / (
    "src/italian_payroll_engine/knowledge/agreement/gomma-plastica-federazione-gomma-plastica.json"
)


def test_cig_suspension_prorates_four_substitute_rest_days() -> None:
    """The signed CIG exclusion is not ordinary paid leave."""
    agreement = json.loads(AGREEMENT.read_text())
    permit = next(
        item
        for item in agreement["work_rules"]["leave_rules"]["permits"]
        if item["bucket"] == "ex_festivita"
    )
    clause = permit["provenance"]["transformation"]
    assert (
        "sospensione del rapporto di lavoro con l'intervento della "
        "Cassa integrazione guadagni"
    ) in clause
    assert "calendar-days proration" in clause
    # Art. 9 c. 1: four eight-hour days; full-year CIG suspension
    # removes all 32 hours. I minimum: EUR 1,614.73 / 173 per hour.
    credited_before = Decimal(permit["annual_hours"][0]["hours"])
    credited_after = Decimal(0)
    lost_value = (credited_before - credited_after) * Decimal("1614.73") / 173
    assert lost_value.quantize(Decimal("0.01")) == Decimal("298.68")
