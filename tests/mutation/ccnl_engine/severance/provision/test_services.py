"""Fondo Tesoreria destination of the TFR, through the period calculation.

L. 296/2006 art. 1 c. 756 (Normattiva, text in force from 12-8-2026) has
the employers it names pay the TFR not destined to a pension fund to the
Fondo of c. 755, net of the L. 297/1982 contribution; DM 30 gennaio 2007
art. 1 c. 5 excludes domestic employers and INPS circ. 70/2007 par. 2
lett. a the public administrations of D.Lgs. 165/2001.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.fact.hours.inputs import ContributableHours
from ccnl_engine.employment.fact.inputs import (
    WeeklyHours,
)
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.limitation.types import ResultTotal
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.severance.relief.services import (
    GUARANTEE_FUND_COMPONENT,
    RELIEF_COMPONENT,
)
from tests.knowledge.ccnl_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationDecision
    from ccnl_engine.period.results import PeriodResult

_DOMESTIC: dict[str, object] = {
    "ccnl_id": "lavoro-domestico-convivente",
    "level_code": "A",
    "weekly_hours": WeeklyHours(Decimal(40)),
    "contributable_hours": ContributableHours(Decimal(173)),
}
_PUBLIC: dict[str, object] = {
    "ccnl_id": "dirigenza-funzioni-centrali-aran",
    "level_code": "SECONDA_FASCIA",
}
_HOME_WORKER: dict[str, object] = {
    "ccnl_id": "comunicazione-artigianato-confartigianato",
    "level_code": "4",
    "roles": frozenset({"lavorante_a_domicilio"}),
}
_METALMECCANICO: dict[str, object] = {
    "ccnl_id": "metalmeccanico-federmeccanica",
    "level_code": "C3",
}


def _run(contract: dict[str, object], **kwargs: object) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employer=EmployerProfile(headcount=Headcount(60)),
            seniority=new_hire(),
            **contract,  # type: ignore[arg-type]
            **kwargs,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _tfr(result: PeriodResult) -> CalculationDecision:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision


def _codes(result: PeriodResult) -> set[str]:
    return {issue.code for issue in result.issues}


def test_treasury_fund_takes_the_quota_net_of_the_deduction() -> None:
    """The same amount as in the company, posted to the Fondo account.

    The employer cost falls by the compensations of the TFR conferred
    (D.Lgs. 252/2005 art. 10): the Fondo di garanzia 0.20% and the 0.28
    points of D.L. 203/2005 art. 8, on the INPS base.
    """
    company = _run(_METALMECCANICO, tfr_treasury_fund=False)
    treasury = _run(_METALMECCANICO, tfr_treasury_fund=True)
    decision = _tfr(treasury)
    assert decision.inputs["treasury_fund"] == "true"
    assert decision.inputs["account"] == AccountKind.TFR_TREASURY_FUND.value
    assert decision.amount == _tfr(company).amount
    posted = [e for e in treasury.ledger_entries if e.account.value.startswith("tfr")]
    assert [(e.account, e.amount) for e in posted] == [
        (AccountKind.TFR_TREASURY_FUND, decision.amount)
    ]
    credit = {
        c.name: c.amount
        for c in treasury.contribution_breakdown.components
        if c.amount < 0
    }
    base = next(
        c.base
        for c in treasury.contribution_breakdown.components
        if c.name == "non_ivs_employer"
    )
    assert credit == {
        GUARANTEE_FUND_COMPONENT: -money(base * Decimal("0.0020")),
        RELIEF_COMPONENT: -money(base * Decimal("0.0028")),
    }
    assert treasury.period_employer_cost == (
        company.period_employer_cost + sum(credit.values())
    )


def test_unknown_destination_posts_to_the_company_with_a_missing_fact() -> None:
    """Not stated: the TFR stays in the company account, with a blocker.

    Only the cost of the employer depends on it, never the net pay.
    """
    result = _run(_METALMECCANICO)
    assert _tfr(result).inputs["treasury_fund"] == "unknown"
    assert _tfr(result).inputs["account"] == AccountKind.TFR_ACCRUAL.value
    assert "tfr_treasury_fund_unknown" in _codes(result)
    (blocker,) = (b for b in result.blockers if b.detail == "tfr_treasury_fund")
    assert blocker.code.value == "missing_fact"
    assert blocker.totals == {ResultTotal.EMPLOYER_COST}


@pytest.mark.parametrize("contract", [_DOMESTIC, _PUBLIC])
def test_excluded_sector_needs_no_fact(contract: dict[str, object]) -> None:
    """Domestic work and public administrations never pay the Fondo."""
    result = _run(contract)
    assert _tfr(result).inputs["treasury_fund"] == "false"
    assert "tfr_treasury_fund_unknown" not in _codes(result)


@pytest.mark.parametrize("contract", [_DOMESTIC, _PUBLIC])
def test_excluded_sector_rejects_the_fondo(contract: dict[str, object]) -> None:
    """Routing the TFR of an excluded sector to the Fondo is an input error."""
    with pytest.raises(InvalidInputError, match="Fondo Tesoreria") as raised:
        _run(contract, tfr_treasury_fund=True)
    assert raised.value.field == "Employment.tfr_treasury_fund"
    assert raised.value.feature == "tfr"


@pytest.mark.parametrize(
    ("contract", "whom", "why"),
    [
        (
            _DOMESTIC,
            "the lavoro-domestico sector",
            "domestic employers and public administrations are excluded",
        ),
        (
            _PUBLIC,
            "the pubblica-amministrazione sector",
            "domestic employers and public administrations are excluded",
        ),
        (_HOME_WORKER, "home workers", "the UniEmens document excludes them"),
    ],
    ids=["domestic", "public", "home-worker"],
)
def test_the_error_says_whom_the_fondo_does_not_cover(
    contract: dict[str, object], whom: str, why: str
) -> None:
    """The worker or the sector, and the reason of each."""
    with pytest.raises(InvalidInputError) as raised:
        _run(contract, tfr_treasury_fund=True)
    assert str(raised.value) == (
        "Employment.tfr_treasury_fund is True, but the Fondo Tesoreria "
        f"(L. 296/2006 art. 1 c. 756) does not cover {whom}: {why}"
    )
