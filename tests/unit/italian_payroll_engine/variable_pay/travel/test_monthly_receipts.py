"""Domestic mission reimbursement boundaries and skipped events."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.monthly.rules import monthly_receipts

_DAY = TravelAllowanceEvent(date(2026, 3, 10), 1, True, "none")
_RATE = Decimal("79.40")


def _terms(
    *events: TravelAllowanceEvent,
    category: WorkerCategory | None = WorkerCategory.QUADRO,
) -> TravelTerms:
    """Load the agreement for direct tests.

    Returns:
        The bundled monthly receipt clause with the given day blocks.
    """
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    return TravelTerms(work.travel_allowance, "abi", events=events, category=category)


@pytest.mark.parametrize(
    "event",
    [
        replace(_DAY, abroad=True),
        replace(_DAY, relocation=True),
        replace(_DAY, event_date=date(2023, 11, 22)),
        replace(_DAY, daily_amount=Decimal(80)),
    ],
)
def test_monthly_rule_applies_only_to_unsettled_domestic_missions(
    event: TravelAllowanceEvent,
) -> None:
    """Do not reprice foreign missions, transfers or a settled amount."""
    assert monthly_receipts(event, _terms(event), _RATE) == (0, Decimal(0))


def test_receipt_days_count_only_eligible_prior_days_and_cap_expenses() -> None:
    """Three days in Italy and one abroad leave one receipt day in this block."""
    event = replace(_DAY, days=3, documented_expenses=Decimal(120))
    short = replace(_DAY, distance_km=Decimal(25), days=4)
    abroad = replace(_DAY, abroad=True, days=1)
    previous_month = replace(_DAY, event_date=date(2026, 2, 20), days=4)
    ordinary = replace(_DAY, distance_km=Decimal("25.01"), days=3)
    terms = _terms(previous_month, abroad, short, ordinary, event, ordinary)
    assert monthly_receipts(event, terms, _RATE) == (1, _RATE)
    assert monthly_receipts(abroad, terms, _RATE) == (0, Decimal(0))
    assert monthly_receipts(short, terms, _RATE) == (4, Decimal(0))
    assert monthly_receipts(ordinary, terms, _RATE) == (3, Decimal(0))


def test_monthly_count_accepts_only_prior_blocks_in_the_context() -> None:
    """When the context lists only earlier days, count all of those days."""
    prior = replace(_DAY, event_date=date(2026, 3, 5), days=5)
    assert monthly_receipts(_DAY, _terms(prior), _RATE) == (0, Decimal(0))


def test_rules_absent_or_on_a_different_agreement() -> None:
    """The general handler leaves other agreements' rates alone."""
    assert monthly_receipts(_DAY, None, _RATE) == (0, Decimal(0))
    terms = _terms(_DAY)
    assert terms.rules is not None
    rules = terms.rules.model_copy(update={"monthly_mission_receipts": None})
    assert monthly_receipts(_DAY, replace(terms, rules=rules), _RATE) == (0, Decimal(0))


@pytest.mark.parametrize(
    ("category", "before", "after", "expected"),
    [
        (WorkerCategory.IMPIEGATO, 2, 2, (1, Decimal(30))),
        (WorkerCategory.IMPIEGATO, 2, 3, (0, Decimal(0))),
        (None, 5, 0, (0, Decimal(0))),
        (WorkerCategory.QUADRO, 2, 3, (1, Decimal(30))),
        (WorkerCategory.QUADRO, 0, 5, (1, Decimal(30))),
    ],
)
def test_past_five_days_the_areas_are_paid_for_the_whole_month(
    category: WorkerCategory | None,
    before: int,
    after: int,
    expected: tuple[int, Decimal],
) -> None:
    """The month counts the later blocks too; five days are still receipts."""
    event = replace(_DAY, documented_expenses=Decimal(30))
    blocks = [replace(_DAY, days=before)] if before else []
    later = [replace(_DAY, days=after)] if after else []
    terms = _terms(*blocks, event, *later, category=category)
    assert monthly_receipts(event, terms, _RATE) == expected
