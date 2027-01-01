"""Cooperative agricole art. 63: the OTI wage of 1 February, derived.

Level 5 earns 1635.38 a month from 1 May 2025 and 1660.38 from 1 May 2026;
a run of July 2026 takes the wage of 1 February: (1635.38 + 169.00 of
salario integrativo) / 26 = 69.399... -> 69.40 a day.  Five sick days from
Monday 6 July: three waiting days 3 x 0.80 x 69.40 = 166.56, then 0.80 x
69.40 x 2 = 111.04 less the INPS share.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import cast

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
    SecondLevelAgreement,
    SecondLevelElement,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_CCNL = "cooperative-consorzi-agricoli"
_MONDAY = date(2026, 7, 6)


def _element(
    valid_from: date = date(2025, 1, 1), levels: tuple[str, ...] = ()
) -> SecondLevelElement:
    return SecondLevelElement(
        code="salario_integrativo",
        monthly=Decimal("169.00"),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=valid_from,
        levels=levels,
    )


def _run(wage: dict[int, Decimal] | None) -> dict[str, object]:
    episode = SicknessEpisode(
        "five",
        _MONDAY,
        _MONDAY + timedelta(days=4),
        inps_recognized=True,
        contractual_daily_wage_by_year=wage,
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="5",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1), None),
                seniority=SeniorityFact.since(
                    date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                extra_legem_fund_member=False,
                second_level_elements=(_element(),),
            ),
            facts=PeriodFacts(events=(episode,)),
        )
    )
    decision = next(d for d in result.decisions if d.capability == "sickness")
    codes = {i.code for i in result.issues}
    return {**decision.inputs, "codes": codes}


def test_a_period_derives_the_oti_wage() -> None:
    """July 2026, no wage stated: 166.56 waiting days, 111.04 less INPS."""
    paid = _run(None)
    assert paid["carenza_pay"] == Decimal("166.56")
    inps = cast("Decimal", paid["inps_indemnity"])
    assert inps > 0
    assert paid["employer_integration"] == Decimal("111.04") - inps
    assert "sickness_reference_wage_unknown" not in cast("set[str]", paid["codes"])


def test_a_stated_wage_replaces_the_derived_one() -> None:
    """A stated 80.00: the waiting days 3 x 64.00 = 192.00."""
    assert _run({2026: Decimal(80)})["carenza_pay"] == Decimal("192.00")
