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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.fund.rules import (
    MEMBER_FACT,
    fund_issues,
    fund_rules,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    agri_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_CCNL = "cooperative-consorzi-agricoli"
_AGRI = "operai-agricoli-florovivaisti"
_MONDAY = date(2026, 7, 6)


def _operai() -> SicknessRules:
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    return work.sickness_rules_by_category[WorkerCategory.OPERAIO]


@pytest.mark.parametrize("member", [None, False, True])
def test_the_daily_share_of_a_florovivaista(member: bool | None) -> None:
    """Art. 62: of the employer, unless the province has a cassa pay its members."""
    work = load_ccnl(_AGRI).work_rules
    assert work is not None
    rules = work.subsector_rules["florovivaisti"].sickness_rules
    assert rules is not None
    found, unstated = fund_rules(rules, member)
    assert found is not None
    assert unstated is False
    shares = (found.annual_daily_share, found.fixed_term_daily_share)
    kept = (rules.annual_daily_share, rules.fixed_term_daily_share)
    assert kept[0] == Decimal("0.25")
    assert shares == ((None, None) if member else kept)
    assert found.inps_regime == rules.inps_regime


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


def test_a_non_member_keeps_the_rule() -> None:
    """``False``: the employer pays the 80% itself."""
    rules = _operai()
    assert fund_rules(rules, member=False) == (rules, False)


@pytest.mark.parametrize(("member", "unstated"), [(True, False), (None, True)])
def test_a_member_or_an_unstated_one_pays_no_integration(
    member: bool | None, unstated: bool
) -> None:
    """``True`` or ``None``: no carenza, no integration, no wage base."""
    paid, flagged = fund_rules(_operai(), member=member)
    assert paid is not None
    assert (
        paid.carenza_integration_rate,
        paid.full_pay_integration_rate,
        paid.reference_wage_base,
    ) == (Decimal(0), Decimal(0), False)
    assert flagged is unstated


def test_a_rule_without_a_cassa_ignores_the_membership() -> None:
    """A rule no cassa pays, or none: unchanged whatever the fact."""
    plain = _operai().model_copy(update={"extra_legem_fund": False})
    assert fund_rules(plain, member=None) == (plain, False)
    assert fund_rules(None, member=None) == (None, False)


def _pay(kind: SickDayKind) -> EpisodePay:
    segment = SickDaySegment(_MONDAY, _MONDAY, 1, kind, Decimal(0), Decimal(0))
    return EpisodePay((segment,), (Decimal(1),))


@pytest.mark.parametrize("kind", [SickDayKind.CARENZA, SickDayKind.INDEMNIFIED])
def test_an_unstated_membership_blocks_a_covered_day(kind: SickDayKind) -> None:
    """A waiting or indemnified day: a missing_fact blocker."""
    (issue,) = fund_issues(_pay(kind), unstated=True)
    assert (issue.code, issue.fact, issue.status.value, issue.blocks) == (
        "missing_fact",
        MEMBER_FACT,
        "incomplete",
        True,
    )
    assert issue.capability == "sickness"
    assert fund_issues(_pay(kind), unstated=False) == ()


@pytest.mark.parametrize(
    "kind", [SickDayKind.BEYOND_COMPORTO, SickDayKind.FIXED_TERM_LIMIT]
)
def test_a_day_the_ccnl_does_not_cover_needs_no_membership(kind: SickDayKind) -> None:
    """Past the comporto or the fixed-term days: nothing to block."""
    assert fund_issues(_pay(kind), unstated=True) == ()


def test_the_membership_must_be_a_bool() -> None:
    """A string is rejected."""
    with pytest.raises(InvalidInputError):
        EmployerProfile(headcount=Headcount(10), extra_legem_fund_member="yes")  # type: ignore[arg-type]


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
