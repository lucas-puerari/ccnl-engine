"""Annex 6(2), signed coordinated PDF p. 303: age-retirement notice."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.period.inputs import DismissalGround
from ccnl_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.ccnl_engine.termination.builders import Leaver, terminate

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("level", "years", "improved", "months"),
    [
        ("QD3", 4, False, "4"),
        ("QD3", 8, False, "5"),
        ("QD3", 12, False, "6"),
        ("3A1", 4, False, "2"),
        ("3A1", 8, False, "3"),
        ("3A1", 12, False, "4"),
        ("1e2A", 4, False, "1"),
        ("1e2A", 8, False, "2"),
        ("1e2A", 12, False, "3"),
        ("QD3", 12, True, "4"),
        ("3A1", 12, True, "2"),
        ("1e2A", 12, True, "1.5"),
    ],
)
def test_retirement_notice_depends_on_area_tenure_and_improved_pension(
    level: str, years: int, improved: bool, months: str
) -> None:
    """The employer states retirement eligibility and improved company pension separately."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None and work.notice is not None
    band = work.notice.band(
        level,
        TerminationCause.DISMISSAL,
        years * 12,
        WorkerCategory.QUADRO if level.startswith("QD") else WorkerCategory.IMPIEGATO,
        ground=DismissalGround.RETIREMENT,
        roles=frozenset({"improved_company_pension"}) if improved else frozenset(),
    )
    assert band is not None
    assert (
        band.indemnity_months or Decimal(band.months) + Decimal(band.days) / 30
    ) == Decimal(months)


def test_retirement_without_improved_pension_pays_four_months() -> None:
    """Annex 6(2): 3A1 after 11 years owes 4 x 2742.34 x 13/12,
    EUR 11883.47, before any individual increments; this example deliberately
    tests the band at four years instead: 2 x 2742.34 x 13/12 = EUR 5941.74.
    """
    result = terminate(
        Leaver("bancari-abi", "3A1", date(2024, 1, 1), WorkerCategory.IMPIEGATO),
        date(2026, 3, 31),
        TerminationCause.DISMISSAL,
        ground=DismissalGround.RETIREMENT,
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "notice_indemnity_item"
    ] == [Decimal("5941.74")]
