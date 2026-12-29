"""A period run with an illness INPS does not recognise: no INPS advance.

Metalmeccanico C3 operaio, 20-28 February 2026 of an episode from Friday
20 February (as ``test_handlers``): carenza 166.02, INPS 50% 249.03, the
employer's integration to the net pay 498.06 - 249.03 / 0.9051 = 222.92.
Without the recognition the employer advances no INPS share and pays the
carenza and its half, 249.03: no indemnity free of contributions to gross up.
Pubblici esercizi generalità, level 5, 9-20 March 2026: the
CCNL target equals the INPS 80%, so without the recognition only the
carenza is paid.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.results import PeriodResult

_ZERO = Decimal(0)


def _metal(
    recognized: bool | None, category: WorkerCategory | None = WorkerCategory.OPERAIO
) -> PeriodResult:
    episode = SicknessEpisode(
        "m", date(2026, 2, 20), date(2026, 3, 13), inps_recognized=recognized
    )
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=2),
            payment_date=date(2026, 2, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            seniority=new_hire(),
            opening_state=PeriodState.zero(),
            events=(episode,),
            category=category,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _fipe(recognized: bool | None) -> PeriodResult:
    episode = SicknessEpisode(
        "f", date(2026, 3, 9), date(2026, 3, 20), inps_recognized=recognized
    )
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="pubblici-esercizi-fipe-angem",
            level_code="5",
            seniority=new_hire(),
            opening_state=PeriodState.zero(),
            events=(episode,),
            category=WorkerCategory.IMPIEGATO,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _sick(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id.rsplit("_", 1)[1]: item.amount
        for item in result.pay_items
        if "_evt" in item.item_id
    }


def _decision(result: PeriodResult) -> CalculationDecision:
    (decision,) = (d for d in result.decisions if d.capability == "sickness")
    return decision


def _total(result: PeriodResult, kind: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if i.kind == kind), _ZERO)


@pytest.mark.parametrize("recognized", [True, None])
def test_a_recognised_or_unknown_illness_advances_the_inps_share(
    recognized: bool | None,
) -> None:
    """INPS 249.03 advanced, the employer tops up 222.92 over 166.02 carenza."""
    result = _metal(recognized)
    assert _sick(result) == {
        "abs": Decimal("664.08"),
        "inps": Decimal("249.03"),
        "intg": Decimal("222.92"),
        "crnz": Decimal("166.02"),
    }
    assert _decision(result).inputs["inps_recognized"] == str(recognized).lower()


def test_an_unrecognised_illness_advances_no_inps_share() -> None:
    """No INPS item; the carenza stays and the integration is the gross half."""
    result = _metal(False)
    sick = _sick(result)
    assert sick.get("inps", _ZERO) == _ZERO
    assert sick["intg"] == Decimal("249.03")
    assert sick["crnz"] == Decimal("166.02")
    assert sick["abs"] == Decimal("664.08")
    inputs = _decision(result).inputs
    assert inputs["inps_recognized"] == "false"
    assert inputs["inps_indemnity"] == Decimal("0.00")
    assert "segments" in inputs
    assert "inps=0" in str(inputs["segments"])
    assert "inps=0.5" not in str(inputs["segments"])


@pytest.mark.parametrize("recognized", [True, None])
def test_pubblici_esercizi_inps_share_needs_no_statement(
    recognized: bool | None,
) -> None:
    """Generalità: INPS 80% advanced, carenza from the employer."""
    result = _fipe(recognized)
    assert _total(result, "sickness_inps_item") > _ZERO
    assert _total(result, "sickness_item") == Decimal("178.14")


def test_pubblici_esercizi_without_recognition_pays_the_carenza_alone() -> None:
    """Art. 190: the 80% is INPS's; denied, the employer adds nothing to it."""
    result = _fipe(False)
    assert _total(result, "sickness_inps_item") == _ZERO
    assert _total(result, "sickness_item") == Decimal("178.14")
    assert "sickness_recognition_unknown" not in {i.code for i in result.issues}


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


@pytest.mark.parametrize("recognized", [True, None, False])
def test_the_inps_cover_stays_a_fact_of_a_denied_illness(
    recognized: bool | None,
) -> None:
    """C3 without a category: an unknown cover still sets the employer part."""
    result = _metal(recognized, None)
    assert "sickness_inps_cover_unknown" in _codes(result)


@pytest.mark.parametrize(
    ("category", "integration"),
    [(None, Decimal("498.06")), (WorkerCategory.OPERAIO, Decimal("249.03"))],
)
def test_a_denied_illness_pays_the_target_less_the_inps_band_due(
    category: WorkerCategory | None, integration: Decimal
) -> None:
    """Uncovered: the whole 100% (6/26 days); covered: 100% less the 50%."""
    sick = _sick(_metal(False, category))
    assert sick.get("inps", _ZERO) == _ZERO
    assert sick["intg"] == integration


def _cinema(recognized: bool | None) -> PeriodResult:
    episode = SicknessEpisode(
        "CIN", date(2026, 3, 2), date(2026, 3, 11), inps_recognized=recognized
    )
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="cinema-audiovisivi-industria",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            events=(episode,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


@pytest.mark.parametrize(
    ("recognized", "paid"), [(True, True), (None, True), (False, False)]
)
def test_the_contributions_stay_a_fact_of_a_denied_illness(
    recognized: bool | None, *, paid: bool
) -> None:
    """Spettacolo: the 40 daily contributions still set the employer part."""
    result = _cinema(recognized)
    assert "sickness_daily_contributions_unknown" in _codes(result)
    assert (_total(result, "sickness_inps_item") > _ZERO) is paid


def _edilizia(recognized: bool | None) -> dict[str, Decimal]:
    episode = SicknessEpisode(
        "E", date(2026, 3, 2), date(2026, 3, 8), inps_recognized=recognized
    )
    return _sick(
        calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(50)),
                period_id=PeriodId(year=2026, month=3),
                payment_date=date(2026, 3, 27),
                ccnl_id="edilizia-ance",
                level_code="1",
                seniority=new_hire(),
                opening_state=PeriodState.zero(),
                events=(episode,),
                category=WorkerCategory.OPERAIO,
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
    )


def test_edilizia_hourly_bands_need_the_inps_indemnity() -> None:
    """The ANCE day bands require INPS: denied, only the carenza is paid."""
    recognised, denied = _edilizia(True), _edilizia(False)
    assert recognised["intg"] > _ZERO
    assert recognised["inps"] > _ZERO
    assert denied.get("intg", _ZERO) == _ZERO
    assert denied.get("inps", _ZERO) == _ZERO
    assert denied["crnz"] == recognised["crnz"] > _ZERO
    assert _edilizia(None) == recognised
