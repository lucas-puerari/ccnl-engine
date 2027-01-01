"""Annex 6(1), signed coordinated PDF p. 302: incapacity notice."""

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
    ("level", "years", "pension", "months"),
    [
        ("QD3", 4, "none", "5"),
        ("QD3", 8, "none", "6"),
        ("QD3", 16, "none", "10"),
        ("3A1", 4, "none", "2"),
        ("3A1", 8, "none", "4"),
        ("3A1", 20, "none", "8"),
        ("1e2A", 4, "none", "1.5"),
        ("1e2A", 9, "none", "3"),
        ("1e2A", 18, "none", "6"),
        ("QD3", 8, "maximum", "4"),
        ("3A1", 8, "maximum", "2"),
        ("1e2A", 8, "maximum", "1.5"),
        ("QD3", 8, "partial", "4.5"),
        ("3A1", 8, "partial", "3"),
        ("1e2A", 9, "partial", "2.25"),
    ],
)
def test_incapacity_notice_by_area_service_and_company_pension(
    level: str, years: int, pension: str, months: str
) -> None:
    """The signed 25% reduction applies to the non-improved column, not stipendio."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    roles = {
        "none": frozenset(),
        "maximum": frozenset({"maximum_improved_company_pension"}),
        "partial": frozenset({"partial_improved_company_pension"}),
    }[pension]
    band = work.notice.band(
        level,
        TerminationCause.DISMISSAL,
        years * 12,
        WorkerCategory.QUADRO if level.startswith("QD") else WorkerCategory.IMPIEGATO,
        ground=DismissalGround.INCAPACITY,
        roles=roles,
    )
    assert band is not None
    paid_months = (
        band.indemnity_months or Decimal(band.months) + Decimal(band.days) / 30
    )
    assert paid_months == Decimal(months)


@pytest.mark.parametrize(
    ("ground", "role"),
    [
        (DismissalGround.INCAPACITY, "maximum_improved_company_pension"),
        (DismissalGround.RETIREMENT, "improved_company_pension"),
    ],
)
def test_unified_area_pension_column_uses_45_calendar_days(
    ground: DismissalGround, role: str
) -> None:
    """The worked notice is 45 days, while substitution pays 45/30 months."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(
        "1e2A",
        TerminationCause.DISMISSAL,
        96,
        WorkerCategory.IMPIEGATO,
        ground=ground,
        roles=frozenset({role}),
    )
    assert band is not None
    assert (band.months, band.days, band.indemnity_months) == (0, 45, Decimal("1.5"))


@pytest.mark.parametrize(
    ("hire", "expected"),
    [
        (date(2022, 3, 1), "6049.07"),  # 48 months
        (date(2022, 2, 1), "6049.07"),  # 49 months
        (date(2021, 4, 1), "6049.07"),  # 59 months
        (date(2021, 3, 2), "6049.07"),  # one day before five years
        (date(2021, 3, 1), "7561.34"),  # 60 months
    ],
)
def test_incapacity_indemnity_steps_only_on_completed_years(
    hire: date, expected: str
) -> None:
    """Third area: (2742.34 + 49.54) x 13/12 x 2 or 2.5 pays."""
    result = terminate(
        Leaver("bancari-abi", "3A1", hire, WorkerCategory.IMPIEGATO),
        date(2026, 3, 1),
        TerminationCause.DISMISSAL,
        ground=DismissalGround.INCAPACITY,
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "notice_indemnity_item"
    ] == [Decimal(expected)]


def test_incapacity_without_company_pension_owes_two_months() -> None:
    """3A1 after two years: minimum two months, 2 x 2742.34 x 13/12 = EUR 5941.74."""
    result = terminate(
        Leaver("bancari-abi", "3A1", date(2024, 1, 1), WorkerCategory.IMPIEGATO),
        date(2026, 3, 31),
        TerminationCause.DISMISSAL,
        ground=DismissalGround.INCAPACITY,
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "notice_indemnity_item"
    ] == [Decimal("5941.74")]


def test_a_certified_incapacity_resignation_owes_no_notice() -> None:
    """Annex 6(1), p. 302 and art. 86(1)(a), p. 214: exempt worker owes zero.

    An ordinary resignation with no notice owes a month. At 3A1 with no
    steps that is 2742.34 x 13/12 = 2970.87; none is due for certified incapacity.
    """
    result = terminate(
        Leaver("bancari-abi", "3A1", date(2024, 1, 1), WorkerCategory.IMPIEGATO),
        date(2026, 3, 31),
        TerminationCause.RESIGNATION,
        ground=DismissalGround.INCAPACITY,
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.reason_code == "notice_excluded_on_incapacity_resignation"
    )
    assert decision.amount == Decimal(0)
