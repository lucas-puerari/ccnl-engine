"""The contractual week of a level and of the CCNL, by date."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.week.normal.models import NormalWeek

_DAY = date(2026, 3, 1)


def _week(ccnl_id: str) -> NormalWeek:
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    assert rules.time_supplements.normal_week is not None
    return rules.time_supplements.normal_week


@pytest.mark.parametrize(("level", "hours"), [("D4", 38), ("DS3", 36), (None, 36)])
def test_a_level_has_its_own_week_else_the_ccnl_s(
    level: str | None, hours: int
) -> None:
    """AIOP-ARIS art. 18: 38 hours for D4, 36 for DS3 and without a level."""
    assert _week("sanita-privata-aiop-aris").hours_at(level, _DAY) == hours


@pytest.mark.parametrize(
    ("day", "hours"), [(date(2026, 12, 10), None), (date(2026, 12, 11), 38)]
)
def test_no_week_before_the_text_sets_it(day: date, hours: int | None) -> None:
    """RSA AIOP: 38 hours with the divisor of 165, from 11 December 2026."""
    assert _week("rsa-aiop").hours_at("C", day) == hours


def test_a_week_of_no_hours_is_refused() -> None:
    """The week of a level is above zero."""
    data = _week("sanita-privata-aiop-aris").model_dump()
    with pytest.raises(ValidationError, match="greater than 0"):
        NormalWeek.model_validate({**data, "level_hours": {"D4": Decimal(0)}})
