"""The seasonal supplement of the Turismo (Federalberghi) CCNL.

Federalberghi copy of the 2010 text (sha256 efa7c43d517c), art. 209, PDF
p. 180 (campeggi: art. 260, p. 200):

- c. 1: "i contratti integrativi territoriali determinano le quote di
  maggiorazione della retribuzione per i lavoratori stagionali";
- c. 3: the same "al personale assunto nei periodi di stagione, da aziende ad
  apertura annuale site in località specificamente climatiche o balneari".

The CCNL prints no rate: the employer states the one of its agreement.  A
level 4 hired on 1 June 2026, 1695.69 a month, with 8%: 1695.69 x 0.08 =
135.6552, 135.66.  In the minor hotels 1688.98 x 0.08 = 135.1184, 135.12.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.compensation.seasonal.rules import SEASONAL_SUPPLEMENT
from ccnl_engine.compensation.seasonal.services import SEASONAL_RATE_UNKNOWN
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult

_HIRED = date(2026, 6, 1)
_SEASON = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL)
_PEAK = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE, peak_period=True)
_CLOSES = {"seasonal_business": "seasonal"}


def _june(
    contract: FixedTerm,
    options: dict[str, str],
    rate: str | None,
    ccnl_id: str = "turismo-federalberghi",
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 26),
            employment=Employment(
                ccnl_id=ccnl_id,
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


def _supplement(result: PeriodResult) -> list[Decimal]:
    return [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    ]


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("contract", "options", "rate", "expected"),
    [
        (_SEASON, _CLOSES, "0.08", ["135.66"]),
        (_SEASON, {}, "0.08", ["135.66"]),
        (_PEAK, {}, "0.08", ["135.66"]),
        (_SEASON, _CLOSES, "0", []),
    ],
    ids=["seasonal-business", "open-all-year", "peak", "no-agreement"],
)
def test_the_territorial_rate_raises_the_pay(
    contract: FixedTerm, options: dict[str, str], rate: str, expected: list[str]
) -> None:
    """The stated share of the month's pay; zero says no agreement sets one."""
    result = _june(contract, options, rate)

    assert _supplement(result) == [Decimal(e) for e in expected]
    assert SEASONAL_RATE_UNKNOWN not in {i.code for i in result.issues}


@pytest.mark.census("turismo-federalberghi")
def test_an_unstated_rate_blocks_a_seasonal_business() -> None:
    """C. 1 owes it, and only the territorial agreement says how much."""
    result = _june(_SEASON, _CLOSES, None)

    (issue,) = [i for i in result.issues if i.code == SEASONAL_RATE_UNKNOWN]
    assert (issue.fact, issue.blocks) == ("seasonal_rate", True)
    assert _supplement(result) == []


@pytest.mark.census("turismo-federalberghi")
def test_an_unstated_rate_is_a_notice_elsewhere() -> None:
    """C. 3 owes it in a seaside or climatic place, which the run cannot tell."""
    result = _june(_SEASON, {}, None)

    (issue,) = [i for i in result.issues if i.code == SEASONAL_RATE_UNKNOWN]
    assert not issue.blocks


def test_the_minor_hotels_owe_it_on_their_paga_base() -> None:
    """Art. 209 makes no exception for them: 8% of 1688.98."""
    result = _june(_SEASON, _CLOSES, "0.08", "turismo-federalberghi-alberghi-minori")

    assert _supplement(result) == [Decimal("135.12")]
