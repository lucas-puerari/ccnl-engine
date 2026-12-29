"""Hand oracle: Sistemazioni idraulico-forestali operai, hourly base and tracks.

Art. 50 (FLAI text 2021-2024, PDF pp. 86-87): the maggiorazioni on the
minimo conglobato plus the salario integrativo regionale, the hour at 1/169
(art. 52).  O3 in June 2026: 1471.55 + a SIR of 169.00 = 1640.55 / 169 =
9.70740; one hour of daytime overtime at 24%: 12.04.  Art. 7 (pp. 31-33):
the final level 2 has 20 months; with no level two below O2, the apprentice
is paid at O1 (1325.73) for all of them, then at O2 (1436.16).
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
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 1, 1)
_SIR = SecondLevelElement(
    code="salario_integrativo_regionale",
    monthly=Decimal("169.00"),
    agreement=SecondLevelAgreement.TERRITORIAL,
    valid_from=_HIRED,
)
_OVERTIME = OvertimeEvent(event_date=date(2026, 6, 10), hours=Decimal(1))


def _run(
    contract: Permanent | Apprentice,
    level: str,
    *,
    events: tuple[OvertimeEvent, ...] = (),
    elements: tuple[SecondLevelElement, ...] = (_SIR,),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="sistemazioni-idraulico-forestali-operai",
                level_code=level,
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), second_level_elements=elements
            ),
            facts=PeriodFacts(events=events),
        )
    )


def test_the_overtime_hour_holds_the_regional_wage() -> None:
    """12.04 for one hour at 24% on 1640.55 / 169."""
    plain = _run(Permanent(), "O3")
    worked = _run(Permanent(), "O3", events=(_OVERTIME,))
    assert worked.period_gross - plain.period_gross == Decimal("12.04")
    (base,) = [
        d.inputs
        for d in worked.decisions
        if d.capability == "overtime" and "hourly_base_monthly" in d.inputs
    ]
    assert base["hourly_base_monthly"] == Decimal("1640.55")
    assert base["hourly_divisor"] == Decimal(169)


@pytest.mark.parametrize(
    ("months", "gross"),
    [(0, Decimal("1325.73")), (19, Decimal("1325.73")), (20, Decimal("1436.16"))],
)
def test_a_level_two_apprentice_is_paid_at_level_one_for_twenty_months(
    months: int, gross: Decimal
) -> None:
    """The minimo of O1 for 20 months, then that of O2."""
    result = _run(Apprentice(months_elapsed=months), "O2", elements=())
    assert result.period_gross == gross
