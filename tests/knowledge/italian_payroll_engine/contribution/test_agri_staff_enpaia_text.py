"""ENPAIA section 11 (printed p. 8): fund shares on actual level 6 pay."""

from dataclasses import replace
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
from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.run.models import RunKind

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


def _period(
    run: PayrollRun,
    birth: date | None = None,
    end: date | None = None,
    engine: PayrollEngine | None = None,
    pension: PensionFundEnrolment | None = None,
    injury: bool = False,
) -> PeriodResult:
    hired = date(2026, 1, 1)
    seniority = replace(
        SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        birth_date=birth,
    )
    return (engine or PayrollEngine.bundled()).calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 27),
            facts=PeriodFacts(
                events=(WorkInjuryEvent(date(2026, 3, 1), date(2026, 3, 4)),)
                if injury
                else ()
            ),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, end),
                seniority=seniority,
                pension_fund=pension or NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )


def _fund(result: PeriodResult) -> dict[str, Decimal]:
    return {
        c.name: c.amount
        for c in result.contribution_breakdown.components
        if c.name.startswith("occupational_")
    }


class _WithoutEnpaia(BundledKnowledgeRepository):
    """The previous agreement parameter, for a local before/after comparison."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the agreement without its occupational fund parameter.

        Args:
            ccnl_id: Agreement to load.

        Returns:
            Validated agreement with only the occupational parameter absent.
        """
        ccnl = super().load_ccnl(ccnl_id)
        params = ccnl.parameters.model_copy(update={"occupational_fund": None})
        return ccnl.model_copy(update={"parameters": params})


def test_enpaia_month() -> None:
    """1217.23 * (1.5% + 0.5%) = 24.35, on actual pay, not INPS 1763.84."""
    result = _period(PayrollRun.regular(2026, 3), date(1970, 1, 1))
    assert _fund(result) == {
        "occupational_pension_employee": Decimal("18.26"),
        "occupational_injury_employee": Decimal("6.09"),
        "occupational_pension_employer": Decimal("30.43"),
        "occupational_injury_employer": Decimal("6.09"),
        "occupational_tfr_employer": Decimal("73.03"),
        "occupational_surcharge_employer": Decimal("5.36"),
    }
    assert result.period_gross == Decimal("1217.23")
    assert result.period_net == Decimal("1104.29")
    assert result.period_employer_cost == Decimal("1796.11")
    before = _period(
        PayrollRun.regular(2026, 3), engine=PayrollEngine(repository=_WithoutEnpaia())
    )
    assert (before.period_net, before.period_employer_cost) == (
        Decimal("1111.37"),
        Decimal("1762.55"),
    )


def test_enpaia_excludes_figural_injury_pay() -> None:
    """The ENPAIA insurer share has no ENPAIA contribution base."""
    result = _period(PayrollRun.regular(2026, 3), injury=True)
    injury = next(
        c
        for c in result.contribution_breakdown.components
        if c.name == "occupational_injury_employee"
    )
    assert result.period_gross == Decimal("1365.48")
    assert injury.base == Decimal("1181.33")
    assert injury.amount == Decimal("5.91")


def test_enpaia_tfr_cannot_go_to_a_pension_fund() -> None:
    """Section 25: the ENPAIA TFR is unavailable for conferment."""
    with pytest.raises(InvalidInputError, match="occupational fund TFR"):
        _period(
            PayrollRun.regular(2026, 3),
            pension=PensionFundEnrolment(
                "AGRIFONDO", Decimal(".012"), tfr_to_fund=True
            ),
        )


def test_enpaia_age_limit() -> None:
    """Birthday splits the pension share; injury and TFR continue."""
    split = _fund(_period(PayrollRun.regular(2026, 3), date(1961, 3, 16)))
    assert split["occupational_pension_employee"] == Decimal("8.83")
    assert split["occupational_injury_employee"] == Decimal("6.09")
    old = _fund(_period(PayrollRun.regular(2026, 3), date(1960, 1, 1)))
    assert old["occupational_pension_employee"] == 0
    assert old["occupational_pension_employer"] == 0
    assert old["occupational_injury_employee"] == Decimal("6.09")
    assert old["occupational_tfr_employer"] == Decimal("73.03")


def test_enpaia_extra_month_and_termination() -> None:
    """Extra-month and termination wages also carry compulsory deductions."""
    extra = _period(PayrollRun.thirteenth(2026, 12))
    assert _fund(extra)["occupational_injury_employee"] == Decimal("6.09")
    assert _fund(extra)["occupational_pension_employee"] == Decimal("18.26")
    ended = _period(PayrollRun(RunKind.TERMINATION, 3, 2026), end=date(2026, 3, 31))
    assert ended.period_gross == Decimal("1825.85")
    assert _fund(ended)["occupational_injury_employee"] == Decimal("9.13")
    assert _fund(ended)["occupational_pension_employee"] == Decimal("27.39")
