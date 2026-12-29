"""Compensations of the TFR conferred, through the period calculation.

D.Lgs. 252/2005 art. 10 and D.L. 203/2005 art. 8: the employer of a worker
whose TFR goes to a pension fund or to the Fondo Tesoreria is exempted from
the Fondo di garanzia contribution and from 0.28 points of the social
contributions (INPS circ. 70/2007 par. 6, circ. 4/2008).  An apprentice
takes the relief only: the apprentice rate holds no Fondo di garanzia share
(INPS circ. 108/2018 par. 3.2).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.severance.relief.services import (
    GUARANTEE_FUND_COMPONENT,
    RELIEF_COMPONENT,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_METALMECCANICO = "metalmeccanico-federmeccanica"
_APPRENTICE = Apprentice(months_elapsed=6, track="professionalizzante_36")


def _run(
    ccnl: str = _METALMECCANICO, level: str = "C3", **kwargs: object
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl,
            level_code=level,
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            **kwargs,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _credits(result: PeriodResult) -> dict[str, Decimal]:
    return {
        c.name: c.amount
        for c in result.contribution_breakdown.components
        if c.name in {GUARANTEE_FUND_COMPONENT, RELIEF_COMPONENT}
    }


def test_tfr_to_the_treasury_fund_takes_both_compensations() -> None:
    """A worker of industria: Fondo di garanzia 0.20% and 0.28 points."""
    result = _run(tfr_treasury_fund=True)
    found = _credits(result)
    assert set(found) == {GUARANTEE_FUND_COMPONENT, RELIEF_COMPONENT}
    assert all(amount < 0 for amount in found.values())


def test_dirigente_industriale_is_exempted_from_its_0_40_rate() -> None:
    """The Fondo di garanzia of a dirigente industriale is 0.40%."""
    result = _run(tfr_treasury_fund=True, category=WorkerCategory.DIRIGENTE)
    base = next(
        c.base
        for c in result.contribution_breakdown.components
        if c.name == GUARANTEE_FUND_COMPONENT
    )
    fund = _credits(result)[GUARANTEE_FUND_COMPONENT]
    assert fund == -(base * Decimal("0.0040")).quantize(Decimal("0.01"))


def test_apprentice_takes_the_relief_only() -> None:
    """The apprentice rate holds no Fondo di garanzia share to exempt."""
    result = _run(contract_type=_APPRENTICE, tfr_treasury_fund=True)
    assert set(_credits(result)) == {RELIEF_COMPONENT}


def test_apprentice_in_a_pension_fund_takes_the_relief_only() -> None:
    """The TFR paid to the pension fund is conferred as well."""
    enrolment = PensionFundEnrolment("COMETA", Decimal("0.012"), tfr_to_fund=True)
    result = _run(contract_type=_APPRENTICE, pension_fund=enrolment)
    assert set(_credits(result)) == {RELIEF_COMPONENT}


def test_apprentice_keeping_the_tfr_takes_no_compensation() -> None:
    """TFR in the company: no exemption, no limitation."""
    result = _run(contract_type=_APPRENTICE, tfr_treasury_fund=False)
    assert _credits(result) == {}


def test_agricoltura_has_no_compensation_rule() -> None:
    """Its rates by contract are not modelled: no exemption, no limitation."""
    result = _run(
        "operai-agricoli-florovivaisti",
        "Area1",
        contract_type=Apprentice(months_elapsed=6),
        tfr_treasury_fund=True,
    )
    assert _credits(result) == {}
