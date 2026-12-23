"""The bands of the fine for an unjustified absence and its days."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.events import DisciplinaryFineEvent
from ccnl_engine.personal_withholding.fine.absence.models import (
    AbsenceFineBand,
    AbsenceFineCap,
)
from ccnl_engine.personal_withholding.fine.absence.rules import absence_cap
from ccnl_engine.personal_withholding.fine.rules import ccnl_cap, past_the_bands
from ccnl_engine.working_time.hourly.policies import HourlyTerms

_SHARE = Decimal("0.05")


def _clause() -> AbsenceFineCap:
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.absence_fine_cap is not None
    return work.absence_fine_cap


@pytest.mark.parametrize("second", [2, 3])
def test_the_bands_go_by_growing_days(second: int) -> None:
    """A band as long as the one before, or shorter, would never be read."""
    bands = (
        AbsenceFineBand(days_to=3, share=_SHARE),
        AbsenceFineBand(days_to=second, share=_SHARE),
    )
    with pytest.raises(ValidationError, match="must go by growing days"):
        AbsenceFineCap(bands=bands, provenance=_clause().provenance)


@pytest.mark.parametrize(
    ("days", "share"),
    [(1, "0.05"), (3, "0.15"), (4, "0.40"), (5, "0.50"), (6, None)],
)
def test_the_share_of_a_day_grows_with_the_days(days: int, share: str | None) -> None:
    """5% of each of three days, 10% of each of five, nothing past them."""
    cap = absence_cap(_clause(), "4", days)
    assert (None if cap is None else cap.daily_share) == (
        None if share is None else Decimal(share)
    )
    if cap is not None:
        assert (cap.levels, cap.unjustified_absence) == (("4",), True)
        assert cap.provenance == _clause().provenance


@pytest.mark.parametrize("days", [0, 367])
def test_the_days_are_those_of_a_year(days: int) -> None:
    """From one day to a year."""
    with pytest.raises(InvalidInputError) as raised:
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal(5), True, days)
    assert raised.value.field == "DisciplinaryFineEvent.absence_days"


def test_the_clause_needs_a_level() -> None:
    """Six days pass the bands of a level; without one there is no cap to pass."""
    ccnl = load_ccnl("turismo-federalberghi")
    fine = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(5), True, 6)

    assert past_the_bands(fine, HourlyTerms(ccnl=ccnl, level_code="4"))
    assert not past_the_bands(fine, HourlyTerms(ccnl=ccnl))
    assert ccnl_cap(fine, HourlyTerms(ccnl=ccnl)) is None
