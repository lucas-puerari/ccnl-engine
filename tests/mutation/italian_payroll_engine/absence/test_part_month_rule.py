"""The hours not worked are taken off a part month only by the hour."""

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
