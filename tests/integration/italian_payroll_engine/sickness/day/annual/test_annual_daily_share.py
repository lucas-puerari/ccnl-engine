"""A hypothetical EUR 80 reference wage gives EUR 20 per eligible day.

A recognized five-day illness receives EUR 60 on waiting days 1-3 and
EUR 40 on days 4-5, on top of (not instead of) the statutory indemnity.
After 89 prior paid days the same five-day illness receives only EUR 20.
These synthetic wages illustrate Art. 62; no provincial wage is asserted.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_START = date(2026, 7, 6)
_WAGE = {2026: Decimal(80)}


def _episode(
    identifier: str,
    first: date,
    length: int,
    *,
    recognized: bool | None = True,
    wages: dict[int, Decimal] | None = _WAGE,
) -> SicknessEpisode:
    return SicknessEpisode(
        identifier,
        first,
        first + timedelta(days=length - 1),
        inps_recognized=recognized,
        contractual_daily_wage_by_year=wages,
    )


def test_period_selects_the_subsector_and_flags_missing_facts() -> None:
    """Five days at EUR 80: the sub-sector adds EUR 60 + EUR 40; default EUR 0."""

    def run(subsector: str | None, episode: SicknessEpisode) -> PeriodResult:
        return PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 7),
                payment_date=date(2026, 7, 27),
                employment=Employment(
                    ccnl_id="operai-agricoli-florovivaisti",
                    level_code="Area1",
                    category=WorkerCategory.OPERAIO,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(date(2026, 1, 1), None),
                    seniority=SeniorityFact.since(
                        date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                ),
                employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
                facts=PeriodFacts(events=(episode,)),
            )
        )

    flor = run("florovivaisti", _episode("five", _START, 5))
    agric = run(None, _episode("five", _START, 5))
    flor_decision = next(d for d in flor.decisions if d.capability == "sickness")
    agric_decision = next(d for d in agric.decisions if d.capability == "sickness")
    assert flor_decision.inputs["employer_share_wage_reference"] == (
        "02-01 each calendar year"
    )
    assert flor_decision.inputs["carenza_pay"] == Decimal(60)
    assert flor_decision.inputs["employer_integration"] == Decimal(40)
    assert agric_decision.inputs["carenza_pay"] == Decimal(0)
    assert agric_decision.inputs["employer_integration"] == Decimal(0)
    unknown = run("florovivaisti", _episode("unknown", _START, 5, recognized=None))
    assert "sickness_recognition_unknown" in {i.code for i in unknown.issues}
    no_wage = run("florovivaisti", _episode("no_wage", _START, 5, wages=None))
    assert "sickness_reference_wage_unknown" in {i.code for i in no_wage.issues}
