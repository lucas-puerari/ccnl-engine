"""The band of an engagement and the order of the seasonal bands."""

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
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.compensation.seasonal.rules import (
    SEASONAL_SUPPLEMENT,
)
from italian_payroll_engine.compensation.seasonal.services import SEASONAL_RATE_UNKNOWN
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_PERIOD = EmploymentPeriod(date(2026, 7, 1))


def _run(
    term: date | None,
    period: EmploymentPeriod | None = _PERIOD,
    *,
    contract: FixedTerm | Permanent | None = None,
    options: dict[str, str] | None = None,
    subsector: str | None = None,
    rate: str | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=contract or FixedTerm(renewals=0, term_ends_on=term),
                employment_period=period,
                seniority=SeniorityFact.since(
                    date(2026, 7, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                subsector=subsector,
                options={"seasonal_business": "seasonal"}
                if options is None
                else options,
                seasonal_rate=None if rate is None else Decimal(rate),
            ),
            facts=PeriodFacts(),
        )
    )


def test_the_supplement_is_an_allowance_of_the_month() -> None:
    """20% of the minimum of 1,692.69 for a one-month engagement."""
    result = _run(date(2026, 7, 31))

    (item,) = (
        i
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    )
    assert (SEASONAL_SUPPLEMENT, item.amount) == (
        "MAGGIORAZIONE_STAGIONALE",
        Decimal("338.54"),
    )


@pytest.mark.parametrize(
    ("term", "period"),
    [(None, _PERIOD), (date(2026, 7, 31), None)],
    ids=["no-term", "no-period"],
)
def test_the_engagement_must_be_stated(
    term: date | None, period: EmploymentPeriod | None
) -> None:
    """The band needs the hire and the agreed term."""
    with pytest.raises(MissingRequiredFactError) as raised:
        _run(term, period)

    assert str(raised.value) == (
        "the seasonal supplement of a fixed-term worker of a seasonal "
        "business is set by the length of the engagement: state "
        "Employment.employment_period and FixedTerm.term_ends_on"
    )
    assert raised.value.feature == "base_salary"
    assert raised.value.remediation == (
        "State the hire and the agreed term of the contract."
    )


@pytest.mark.parametrize(
    ("contract", "options"),
    [(Permanent(), None), (None, {})],
    ids=["permanent", "ordinary-business"],
)
def test_no_supplement_outside_a_seasonal_fixed_term(
    contract: Permanent | None, options: dict[str, str] | None
) -> None:
    """Art. 95 is for the fixed term of a seasonal business only."""
    result = _run(date(2026, 7, 31), contract=contract, options=options)

    codes = {getattr(i, "allowance_code", None) for i in result.pay_items}
    assert SEASONAL_SUPPLEMENT not in codes


@pytest.mark.parametrize(
    ("rate", "amount"),
    [("0.25", "423.17"), ("0.10", "338.54"), ("0", "338.54")],
    ids=["better", "lower", "none"],
)
def test_a_better_territorial_rate_replaces_the_band(rate: str, amount: str) -> None:
    """Art. 95 keeps the better provincial terms: 25% of 1,692.69 over 20%."""
    result = _run(date(2026, 7, 31), rate=rate)

    paid = [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    ]
    assert paid == [Decimal(amount)]
    assert SEASONAL_RATE_UNKNOWN not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("subsector", "rate", "paid"),
    [
        (None, None, True),
        ("alberghi_diurni", None, True),
        ("stabilimenti_balneari", None, False),
        ("stabilimenti_balneari", "0.25", False),
        ("stabilimenti_balneari_terza_quarta_categoria", None, False),
    ],
)
def test_the_supplement_leaves_out_the_excluded_subsectors(
    subsector: str | None, rate: str | None, *, paid: bool
) -> None:
    """Art. 240 c. 3 leaves art. 95 out for the balneari, a stated rate too."""
    result = _run(date(2026, 7, 31), subsector=subsector, rate=rate)

    codes = {getattr(i, "allowance_code", None) for i in result.pay_items}
    assert (SEASONAL_SUPPLEMENT in codes) is paid
