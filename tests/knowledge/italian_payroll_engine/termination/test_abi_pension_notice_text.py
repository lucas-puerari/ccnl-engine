"""Annex 6(2), signed coordinated PDF p. 303: age-retirement notice."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import DismissalGround
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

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
    """Employer states retirement eligibility and improved pension separately."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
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
    """Annex 6(2) pays two monthly wages at this tenure.

    At 3A1, 2 x 2742.34 x 13/12 = EUR 5941.74.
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
