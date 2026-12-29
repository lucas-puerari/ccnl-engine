"""Art. 39 B: ENPAIA, not INAIL, insures agricultural office workers."""

from datetime import date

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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


def _injury(on: date, through: date) -> dict[str, str]:
    hired = date(2023, 1, 1) if on.year < 2025 else date(2025, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, through.month),
            payment_date=date(2026, through.month, 27),
            facts=PeriodFacts(events=(WorkInjuryEvent(on, through),)),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert any(
        d.capability == "inail" and d.reason_code == "inail_not_applicable"
        for d in result.decisions
    )
    assert not any(i.code == "inail_rate_unknown" for i in result.issues)
    return {key: str(value) for key, value in decision.inputs.items()}


def test_enpaia_bands() -> None:
    """At level 6: 1217.23 / 26 = 46.8165; with two ratei = 54.6193.

    March 1-3: two waiting days x 46.8165 = 93.63 (injury day already
    in monthly salary). Days 4-31: 28 x 54.6193 x 80% = 1223.47
    advanced by the employer; 20% = 305.87 employer top-up.
    April 1-3 after a January 1 injury: 3 x 54.6193 = 163.86 advanced.
    """
    first = _injury(date(2026, 3, 1), date(2026, 3, 3))
    fourth = _injury(date(2026, 3, 1), date(2026, 3, 4))
    within = _injury(date(2026, 3, 1), date(2026, 3, 31))
    later = _injury(date(2026, 1, 1), date(2026, 4, 3))
    assert (first["carenza"], first["indemnity"]) == ("93.63", "0.00")
    assert (fourth["indemnity"], fourth["integration"]) == ("43.70", "10.92")
    assert (within["indemnity"], within["integration"]) == ("1223.47", "305.87")
    assert within["indemnity_advanced"] == "yes"
    assert (later["indemnity"], later["integration"]) == ("163.86", "0.00")
    ended = _injury(date(2024, 1, 1), date(2026, 1, 3))
    assert ended["indemnity"] == "0.00"
