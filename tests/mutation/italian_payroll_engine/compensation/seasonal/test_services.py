"""Who the CCNL Turismo owes the seasonal supplement, and what a run says."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.compensation.seasonal.rules import SEASONAL_SUPPLEMENT
from italian_payroll_engine.compensation.seasonal.services import SEASONAL_RATE_UNKNOWN
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)
_CLOSES = {"seasonal_business": "seasonal"}
_WHO = {True: "a seasonal business", False: "a seaside or climatic place"}


def _run(
    contract: FixedTerm | Permanent,
    options: dict[str, str],
    rate: str | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 26) if run is None else date(2026, 12, 18),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                options=options,
                seasonal_rate=None if rate is None else Decimal(rate),
            ),
        )
    )


def _term(
    exclusion: NaspiExclusion | None = None, *, peak: bool | None = None
) -> FixedTerm:
    return FixedTerm(renewals=0, naspi_exclusion=exclusion, peak_period=peak)


@pytest.mark.parametrize(
    ("contract", "options", "blocks"),
    [
        (_term(NaspiExclusion.SEASONAL), _CLOSES, True),
        (_term(NaspiExclusion.SEASONAL), {}, False),
        (_term(NaspiExclusion.NONE, peak=True), {}, False),
        (_term(NaspiExclusion.NONE), _CLOSES, True),
        (_term(), _CLOSES, True),
        (_term(), {}, None),
        (_term(NaspiExclusion.NONE), {}, None),
        (_term(NaspiExclusion.REPLACEMENT), _CLOSES, None),
        (_term(NaspiExclusion.SHORT_SERVICE), _CLOSES, None),
        (Permanent(), _CLOSES, None),
    ],
    ids=[
        "seasonal",
        "seasonal-open-all-year",
        "peak",
        "fixed-term",
        "reason-not-stated",
        "ordinary-business",
        "ordinary-fixed-term",
        "replacement",
        "short-service",
        "permanent",
    ],
)
def test_who_is_hired_for_the_season(
    contract: FixedTerm | Permanent, options: dict[str, str], blocks: bool | None
) -> None:
    """The issue names the missing rate, and a stated one is paid to the same."""
    unstated, stated = _run(contract, options), _run(contract, options, "0.08")

    issues = [i for i in unstated.issues if i.code == SEASONAL_RATE_UNKNOWN]
    paid = [
        i.amount
        for i in stated.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    ]
    if blocks is None:
        assert (issues, paid) == ([], [])
        return
    (issue,) = issues
    assert paid == [Decimal("135.66")]
    assert (issue.fact, issue.blocks, issue.capability, issue.status) == (
        "seasonal_rate",
        blocks,
        "base_salary",
        CalculationStatus.INCOMPLETE if blocks else CalculationStatus.PROVISIONAL,
    )
    assert issue.message == (
        f"the CCNL owes the staff hired for the season in {_WHO[blocks]} a "
        "supplement whose rate the territorial agreement sets: the amounts "
        "shown leave it out; state EmployerProfile.seasonal_rate, zero when "
        "no agreement sets one or its amount is stated as a second-level element"
    )


@pytest.mark.parametrize("rate", ["-0.01", "1.01"])
def test_the_rate_is_a_share(rate: str) -> None:
    """From 0 to 1, both included."""
    with pytest.raises(InvalidInputError, match=r"EmployerProfile\.seasonal_rate"):
        EmployerProfile(headcount=Headcount(20), seasonal_rate=Decimal(rate))
    for edge in ("0", "1"):
        profile = EmployerProfile(headcount=Headcount(20), seasonal_rate=Decimal(edge))
        assert profile.seasonal_rate == Decimal(edge)


def test_the_extra_month_is_raised_too() -> None:
    """The supplement is an element of the pay: 8% more of thirteenth."""
    contract, run = _term(NaspiExclusion.SEASONAL), PayrollRun.thirteenth(2026, 12)
    plain = _run(contract, _CLOSES, "0", run)
    raised = _run(contract, _CLOSES, "0.08", run)

    ratio = raised.period_gross / plain.period_gross
    assert abs(ratio - Decimal("1.08")) < Decimal("0.0001")
