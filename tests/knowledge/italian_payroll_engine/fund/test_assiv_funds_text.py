"""Renewal 30 May 2023, replacement arts. 3, 6 and health, pp. 14, 16, 29-30."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _funds(funds: frozenset[str], *, part_time: bool = False) -> dict[str, Decimal]:
    """Run April 2026 for GPG level 4, minimum EUR 1,468.88.

    Returns:
        Fund ledger entries with their monthly period removed from the key.
    """
    worker: dict[str, object] = {}
    if part_time:
        worker.update(
            weekly_hours=WeeklyHours(Decimal(20)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        )
    result = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        employer=EmployerProfile(headcount=Headcount(10), contractual_funds=funds),
        **worker,  # type: ignore[arg-type]
    )
    return {
        entry.entry_id.replace("_2026-04-regular", ""): entry.amount
        for entry in result.ledger_entries
        if any(f"{code}_" in entry.entry_id for code in ("ebn", "coasco", "fasiv"))
    }


def test_bilateral_and_contractual_assistance_shares() -> None:
    """1,468.88 x 0.1% = 1.47; x 0.15% = 2.20 (pp. 14, 16)."""
    entries = _funds(frozenset({"ebn", "coasco", "fasiv"}))
    assert {k: v for k, v in entries.items() if "ebn_" in k} == {
        "ebn_er": Decimal("1.47"),
        "ebn_emp": Decimal("1.47"),
    }
    assert {k: v for k, v in entries.items() if "coasco_" in k} == {
        "coasco_er": Decimal("2.20"),
        "coasco_emp": Decimal("1.47"),
    }


def test_bilateral_default_pays_the_worker() -> None:
    """2023 art. 3 p. 14: 0.3% x 1,468.88 = EUR 4.41."""
    entries = _funds(frozenset({"coasco", "fasiv"}))
    assert entries["allowance_ebn_element"] == Decimal("4.41"), entries


@pytest.mark.parametrize(("part_time", "due"), [(False, "10.00"), (True, "7.00")])
def test_fasiv_full_and_part_time(part_time: bool, due: str) -> None:
    """2023 health art. p. 29: EUR 10 full time, EUR 7 part time."""
    entries = _funds(frozenset({"ebn", "coasco", "fasiv"}), part_time=part_time)
    assert entries["fasiv_er"] == Decimal(due)
    # D.L. 103/1991 art. 9-bis: 10% of the employer share to INPS.
    assert entries["fasiv_solidarity"] == Decimal(due) / 10


def test_fasiv_default_pays_thirty_even_to_part_timer() -> None:
    """2023 health art. p. 30: EUR 30 each month, no proration stated."""
    entries = _funds(frozenset({"ebn", "coasco"}), part_time=True)
    assert entries["allowance_fasiv_element"] == Decimal("30.00"), entries


@pytest.mark.parametrize("extra", ["thirteenth", "fourteenth"])
def test_fasiv_default_is_due_also_on_extra_months(extra: str) -> None:
    """2023 health art. p. 30: EUR 30 'ivi incluse quelle aggiuntive'."""
    result = commercio_run(
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        month=6,
        run=getattr(PayrollRun, extra)(year=2026, payment_month=6),
        employer=EmployerProfile(
            headcount=Headcount(10), contractual_funds=frozenset({"ebn", "coasco"})
        ),
    )
    assert sum(
        (
            entry.amount
            for entry in result.ledger_entries
            if "allowance_fasiv_element" in entry.entry_id
        ),
        Decimal(0),
    ) == Decimal("30.00")
