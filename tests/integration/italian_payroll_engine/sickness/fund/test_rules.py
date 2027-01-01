"""Cooperative agricole art. 12 c): the cassa extra legem or the employer pays.

A member employer posts no integration (the cassa pays the worker outside
the payroll), a non-member pays it, an unstated membership posts none with
a ``missing_fact`` blocker.  Five sick days from Monday 6 July 2026 on a
synthetic contractual daily wage of EUR 80: waiting days 3 x 0.80 x 80 =
192.00 for both the OTI and the OTD.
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
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.fund.rules import (
    MEMBER_FACT,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    agri_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "cooperative-consorzi-agricoli"
_MONDAY = date(2026, 7, 6)


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_sickness_of_a_member_florovivaista() -> None:
    """INPS alone, and the daily wage is not asked for."""
    ill = SicknessEpisode(
        "a", date(2026, 3, 2), date(2026, 3, 15), inps_recognized=True
    )
    firm = {"extra_legem_fund_member": True}
    result = agri_run(ill, sector="florovivaisti", firm=firm)
    found = posted(result)
    assert found["evt0_inps"] == Decimal("242.53")
    assert {"evt0_intg", "evt0_crnz"}.isdisjoint(found)
    assert "contractual_daily_wage_by_year" not in {i.fact for i in result.issues}


def _run(
    contract: object, member: bool | None, category: WorkerCategory
) -> PeriodResult:
    episode = SicknessEpisode(
        "five",
        _MONDAY,
        _MONDAY + timedelta(days=4),
        inps_recognized=True,
        contractual_daily_wage_by_year={2026: Decimal(80)},
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="5",
                category=category,
                contract_type=contract,  # type: ignore[arg-type]
                employment_period=EmploymentPeriod(date(2026, 1, 1), None),
                seniority=SeniorityFact.since(
                    date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), extra_legem_fund_member=member
            ),
            facts=PeriodFacts(events=(episode,)),
        )
    )


@pytest.mark.parametrize(
    ("contract", "member", "carenza", "blocked"),
    [
        (Permanent(), False, Decimal("192.00"), False),
        (Permanent(), True, Decimal(0), False),
        (Permanent(), None, Decimal(0), True),
        (FixedTerm(), False, Decimal("192.00"), False),
        (FixedTerm(), True, Decimal(0), False),
        (FixedTerm(), None, Decimal(0), True),
    ],
    ids=[
        "oti-not-member",
        "oti-member",
        "oti-unknown",
        "otd-not-member",
        "otd-member",
        "otd-unknown",
    ],
)
def test_a_period_pays_the_operaio_by_membership(
    contract: object, member: bool | None, carenza: Decimal, blocked: bool
) -> None:
    """Full run of July 2026: the carenza line and the blocker by membership."""
    result = _run(contract, member, WorkerCategory.OPERAIO)
    decision = next(d for d in result.decisions if d.capability == "sickness")
    assert decision.inputs["carenza_pay"] == carenza
    facts = {i.fact for i in result.issues if i.code == "missing_fact"}
    assert (MEMBER_FACT in facts) is blocked


def test_a_period_integrates_the_otd_on_the_wage() -> None:
    """OTD not a member: INPS pays 2 x 40 directly, the employer 128 - 80."""
    result = _run(FixedTerm(), False, WorkerCategory.OPERAIO)
    decision = next(d for d in result.decisions if d.capability == "sickness")
    assert decision.inputs["inps_indemnity"] == Decimal(0)
    assert decision.inputs["employer_integration"] == Decimal("48.00")


def test_an_impiegato_takes_the_salary_of_art_50() -> None:
    """The impiegato is outside art. 63: no membership asked, full salary.

    Art. 50 pays the salary from the first day: the five sick days are
    paid back in full (absence 319.30 = 191.58 + 127.72), by the employer.
    """
    result = _run(Permanent(), None, WorkerCategory.IMPIEGATO)
    decision = next(d for d in result.decisions if d.capability == "sickness")
    assert decision.inputs["carenza_pay"] == Decimal("191.58")
    assert decision.inputs["employer_integration"] == Decimal("127.72")
    assert decision.inputs["absence"] == Decimal("319.30")
    assert decision.inputs["band_full_pay_days"] == Decimal(91)
    assert MEMBER_FACT not in {i.fact for i in result.issues}
