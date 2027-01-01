"""Who the CCNL Turismo owes the seasonal supplement, and what a run says."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.compensation.seasonal.services import seasonal_rate_issue
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, NaspiExclusion
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize("rate", ["-0.01", "1.01"])
def test_the_rate_is_a_share(rate: str) -> None:
    """From 0 to 1, both included."""
    with pytest.raises(InvalidInputError, match=r"EmployerProfile\.seasonal_rate"):
        EmployerProfile(headcount=Headcount(20), seasonal_rate=Decimal(rate))
    for edge in ("0", "1"):
        profile = EmployerProfile(headcount=Headcount(20), seasonal_rate=Decimal(edge))
        assert profile.seasonal_rate == Decimal(edge)


@pytest.mark.parametrize(
    ("business", "rate", "blocks", "words", "exclusion"),
    [
        ("seasonal", None, True, "a seasonal business", NaspiExclusion.SEASONAL),
        ("seasonal", None, True, "a seasonal business", NaspiExclusion.NONE),
        (
            "ordinary",
            None,
            False,
            "a seaside or climatic place",
            NaspiExclusion.SEASONAL,
        ),
        ("seasonal", Decimal(0), False, "", NaspiExclusion.SEASONAL),
    ],
)
def test_a_missing_territorial_rate_blocks_only_a_known_seasonal_business(
    business: str,
    rate: Decimal | None,
    exclusion: NaspiExclusion,
    *,
    blocks: bool,
    words: str,
) -> None:
    """Turismo art. 209: ordinary hotels outside resorts may not owe a supplement."""
    request = PeriodCalculationRequest(
        ccnl_id="turismo-federalberghi",
        level_code="4",
        period_id=PeriodId(2026, 6),
        payment_date=date(2026, 6, 26),
        employer=EmployerProfile(
            headcount=Headcount(20),
            options={"seasonal_business": business},
            seasonal_rate=rate,
        ),
        contract_type=FixedTerm(naspi_exclusion=exclusion),
        employment_period=EmploymentPeriod(date(2026, 6, 1)),
    )
    issue = seasonal_rate_issue(
        build_context(request, bundled_repository(), bundled_policies())
    )
    if rate is not None:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "seasonal_rate_unknown"
    assert issue.capability == "base_salary"
    assert issue.fact == "seasonal_rate"
    assert issue.blocks is blocks
    assert issue.status is (
        CalculationStatus.INCOMPLETE if blocks else CalculationStatus.PROVISIONAL
    )
    assert words in issue.message
    assert issue.message.startswith(
        f"the CCNL owes the staff hired for the season in {words} a supplement "
    )
    assert "state EmployerProfile.seasonal_rate" in issue.message


@pytest.mark.parametrize("subsector", ["pubblici_esercizi", "stabilimenti_balneari"])
def test_no_territorial_rate_requested_for_a_banded_or_excluded_subsector(
    subsector: str,
) -> None:
    """Industry art. 254 sets the restaurant bands and excludes beach facilities."""
    request = PeriodCalculationRequest(
        ccnl_id="industria-turistica-federturismo",
        level_code="D1",
        period_id=PeriodId(2026, 6),
        payment_date=date(2026, 6, 26),
        employer=EmployerProfile(
            headcount=Headcount(20),
            options={"seasonal_business": "seasonal"},
            subsector=subsector,
        ),
        contract_type=FixedTerm(
            naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=date(2026, 6, 30)
        ),
        employment_period=EmploymentPeriod(date(2026, 6, 1)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assert seasonal_rate_issue(ctx) is None
