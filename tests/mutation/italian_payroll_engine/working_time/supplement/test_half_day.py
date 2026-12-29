"""A band paid by the day, or by half of it for fewer hours (Chimica art. 21)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import NightShiftEvent
from italian_payroll_engine.working_time.supplement.models import SupplementBand
from tests.knowledge.italian_payroll_engine.chimica_cases import month


def _band() -> SupplementBand:
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = rules.time_supplements.supplement_bands
    return next(b for b in bands if b.code == "CHIM_DIRETTIVI_NOTTE")


def _changed(fields: dict[str, object]) -> dict[str, object]:
    return {**_band().model_dump(), **fields}


@pytest.mark.census("chimica-farmaceutica-federchimica")
@pytest.mark.parametrize(
    ("hours", "turns", "amount"),
    [("4", "1", "133.54"), ("3.99", "0.5", "66.77")],
)
def test_the_hours_choose_the_day_or_its_half(
    hours: str, turns: str, amount: str
) -> None:
    """A1, 3,338.48 / 25, from four hours."""
    event = NightShiftEvent(event_date=date(2026, 9, 10), hours=Decimal(hours))
    result = month(9, "A1", events=(event,), employment={"roles": frozenset()})
    (decision,) = (d for d in result.decisions if d.capability == "night_work")

    assert decision.inputs["hours"] == Decimal(turns)
    assert decision.amount == Decimal(amount)


@pytest.mark.parametrize(
    "fields",
    [{"shift_divisor": None}, {"per_shift": False}],
    ids=["no-divisor", "per-hour"],
)
def test_half_a_day_is_of_a_paid_day(fields: dict[str, object]) -> None:
    """Only a band paid by the turn, on a share of the month."""
    assert SupplementBand.model_validate(_changed({})) == _band()
    with pytest.raises(ValueError, match="CHIM_DIRETTIVI_NOTTE has half a day"):
        SupplementBand.model_validate(_changed(fields))
