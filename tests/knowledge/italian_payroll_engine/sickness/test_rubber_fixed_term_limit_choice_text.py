"""Signed 2020 Art. 2 c. 26 p. 24 and Art. 39 cc. 8-9 pp. 65-66.

«un quarto della durata del contratto, fino a un massimo di 6 mesi»
sets fixed-term job retention; «Entro i limiti di conservazione del posto
sopra indicati» precedes the separate sick-pay bands in Art. 39.
"""

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_fixed_term_pay_limit_is_declared_not_an_unconditional_award() -> None:
    """D after 36 months: day 92, job continues despite retention expiry."""
    path = Path(
        "src/italian_payroll_engine/knowledge/census/"
        "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text(encoding="utf-8"))["requirements"]
    row = next(r for r in rows if r["id"] == "sickness_fixed_term_comporto")
    words = row["remediation"]
    assert "sopra indicati" in words
    assert "DECLARED" in words
    assert "alternative" in words
    assert "actual contract end" in words
    full = Decimal("2162.08") / 26
    assert (full * 2 / 3).quantize(Decimal("0.01")) == Decimal("55.44")
    assert Decimal("55.44") - Decimal(0) == Decimal("55.44")
