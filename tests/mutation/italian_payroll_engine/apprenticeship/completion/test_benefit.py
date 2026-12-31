"""The apprentice rates of the twelve months after the training (art. 47 c. 7).

Assofarm level 4, hired on 1 January 2023, 36 months of training: from
January 2026 the worker is paid at the qualified level and the contributions
keep the apprentice rates until December 2026 (INPS circ. 108/2018 par. 3.2-3.3).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun, PeriodInput
from italian_payroll_engine.apprenticeship.completion.rules import (
    BENEFIT_HIRE_UNKNOWN,
    contribution_contract,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.rules import on_month
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.unit.italian_payroll_engine.builders import year_plan

_END = date(2025, 12, 31)


def _request(month: int, contract: Apprentice | Permanent) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(
            year=2026 if month <= 12 else 2027, month=(month - 1) % 12 + 1
        ),
        payment_date=date(2026 if month <= 12 else 2027, (month - 1) % 12 + 1, 28),
        ccnl_id="farmacie-municipalizzate-assofarm",
        level_code="4",
        contract_type=contract,
        employment_period=EmploymentPeriod(started_on=date(2023, 1, 1)),
        opening_state=PeriodState.zero(),
    )


def _run(
    month: int, contract: Apprentice | Permanent
) -> tuple[Decimal, Decimal, set[str]]:
    result = calculate_period(
        _request(month, contract),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    breakdown = result.contribution_breakdown
    return breakdown.employee, breakdown.employer, {i.code for i in result.issues}


def _apprentice(hired: bool | None = False) -> Apprentice:
    return Apprentice(36, suspension_days=(), hired_on_unemployment_benefit=hired)


def test_the_qualified_worker_keeps_the_apprentice_rates() -> None:
    """January 2026: 105.90 and 210.65 instead of 161.28 and 497.77."""
    assert _run(1, _apprentice())[:2] == (Decimal("105.90"), Decimal("210.65"))
    assert _run(1, Permanent())[:2] == (Decimal("161.28"), Decimal("497.77"))


def test_the_benefit_lasts_twelve_months() -> None:
    """December 2026 keeps the apprentice rates, January 2027 drops them."""
    assert _run(12, _apprentice())[0] < _run(12, Permanent())[0]
    assert _run(13, _apprentice())[:2] == _run(13, Permanent())[:2]


def test_a_hire_from_an_unemployment_benefit_keeps_none() -> None:
    """Art. 47 c. 4: no benefit after the training."""
    assert _run(1, _apprentice(hired=True))[:2] == _run(1, Permanent())[:2]


def test_an_unstated_hire_keeps_the_rates_and_names_the_fact() -> None:
    """The amounts keep the benefit; the missing fact blocks the result."""
    employee, _, issues = _run(1, _apprentice(hired=None))
    assert employee == Decimal("105.90")
    assert BENEFIT_HIRE_UNKNOWN.code in issues
    assert BENEFIT_HIRE_UNKNOWN.code not in _run(1, _apprentice())[2]
    assert BENEFIT_HIRE_UNKNOWN.blocks
    assert BENEFIT_HIRE_UNKNOWN.fact == "hired_on_unemployment_benefit"


@pytest.mark.parametrize(
    ("end", "competence", "kept"),
    [
        (None, date(2026, 1, 1), False),
        (_END, date(2025, 12, 1), False),
        (_END, date(2026, 1, 1), True),
        (_END, date(2026, 12, 1), True),
        (_END, date(2027, 1, 1), False),
        (date(2026, 1, 14), date(2027, 1, 1), True),
        (date(2026, 1, 14), date(2027, 2, 1), False),
    ],
)
def test_the_window_runs_from_the_end_for_twelve_months(
    end: date | None, competence: date, kept: bool
) -> None:
    """A month after the end, starting within twelve months of it."""
    apprentice = _apprentice()
    found = contribution_contract(apprentice, end, competence)
    assert (found is not None) is kept


@pytest.mark.parametrize(
    ("months", "end", "competence", "last"),
    [
        (24, date(2026, 10, 31), date(2026, 11, 1), 23),
        (30, date(2026, 10, 31), date(2027, 5, 1), 23),
        (16, date(2026, 3, 15), date(2026, 9, 1), 10),
        (3, date(2026, 3, 15), date(2026, 9, 1), 0),
    ],
)
def test_retained_count_stops_in_the_last_training_month(
    months: int, end: date, competence: date, last: int
) -> None:
    """On EUR 1,570, 3% is 47.10 and 1.5% is 23.55, not 10% or 157.00."""
    apprentice = Apprentice(months, hired_on_unemployment_benefit=False)
    assert contribution_contract(apprentice, end, competence) == replace(
        apprentice, months_elapsed=last
    )
    excluded = replace(apprentice, hired_on_unemployment_benefit=True)
    assert contribution_contract(excluded, end, competence) is None


@pytest.mark.parametrize("dated", [False, True])
@pytest.mark.parametrize(("months", "employer"), [(24, "83.50"), (12, "58.16")])
def test_small_employer_retains_the_last_training_tier(
    months: int, employer: str, *, dated: bool
) -> None:
    """EUR 1,570 x 4.94333% = 77.61, not 187.51 at 10% IVS.

    This run adds November holiday pay: on EUR 1,689, 3% IVS (50.67) plus
    1.94333% (32.83) gives 83.50 instead of 201.73. On early completion,
    1.5% IVS plus 1.94333% gives 58.16 instead of 83.50. The worker pays 101.45.
    """
    hire = date(2026 - months // 12, 11, 1)
    apprentice = Apprentice(
        0 if dated else months,
        months_as_of=hire if dated else None,
        training_ends_on=date(2026, 10, 31),
        hired_on_unemployment_benefit=False,
    )
    plan = year_plan(
        2026,
        "commercio-confcommercio",
        "6",
        contract_type=apprentice,
        employment_period=EmploymentPeriod(hire) if dated else None,
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 11),
            payment_date=date(2026, 11, 27),
            employment=plan.employment,
            employer=EmployerProfile(headcount=Headcount(5), fis_reduction=False),
        )
    )
    assert result.contribution_breakdown.employer == Decimal(employer)
    assert result.contribution_breakdown.employee == Decimal("101.45")


@pytest.mark.parametrize(("day", "june"), [(1, 12), (16, 11)])
def test_training_anniversaries_take_effect_at_the_start_of_competence(
    day: int, june: int
) -> None:
    """A 1 June anniversary counts in June; a 16 June anniversary counts in July."""
    hire = date(2025, 6, day)
    apprentice = Apprentice(0, months_as_of=hire)
    assert on_month(apprentice, 2026, 6, hire).months_elapsed == june
    assert on_month(apprentice, 2026, 7, hire).months_elapsed == june + 1


def test_the_hire_is_a_bool() -> None:
    """A non-bool hire is rejected."""
    with pytest.raises(InvalidInputError, match="hired_on_unemployment_benefit"):
        replace(_apprentice(), hired_on_unemployment_benefit="no")  # type: ignore[arg-type]
