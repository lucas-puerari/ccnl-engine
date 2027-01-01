"""ABI art. 87(5), annex 6(4), signed PDF pp. 216 and 305."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("level", "years", "improved", "months"),
    [
        ("QD3", 4, False, "5"),
        ("QD3", 8, False, "6"),
        ("QD3", 16, False, "10"),
        ("3A1", 4, False, "2"),
        ("3A1", 8, False, "3"),
        ("3A1", 12, False, "4"),
        ("1e2A", 4, False, "1"),
        ("1e2A", 8, False, "2"),
        ("1e2A", 12, False, "3"),
        ("QD3", 4, True, "5"),
        ("3A1", 4, True, "3"),
        ("1e2A", 4, True, "2.5"),
    ],
)
def test_survivors_notice_by_area_service_and_improved_pension(
    level: str, years: int, improved: bool, months: str
) -> None:
    """Annex 6(4): monthly payments depend on improved company pension."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(
        level,
        TerminationCause.DEATH,
        years * 12,
        WorkerCategory.QUADRO if level.startswith("QD") else WorkerCategory.IMPIEGATO,
        roles=frozenset({"improved_company_pension"}) if improved else frozenset(),
    )
    assert band is not None
    assert (
        band.indemnity_months or Decimal(band.months) + Decimal(band.days) / 30
    ) == Decimal(months)


def test_a_death_pays_survivors_three_months_in_addition_to_monthly_salary() -> None:
    """3A1: 3 x 2742.34 x 13/12 = EUR 8912.605, EUR 8912.60 half-even.

    The salary of March itself remains EUR 2742.34 under art. 87(5).
    """
    result = terminate(
        Leaver(
            "bancari-abi",
            "3A1",
            date(2024, 1, 1),
            WorkerCategory.IMPIEGATO,
            roles=frozenset({"improved_company_pension"}),
        ),
        date(2026, 3, 31),
        TerminationCause.DEATH,
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "notice_indemnity_item"
    ] == [Decimal("8912.60")]


def test_quadro_death_counts_only_completed_years_above_six() -> None:
    """Annex 6(4), p. 305: six years and a month earn five monthly pays.

    QD3 March 2026: 5 x (4396.88 + 109.61) x 13/12 = 24410.15,
    not the 5.5-month amount (26851.17) for a seventh completed year.
    """
    result = terminate(
        Leaver("bancari-abi", "QD3", date(2020, 2, 1), WorkerCategory.QUADRO),
        date(2026, 3, 31),
        TerminationCause.DEATH,
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "notice_indemnity_item"
    ] == [Decimal("24410.15")]
