"""Hand oracle for the fallback rates referred to in the health agreements."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("sanita-aran", "dirigenza-funzioni-locali-aran")


@pytest.mark.parametrize(
    ("agreement", "level", "roles", "amount"),
    [
        ("sanita-aran", "ASSISTENTI", {"bilingual_regional_c1"}, "350.00"),
        (
            "dirigenza-funzioni-locali-aran",
            "DIRIGENTE",
            {"pta", "bilingual_regional_b2"},
            "300.00",
        ),
        (
            "dirigenza-funzioni-locali-aran",
            "DIRIGENTE",
            {"ral", "bilingual_regional_b2"},
            "0.00",
        ),
        ("sanita-aran", "ASSISTENTI", set(), "0.00"),
        (
            "sanita-aran",
            "ASSISTENTI",
            {"bilingual_regional_b1", "bilingual_regional_a2"},
            "240.00",
        ),
        ("sanita-aran", "ASSISTENTI", {"bilingual_regional_a2"}, "200.00"),
        ("sanita-aran", "RICERCATORE_SANITARIO", {"bilingual_regional_b2"}, "0.00"),
        (
            "sanita-aran",
            "COLLABORATORE_RICERCA_SANITARIA",
            {"bilingual_regional_b2"},
            "0.00",
        ),
    ],
    ids=[
        "health",
        "pta",
        "outside-pta",
        "not-confirmed",
        "one-band-only",
        "a2",
        "researcher",
        "research-support",
    ],
)
def test_regional_allowance(
    agreement: str, level: str, roles: set[str], amount: str
) -> None:
    """The employer-certified fallback band is paid once, or not at all.

    The health research staff have none: their section of 21 February 2024
    excludes the whole Capo III of the indemnities but arts. 109 and 110
    (art. 19 c. 1 g, PDF p. 29), and the allowance is art. 112 of that Capo.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            ccnl_id=agreement,
            level_code=level,
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            opening_state=PeriodState.zero(),
            roles=frozenset(roles),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    paid = [
        i.amount
        for i in result.pay_items
        if str(getattr(i, "allowance_code", "")).startswith("BILINGUAL_")
    ]
    assert paid == ([Decimal(amount)] if Decimal(amount) else [])
