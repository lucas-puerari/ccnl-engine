"""A band paid by the day, or by half of it for fewer hours (Chimica art. 21)."""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.supplement.models import SupplementBand


def _band() -> SupplementBand:
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = rules.time_supplements.supplement_bands
    return next(b for b in bands if b.code == "CHIM_DIRETTIVI_NOTTE")


def _changed(fields: dict[str, object]) -> dict[str, object]:
    return {**_band().model_dump(), **fields}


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
