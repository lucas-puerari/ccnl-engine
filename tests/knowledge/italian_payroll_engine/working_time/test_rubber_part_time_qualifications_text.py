"""Art. 10 cc. 5-6, 11 and clarification, signed 2020 pp. 35-36."""

from __future__ import annotations

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
ROOT = Path(__file__).resolve().parents[4] / "src/italian_payroll_engine/knowledge"
SLUG = "gomma-plastica-federazione-gomma-plastica.json"


def test_employee_request_notice_window_and_deferred_premium() -> None:
    """«richieste dal lavoratore interessato per sua necessità» → no c. 5 premium.

    C. 6: «ore prestate nei giorni compresi tra il preavviso effettivamente
    dato e quello normale di 7 giorni». C. 11: «comprensiva dell'incidenza
    degli istituti retributivi ... indiretti e differiti».
    """
    agreement = json.loads((ROOT / "agreement" / SLUG).read_text())
    census = json.loads((ROOT / "census" / SLUG).read_text())
    bands = {
        band["code"]: band
        for band in agreement["work_rules"]["time_supplements"]["overtime_bands"]
    }
    rows = {row["id"]: row for row in census["requirements"]}
    base = Decimal("1644.73") / 173  # I: 1614.73 minimum + 30 substitute

    def premium(hours: str, rate: str) -> Decimal:
        return (base * Decimal(hours) * Decimal(rate)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

    assert bands["GP_ELASTIC_RELOC"]["rate"]["periods"][0]["value"] == "0.10"
    assert bands["GP_ELASTIC_RELOC_SHORT"]["rate"]["periods"][0]["value"] == "0.20"
    assert premium("4", "0.10") == Decimal("3.80")
    assert (
        "NOT due when the worker requests"
        in (rows["part_time_elastic_10_20"]["remediation"])
    )
    assert premium("2", "0.20") + premium("2", "0.10") == Decimal("5.70")
    assert premium("4", "0.20") == Decimal("7.61")
    assert bands["OT_SUPPLEMENTARE"]["tfr"] == "excluded"
    assert premium("4", "0.16") == Decimal("6.08")
    assert (Decimal("6.08") / Decimal("13.5")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    ) == Decimal("0.45")
    assert (
        "already-inclusive premium"
        in (rows["part_time_supplemental_16_50"]["remediation"])
    )
