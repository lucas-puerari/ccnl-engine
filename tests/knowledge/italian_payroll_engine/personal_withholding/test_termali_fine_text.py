"""Aziende termali art. 62 II b (PDF p. 61): the cap of a fine.

"multa fino a tre ore di normale retribuzione".  Level 3 in March 2026:
(1,155.20 + 516.42 + 10.32) / 173.33 = 9.7037 an hour, three are 29.11.
"""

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
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_HIRED = date(2026, 1, 1)


def _march(*events: DisciplinaryFineEvent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("fine", "withheld"),
    [("20.00", "20.00"), ("50.00", "29.11")],
    ids=["within-three-hours", "above-three-hours"],
)
def test_a_fine_takes_up_to_three_hours_from_the_net(
    fine: str, withheld: str
) -> None:
    """The gross stays 1,681.94 and the net loses what is withheld."""
    fined = _march(DisciplinaryFineEvent(date(2026, 3, 10), Decimal(fine)))
    plain = _march()

    assert fined.period_gross == plain.period_gross == Decimal("1681.94")
    assert plain.period_net - fined.period_net == Decimal(withheld)
