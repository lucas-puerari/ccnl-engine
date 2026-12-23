"""The fixed terms too short for the contractual contribution (Prevedi)."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pytest

from ccnl_engine.fund.contractual.policies import short_fixed_term
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
)


@pytest.mark.parametrize(
    ("ended", "short"),
    [(date(2026, 3, 31), True), (date(2026, 4, 1), False), (None, False)],
    ids=["three-months", "a-day-more", "no-end"],
)
def test_more_than_three_months_are_needed(ended: date | None, *, short: bool) -> None:
    """'Superiore a tre mesi': 1 January to 31 March is three months."""
    spec = SimpleNamespace(minimum_fixed_term_months=3)
    request = SimpleNamespace(
        contract_type=FixedTerm(renewals=0),
        employment_period=EmploymentPeriod(date(2026, 1, 1), ended),
        pension_fund=NoPensionFund(),
    )
    ctx = SimpleNamespace(request=request)

    assert short_fixed_term(spec, ctx) is short  # type: ignore[arg-type]
