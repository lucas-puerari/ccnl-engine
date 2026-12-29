"""School 2006-2009 Art. 20 c. 2 p. 31: service-caused illness at full pay.

After 270 prior sick days the ordinary rate is 90% of the fixed pay;
service-caused illness keeps 100% within the 18-month comporto.
For the 2026 ATA collaborator the monthly base is EUR 1,514.59.
"""

from dataclasses import replace
from datetime import date, timedelta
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
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _pay(
    cause: bool | None, *, prior_days: int = 270, short_fixed: bool = False
) -> Decimal:
    hired = date(2026, 1, 1) if short_fixed else date(2024, 1, 1)
    before = date(2026, 2, 1) - timedelta(days=prior_days)
    opening = PeriodState.zero()
    opening = replace(
        opening,
        accrual=replace(
            opening.accrual,
            sickness_episodes=(
                SicknessEpisode(
                    "prior",
                    before,
                    date(2026, 1, 31),
                    hospital_stays=(),
                    serious_illness=False,
                    short_absence_exempt=False,
                ),
            )
            if prior_days
            else (),
        ),
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 2),
            payment_date=date(2026, 2, 27),
            employment=Employment(
                ccnl_id="istruzione-ricerca-aran",
                level_code="COLLABORATORE_SCOLASTICO",
                category=WorkerCategory.OPERAIO,
                roles=frozenset({"school_short_appointment"})
                if short_fixed
                else frozenset(),
                contract_type=(
                    FixedTerm(naspi_exclusion=NaspiExclusion.PUBLIC_ADMINISTRATION)
                    if short_fixed
                    else Permanent()
                ),
                employment_period=EmploymentPeriod(
                    hired, date(2026, 3, 31) if short_fixed else None
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(
                events=(
                    SicknessEpisode(
                        "illness",
                        date(2026, 2, 1),
                        date(2026, 2, 28),
                        hospital_stays=(),
                        serious_illness=False,
                        short_absence_exempt=False,
                        service_cause=cause,
                    ),
                )
            ),
            opening_state=opening,
        )
    )
    amounts = {str(item.item_id): item.amount for item in result.pay_items}
    return (
        amounts["base_salary_2026-02-regular"]
        - sum((v for k, v in amounts.items() if k.endswith("_abs")), Decimal(0))
        + sum(
            (v for k, v in amounts.items() if k.endswith(("_crnz", "_intg"))),
            Decimal(0),
        )
    )


def test_service_cause_versus_ordinary() -> None:
    """Art. 20 c. 2 p. 31: full EUR 1,514.59, not the 90% sick band."""
    assert _pay(True) == Decimal("1514.59")
    assert _pay(None) < _pay(True)
    assert _pay(False) == _pay(None)


def test_service_cause_does_not_extend_comporto() -> None:
    """Art. 20 c. 2 p. 31: full pay ends with the protected period."""
    assert _pay(True, prior_days=540) == _pay(None, prior_days=540)


def test_short_fixed_term_service_cause_full_pay() -> None:
    """Art. 20 c. 3 p. 31 includes fixed terms: 100% not the usual 50%."""
    assert _pay(True, prior_days=0, short_fixed=True) == Decimal("1514.59")
    assert _pay(False, prior_days=0, short_fixed=True) < Decimal("1514.59")
