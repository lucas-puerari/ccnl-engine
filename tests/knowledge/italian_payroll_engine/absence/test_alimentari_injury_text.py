"""Alimentari art. 48, PDF p. 114: the work injury of an operaio.

"l'azienda corrisponderà all'operaio non in prova, dal primo giorno di
assenza dal lavoro e fino alla cessazione della indennità di invalidità
temporanea erogata dal predetto istituto assicuratore, una integrazione di
tale indennità in modo da raggiungere il 100 per cento della retribuzione
normale netta."

Level 3 operaio, March 2026, monthly 2184.22 (minimo, contingenza, E.D.R.,
I.A.R.), hourly 2184.22 / 173 = 12.6256; injured on Tuesday 10 March (paid
in full), absent to 31 March, five days of eight hours:
- deduction: 15 working days from 11 March, 120 hours = 1515.06;
- the three days after the injury (11-13 March), 24 hours at 100% = 303.01;
- INAIL from 14 March, 18 days at 60% of 2184.22 / 173 x 40 / 6,
  including x 14 / 12 for the 13th and 14th = 1060.55;
- integration of the INAIL days: 96 hours = 1212.05 less the INAIL share,
  free of contributions, grossed up at the worker's 9.49%: 1060.55 / 0.9051
  = 1171.75; 1212.05 - 1171.75 = 40.30, so that the net reaches 100%.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.census("alimentari-federalimentare")
def test_the_injury_reaches_the_whole_net_pay() -> None:
    """Deduction, the first three days in full, INAIL and the net top-up."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), subsector="carni"),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="alimentari-federalimentare",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            events=(WorkInjuryEvent(date(2026, 3, 10), date(2026, 3, 31)),),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]

    assert {
        k: decision.inputs[k]
        for k in ("deduction", "carenza", "indemnity", "integration")
    } == {
        "deduction": Decimal("1515.06"),
        "carenza": Decimal("303.01"),
        "indemnity": Decimal("1060.55"),
        "integration": Decimal("40.30"),
    }
