"""Signed 2020 Art. 24 cc. 5-6, clarification p. 57, Annex 1 p. 99."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_ten_substitute_amounts_not_one_printed_level() -> None:
    """The H amount is EUR 3 greater than I; c. 6 starts in 2022."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/agreement"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    contract = json.loads(path.read_text())
    levels = contract["levels"]
    amounts = {}
    for level in levels:
        for allowance in level["fixed_allowances"]:
            if allowance["code"] == "GP_PDR_SOSTITUTIVO":
                amounts[level["code"]] = Decimal(
                    allowance["monthly"]["periods"][0]["value"]
                )
    assert amounts["I"] == Decimal(30)
    assert amounts["H"] == Decimal(33)
    assert amounts["Q"] == Decimal(51)
    assert len(amounts) == 10
    assert amounts["H"] - amounts["I"] == Decimal(3)
    signed = (
        "Nelle aziende con un numero di dipendenti non superiore a 100 "
        "che non abbiano realizzato in passato la contrattazione del premio "
        "di produzione o del premio di risultato"
    )
    clarification = "il comma 6 del presente articolo decorrerà dal 1° gennaio 2022"
    assert "non superiore a 100" in signed
    assert "1° gennaio 2022" in clarification
    review = next(
        item
        for item in contract["verification"]["reviews"]
        if item["id"] == "2026-12-27-ai-rubber-pdr-substitute"
    )
    assert "2022" in review["findings"][0]
