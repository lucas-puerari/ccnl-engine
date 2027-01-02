"""The full-time week of a worker by the hire day and the sub-sector."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest
from pydantic import ValidationError

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.week.default.models import DefaultWeek

_DAY = date(2011, 12, 22)
_LATER = {"hired_after": _DAY, "later_hire_hours": Decimal(40)}


def _week(**fields: Any) -> DefaultWeek:  # noqa: ANN401
    return DefaultWeek(
        hours=Decimal(38),
        provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
        **fields,
    )


@pytest.mark.parametrize(
    ("hired_on", "hours"), [(_DAY, 38), (date(2011, 12, 23), 40), (None, 38)]
)
def test_the_hire_day_sets_the_week(hired_on: date | None, hours: int) -> None:
    """A hire on the last day keeps the week of the CCNL, as an unknown one."""
    assert _week(**_LATER).hours_for(hired_on, None) == hours


def test_one_week_whatever_the_hire() -> None:
    """Without a later week the hire day changes nothing."""
    assert _week().hours_for(date(2026, 1, 1), "other") == 38


@pytest.mark.parametrize("hired_on", [None, _DAY, date(2020, 1, 1)])
def test_a_sub_sector_has_its_own_week(hired_on: date | None) -> None:
    """Whatever the hire day, and only for the sub-sector named."""
    week = _week(subsector_hours={"small": Decimal(42)}, **_LATER)

    assert week.hours_for(hired_on, "small") == 42
    assert week.hours_for(_DAY, "other") == 38


@pytest.mark.parametrize("field", list(_LATER))
def test_the_later_week_and_its_day_go_together(field: str) -> None:
    """One without the other says nothing."""
    with pytest.raises(
        ValidationError, match="hired_after and later_hire_hours are stated together"
    ):
        _week(**{field: _LATER[field]})
