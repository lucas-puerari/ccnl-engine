"""Direct checks of the season-end rate lookup."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.season_end.models import (
    SeasonEndBonus,
    SeasonEndRate,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from tests.mutation.italian_payroll_engine.compensation.allowance.hourly import (
    test_hourly as hourly_cases,
)


@pytest.mark.parametrize(
    ("level", "rate"), [("A", "5.68"), ("B", "5.68"), ("C", "7.25"), ("D", None)]
)
def test_first_applicable_rate_is_used(level: str, rate: str | None) -> None:
    """The lookup is exact, can select a later row and keeps row precedence."""
    bonus = SeasonEndBonus(
        rates=(
            SeasonEndRate(levels=("A", "B"), monthly=hourly_cases._series("5.68")),
            SeasonEndRate(levels=("B", "C"), monthly=hourly_cases._series("7.25")),
        ),
        day_divisor=Decimal(26),
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING, note="test"),
    )
    found = bonus.rate_of(level)
    if rate is None:
        assert found is None
    else:
        assert found is not None
        assert found.value_at(date(2026, 1, 1)) == Decimal(rate)
