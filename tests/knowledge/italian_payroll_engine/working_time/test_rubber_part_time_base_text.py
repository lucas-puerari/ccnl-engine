"""Signed 2020 Arts. 10 and 19, PDF pp. 35-36 and 45."""

from __future__ import annotations

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")

DATA = (
    Path(__file__).resolve().parents[4]
    / "src/italian_payroll_engine/knowledge/agreement"
    / "gomma-plastica-federazione-gomma-plastica.json"
)


def test_part_time_bands_include_result_substitute_not_cash_allowance() -> None:
    """Art. 10: «sulla retribuzione di cui all'art. 19, comma 2».

    Art. 19 c. 2: «indennità sostitutiva del premio di risultato di cui al
    comma 5 e al comma 6 dello stesso articolo 24». Ordinary Art. 12 c. 8
    instead calls for Art. 19 c. 1. I earns EUR 30 substitute per month.
    Four supplementary hours at 16%: 1644.73/173*4*.16 = EUR 6.08,
    rather than 1614.73/173*4*.16 = EUR 5.97.
    """
    data = json.loads(DATA.read_text())
    supplements = data["work_rules"]["time_supplements"]
    bands = {b["code"]: b for b in supplements["overtime_bands"]}
    for code in (
        "GP_ELASTIC_RELOC",
        "GP_ELASTIC_RELOC_SHORT",
        "OT_GP_ELASTIC_INCREASE",
        "GP_ELASTIC_INCREASE_SHORT",
        "OT_SUPPLEMENTARE",
    ):
        assert bands[code]["base_excluded"] == ["GP_CASH"]
    assert supplements["hourly_base_excluded"] == ["GP_CASH", "GP_PDR_SOSTITUTIVO"]
    euro = Decimal("0.01")

    def cash(monthly: str, rate: str) -> Decimal:
        return (Decimal(monthly) / 173 * 4 * Decimal(rate)).quantize(
            euro, rounding=ROUND_HALF_UP
        )

    assert cash("1614.73", "0.16") == Decimal("5.97")
    assert cash("1644.73", "0.16") == Decimal("6.08")
    assert cash("1614.73", "0.50") == Decimal("18.67")
    assert cash("1644.73", "0.50") == Decimal("19.01")
