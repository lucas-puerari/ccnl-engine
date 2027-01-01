"""The clauses on a part month need the hourly quota they replace."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_the_hours_not_worked_need_an_hourly_quota() -> None:
    """Chimica deducts by the hour; the same clause by days is refused."""
    work = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert work is not None
    assert work.absence_rules is not None
    stated = work.absence_rules.model_dump()
    assert stated["part_month_less_hours"] is True

    with pytest.raises(ValidationError, match="needs the by_hourly method"):
        type(work.absence_rules).model_validate({
            **stated,
            "daily_divisor_method": "by_26",
            "daily_hours": None,
        })


@pytest.mark.parametrize(
    "change",
    [
        {"daily_divisor_method": "by_26", "daily_hours": None},
        {"part_month_less_hours": True},
    ],
)
def test_the_thirtieths_replace_only_the_hours_worked(
    change: dict[str, object],
) -> None:
    """ABI pays a part month by thirtieths; no second rule can price it."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.absence_rules is not None
    stated = work.absence_rules.model_dump()
    assert stated["part_month_thirtieths"] is not None

    with pytest.raises(ValidationError, match="excludes part_month_less_hours"):
        type(work.absence_rules).model_validate({**stated, **change})
