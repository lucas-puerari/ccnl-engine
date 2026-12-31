"""AGIDAE's official economic evidence agrees with the existing table."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("scuole-private-agidae")
def test_agidae_economic_table() -> None:
    """The level-six increase remains EUR 2,205.27 - 2,138.71 = 66.56."""
    series = load_ccnl("scuole-private-agidae").level_by_code("L6").base_salary
    assert series.value_at(date(2026, 9, 1)) == Decimal("2138.71")
    assert series.value_at(date(2027, 12, 1)) == Decimal("2205.27")
    provenance = series.periods[-1].provenance
    assert provenance is not None
    (evidence,) = provenance.corroboration
    assert evidence.status == "derived"
    assert evidence.location is not None
    assert evidence.location.source_document.document_id == "cnel-245694"
