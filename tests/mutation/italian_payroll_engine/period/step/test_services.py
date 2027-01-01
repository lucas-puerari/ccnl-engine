"""Integration checks for the steps of a payroll run."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    OutOfScopeError,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    LeaveBucket,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from tests.integration.italian_payroll_engine.api.test_sickness_month_quota import (
    _METALMECCANICO,
    _run,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)


class _UnversionedRepository(BundledKnowledgeRepository):
    """Use the bundled agreement without an optional ruleset."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the agreement without a ruleset.

        Returns:
            The agreement whose decisions fall back to the competence year.
        """
        return super().load_ccnl(ccnl_id).model_copy(update={"ruleset": None})


def test_pension_decision_uses_competence_year_without_ruleset() -> None:
    """An unversioned agreement identifies its pension decision by year."""
    result = PayrollEngine(repository=_UnversionedRepository()).calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    (decision,) = (
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    )
    assert decision.rule_version == "2026"


def test_assistance_decision_uses_competence_year_without_ruleset() -> None:
    """An unversioned agreement identifies its assistance decision by year."""
    result = PayrollEngine(repository=_UnversionedRepository()).calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="lavoro-domestico-non-convivente",
                level_code="B",
                contract_type=Permanent(),
                weekly_hours=WeeklyHours(Decimal(25)),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(contributable_hours=ContributableHours(Decimal(108))),
        )
    )
    (decision,) = (
        d for d in result.decisions if d.capability == "assistance_contribution"
    )
    assert decision.rule_version == "2026"


def test_ivs_ceiling_uses_the_minimum_base() -> None:
    """One unpaid day leaves a minimum of 25 x 58.13, rounded to 1453."""
    absence = AbsenceEvent(date(2026, 3, 10), Decimal(8), working_days=1)
    result = commercio_run(absence, level_code="7", category=WorkerCategory.OPERAIO)
    (decision,) = (
        d for d in result.decisions if d.capability == "ivs_ceiling_eligibility"
    )
    assert decision.inputs["period_base"] == Decimal(1453)


def test_bonus_above_ivs_ceiling_requires_contribution_history() -> None:
    """A 200,000 bonus crosses the 2026 ceiling of 122,295 euros."""
    bonus = BonusEvent(event_date=date(2026, 3, 10), amount=Decimal(200_000))
    result = commercio_run(bonus)
    (decision,) = (
        d for d in result.decisions if d.capability == "ivs_ceiling_eligibility"
    )
    assert decision.reason_code == "required_fact_missing"
    assert decision.amount is None


def test_expired_ex_holidays_use_december_pay() -> None:
    """One day at December 2025 pay: 2715.28 * 13 / 360.

    Hired in January 2022, the worker has the first increment, due after
    four years, from 2026: the February pay holds it, December's does not.
    """
    left = (LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal("88.8"), Decimal(0)),)
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=2,
        employment_period=EmploymentPeriod(date(2022, 1, 1)),
        opening=fresh_tax_year(2026, leave_balances=left),
    )
    assert amounts(result, "seniority_") == [Decimal("49.54")]
    assert amounts(result, "leave_") == [Decimal("98.05")]


def test_sickness_and_absence_exceeding_pay_have_the_sickness_reason() -> None:
    """The sick days exhaust the month, before the additional unpaid absence."""
    episode = SicknessEpisode("J", date(2026, 7, 1), date(2026, 7, 30))
    absence = AbsenceEvent(date(2026, 7, 31), Decimal(8), Decimal("12.75"))
    with pytest.raises(OutOfScopeError) as raised:
        _run(7, _METALMECCANICO, episode, absence)
    assert raised.value.reason == "sickness_with_unpaid_absence"
