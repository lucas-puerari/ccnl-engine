"""The time-limited junior level and its mandatory promotion."""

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
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SenioritySource,
)


def test_period_uses_promoted_level_without_entry_date() -> None:
    """January 2026 gross: level 6 1625.41 + EPA 23.33 + EDR 8.26 = 1657.00."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 25),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                roles=frozenset(),
                level_code="6J",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO,
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="F205"),
        )
    )
    assert result.period_gross == Decimal("1657.00")
    assert all(issue.code != "entry_level_start_unknown" for issue in result.issues)


def test_period_refuses_matured_steps_after_cutoff() -> None:
    """Retain a matured 18.78 step, not 20.66: refusing avoids 1.88 excess."""
    with pytest.raises(InvalidInputError, match="prior-level increments"):
        PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(year=2026, month=1),
                payment_date=date(2026, 1, 25),
                employment=Employment(
                    ccnl_id="logistica-trasporto-confetra",
                    roles=frozenset(),
                    level_code="6J",
                    contract_type=Permanent(),
                    category=WorkerCategory.OPERAIO,
                    employment_period=EmploymentPeriod(started_on=date(2020, 1, 1)),
                    level_started_on=date(2025, 1, 1),
                    seniority=SeniorityFact.since(
                        date(2023, 1, 1), SenioritySource.EMPLOYER_RECORDS
                    ),
                ),
                employer=EmployerProfile(headcount=Headcount(50)),
                facts=PeriodFacts(regione="IT-25", comune_belfiore="F205"),
            )
        )


def test_stated_earned_junior_step_survives_cutoff() -> None:
    """January 2026: 1648.74 + 8.26 + retained 18.78 = 1675.78, not 1677.66."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 25),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                roles=frozenset(),
                level_code="6J",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO,
                seniority=SeniorityFact(
                    36,
                    date(2026, 1, 1),
                    SenioritySource.PAYSLIP,
                    earned=EarnedIncrements(1, Decimal("18.78")),
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="F205"),
        )
    )
    assert result.period_gross == Decimal("1675.78")
