"""The INAIL rate of the position decides whether the employer cost is complete.

The ordinary month of the Metalmeccanico Federmeccanica validation packet
(C3 impiegato, March 2026, the tax year opened with zero balances) in
``operational`` mode, with the INAIL rate stated, ruled out, or missing.
The base of the premium is the gross of the run, 2,158.26: at 9.5 per mille
the premium is 20.50, the whole difference between the two employer costs.
A missing rate blocks the employer cost only: the net pay stays payable.
No bundled CCNL is verified until it is complete, so the repository reads
Federmeccanica as verified: the readiness blocker would hide the INAIL one.
"""

from __future__ import annotations

import json
from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import CompetenceYearPlan, PayrollEngine
from italian_payroll_engine.inputs import InailCoverage, InpsBaseYtd, OpeningBalances
from italian_payroll_engine.interchange.result.serializers import result_to_json
from italian_payroll_engine.results import BlockerCode, ResultTotal
from tests.integration.italian_payroll_engine.catalog.builders import PromotedRepository
from tests.knowledge.italian_payroll_engine.period.services.test_observed_replay import (  # noqa: E501
    _request,
)
from tests.knowledge.italian_payroll_engine.period.validation_packet.runner import (
    FOLDER,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_ENGINE = PayrollEngine(
    repository=PromotedRepository("metalmeccanico-federmeccanica"), mode="operational"
)
_PACKET = FOLDER / "metalmeccanico-federmeccanica_ordinary_month.json"
_WITHOUT_PREMIUM = Decimal("2948.76")
_WITH_PREMIUM = Decimal("2969.26")


def _ordinary_month(rate: Decimal | InailCoverage | None) -> PeriodResult:
    inputs = json.loads(_PACKET.read_text(encoding="utf-8"))["inputs"]
    facts = {k: v for k, v in inputs.items() if k not in {"scenario", "opening"}}
    request = _request(facts)
    year = request.run.year
    opening = _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=year,
            inps_bases=(InpsBaseYtd(year, Decimal(0), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
        )
    )
    result = _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=year,
            employment=request.employment,
            employer=replace(request.employer, inail_rate=rate),
            prior_year=request.prior_year,
            current_year=request.current_year,
            periods={request.run.run_id: request.facts},
            opening_state=opening,
            default_facts=replace(request.facts, events=()),
        )
    )
    return next(r for r in result.period_results if r.run == request.run)


def _derived(result: PeriodResult) -> dict[str, Any]:
    derived: dict[str, Any] = json.loads(result_to_json(result))["derived"]
    return derived


def _inail_decisions(result: PeriodResult) -> list[tuple[str, Decimal | None]]:
    return [
        (d.reason_code, d.amount) for d in result.decisions if d.capability == "inail"
    ]


def _premium_entries(result: PeriodResult) -> list[Decimal]:
    return [e.amount for e in result.ledger_entries if e.entry_id.startswith("inail_")]


def test_a_stated_rate_completes_the_employer_cost() -> None:
    """9.5 per mille of 2,158.26 is 20.50, in the cost, and the run is payable."""
    result = _ordinary_month(Decimal("9.5"))

    assert result.period_employer_cost == _WITH_PREMIUM
    assert _inail_decisions(result) == [("inail_premium_accrued", Decimal("20.50"))]
    assert _premium_entries(result) == [Decimal("20.50")]
    assert result.blockers == ()
    assert result.is_payable
    assert result.is_net_pay_payable
    assert result.is_employer_cost_complete
    derived = _derived(result)
    assert derived["is_payable"] is True
    assert derived["is_employer_cost_complete"] is True
    assert derived["blockers"] == {"$tuple": []}


def test_not_applicable_completes_the_employer_cost_without_a_premium() -> None:
    """A position the employer rules out accrues nothing and blocks nothing."""
    result = _ordinary_month(InailCoverage.NOT_APPLICABLE)

    assert result.period_employer_cost == _WITHOUT_PREMIUM
    assert _inail_decisions(result) == [("inail_not_applicable", None)]
    assert _premium_entries(result) == []
    assert result.blockers == ()
    assert result.is_payable
    assert result.is_employer_cost_complete
    assert [g for g in result.capability_report.gaps if g.feature == "inail"] == []
    assert _derived(result)["is_employer_cost_complete"] is True


def test_a_missing_rate_blocks_the_employer_cost_only() -> None:
    """The cost leaves the premium out and says so; the net pay is payable."""
    result = _ordinary_month(None)

    assert result.period_employer_cost == _WITHOUT_PREMIUM
    assert _inail_decisions(result) == []
    assert _premium_entries(result) == []
    (blocker,) = result.blockers
    assert (blocker.code, blocker.feature, blocker.detail) == (
        BlockerCode.MISSING_FACT,
        "inail",
        "inail_rate",
    )
    assert blocker.totals == frozenset({ResultTotal.EMPLOYER_COST})
    assert blocker.remediation == "supply EmployerProfile.inail_rate in the request"
    (issue,) = (i for i in result.issues if i.capability == "inail")
    assert (issue.code, issue.fact) == ("inail_rate_unknown", "inail_rate")
    assert not result.is_payable
    assert result.is_net_pay_payable
    assert not result.is_employer_cost_complete
    derived = _derived(result)
    assert derived["is_payable"] is False
    assert derived["is_net_pay_payable"] is True
    assert derived["is_employer_cost_complete"] is False
    (encoded,) = derived["blockers"]["$tuple"]
    assert encoded["fields"]["detail"] == "inail_rate"
    assert encoded["fields"]["totals"] == {
        "$set": [{"$enum": "ResultTotal", "value": "employer_cost"}]
    }


@pytest.mark.parametrize(
    ("rate", "cost"),
    [
        (None, _WITHOUT_PREMIUM),
        (InailCoverage.NOT_APPLICABLE, _WITHOUT_PREMIUM),
        (Decimal("9.5"), _WITH_PREMIUM),
    ],
)
def test_the_net_pay_does_not_depend_on_the_inail_rate(
    rate: Decimal | InailCoverage | None, cost: Decimal
) -> None:
    """The premium is an employer cost: the net pay is the same in each case."""
    result = _ordinary_month(rate)
    reference = _ordinary_month(Decimal("9.5"))

    assert result.period_employer_cost == cost
    assert result.period_net == reference.period_net
