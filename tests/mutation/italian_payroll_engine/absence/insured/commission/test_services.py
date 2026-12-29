"""The days away that hold no commissions, one condition at a time."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.commission.services import _holds
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commission_minimum_away_text as text,
)

pytestmark = pytest.mark.census("commercio-confcommercio")

_COMMERCIO = "commercio-confcommercio"
_DAY = date(2026, 3, 2)


@pytest.mark.parametrize(
    ("kind", "rates", "own", "excluded", "base", "held"),
    [
        (SickDayKind.CARENZA, "0 1", None, False, None, True),
        (SickDayKind.CARENZA, "0 0", None, False, "70", False),
        (SickDayKind.INDEMNIFIED, "0.5 0.75", None, False, None, True),
        (SickDayKind.INDEMNIFIED, "0.5 0.5", None, False, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 0.5", None, False, "70", True),
        (SickDayKind.INDEMNIFIED, "0.5 0.75", "0.25", False, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 1", None, True, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 1", None, True, "70", True),
        (SickDayKind.BEYOND_COMPORTO, "0.5 0.5", None, False, None, False),
        (SickDayKind.BEYOND_COMPORTO, "0 0", None, False, "70", False),
        (SickDayKind.BEYOND_COMPORTO, "0.67 0.67", None, False, "70", True),
        (SickDayKind.FIXED_TERM_LIMIT, "0 0", None, False, "70", False),
    ],
)
def test_what_a_sick_day_holds(
    kind: SickDayKind,
    rates: str,
    own: str | None,
    excluded: bool,
    base: str | None,
    held: bool,
) -> None:
    """The employer pays a part of it, or INPS on a base."""
    inps, worker = (Decimal(rate) for rate in rates.split())
    segment = SickDaySegment(
        _DAY,
        _DAY,
        1,
        kind,
        inps,
        worker,
        ccnl_rate=None if own is None else Decimal(own),
    )
    stated = None if base is None else Decimal(base)

    assert _holds(segment, excluded=excluded, base=stated) is held


def test_the_waiting_days() -> None:
    """1,668.27 for a month of three unpaid waiting days."""
    text.test_the_unpaid_waiting_days_do_not_count_towards_the_minimum(_COMMERCIO)


@pytest.mark.parametrize(
    ("event", "minimum", "base"),
    [
        (text._LONG, "89.56", "1892.46"),
        (text._MATERNITY, "89.56", "1892.46"),
        (text._PATERNITY, "320.33", "1885.87"),
    ],
)
def test_the_days_without_commissions(event: object, minimum: str, base: str) -> None:
    """The days past the comporto and the five months, and the paternity."""
    text.test_the_days_paid_without_commissions_do_not_count(
        _COMMERCIO,
        event,  # type: ignore[arg-type]
        minimum,
        base,
    )


def test_the_injury() -> None:
    """INAIL alone from the 180th day."""
    text.test_the_injury_past_its_top_up_does_not_count(_COMMERCIO)


def test_a_leave_counts_from_its_stated_first_day() -> None:
    """The five months are over on 16 March 2026, whichever event the run has."""
    later = replace(
        text._MATERNITY,
        started_on=date(2026, 3, 1),
        first_day_of_leave=date(2025, 10, 16),
    )

    text.test_the_days_paid_without_commissions_do_not_count(
        _COMMERCIO, later, "89.56", "1892.46"
    )
