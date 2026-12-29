"""Pubblici esercizi balneari: the 28% only for an illness INPS recognizes.

Art. 250 c. 3 of the text of 8 February 2018 (art. 266 c. 3 for the alberghi
diurni): "L'integrazione prevista alla lettera b) non è dovuta se l'INPS non
riconosce per qualsiasi motivo l'indennità a suo carico".  An episode from
Monday 9 to Friday 20 March 2026: three days of carenza at full pay, then
eight working days of INPS indemnity plus the 28%.  Level 5, 1,543.86 a
month over 26: carenza 3 x 59.379 = 178.14, the 28% 8 x 59.379 x 0.28 =
133.01.  Without recognition the carenza
stays, the 28% goes; an unknown recognition pays no 28% and is reported.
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
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_UNKNOWN = "sickness_recognition_unknown"


def _run(
    recognized: bool | None,
    subsector: str | None,
    inps_base: InpsSicknessBase | None = None,
) -> PeriodResult:
    episode = SicknessEpisode(
        "B",
        date(2026, 3, 9),
        date(2026, 3, 20),
        inps_recognized=recognized,
        inps_base=inps_base,
    )
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10), subsector=subsector),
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


def _total(result: PeriodResult, kind: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))


def _employer(result: PeriodResult) -> Decimal:
    return _total(result, "sickness_item")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize("subsector", ["stabilimenti_balneari", "alberghi_diurni"])
def test_the_share_needs_the_recognition(subsector: str) -> None:
    """Recognized: carenza and 28%; not recognized: the carenza alone."""
    recognized = _run(True, subsector)
    denied = _run(False, subsector)
    unknown = _run(None, subsector)

    assert _employer(recognized) == Decimal("178.14") + Decimal("133.01")
    assert _employer(denied) == Decimal("178.14")
    assert _employer(unknown) == _employer(denied)
    assert _UNKNOWN not in {i.code for i in recognized.issues}
    assert _UNKNOWN not in {i.code for i in denied.issues}
    assert _UNKNOWN in {i.code for i in unknown.issues}


def test_the_generalita_does_not_ask_for_the_recognition() -> None:
    """Without the 28% rule the recognition is not read."""
    assert _UNKNOWN not in {i.code for i in _run(None, None).issues}
    assert _employer(_run(None, None)) == _employer(_run(False, None))


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_share_makes_up_no_inps_shortfall() -> None:
    """Art. 250 c. 3: a lower INPS indemnity leaves the 28% of the pay whole."""
    full = _run(True, "stabilimenti_balneari")
    low = _run(
        True,
        "stabilimenti_balneari",
        InpsSicknessBase(theoretical_pay=Decimal(1000), recurring_annual=Decimal(0)),
    )
    assert _total(low, "sickness_inps_item") < _total(full, "sickness_inps_item")
    assert _employer(low) == _employer(full)
