"""A year plan advances the months of apprenticeship run by run.

Each run of the plan pays the months completed in its month, as a payslip
stating those months does, pay and employer rate alike:

- Cooperative sociali C2, hired 1 January 2026, ``Apprentice(0)``, 18-month
  track: October counts nine months, 90% of 1,591.06 = 1,431.95;
- Terme level 5, the same dates: October 1,489.74;
- ABI 3A1 hired 1 August 2024, 17 months at January 2026: February counts
  18, 2,618.61;
- dated on 1 January 2026, the next plan's January counts twelve months.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from tests.unit.italian_payroll_engine.builders import year_plan

_ENGINE = PayrollEngine.bundled()


def _planned_and_single(
    ccnl: str,
    level: str,
    contract: Apprentice,
    hired: date | None,
    year: int,
    month: int,
) -> tuple[tuple[Decimal, Decimal], tuple[Decimal, Decimal], int]:
    plan = year_plan(
        year,
        ccnl,
        level,
        contract_type=contract,
        employment_period=None if hired is None else EmploymentPeriod(hired),
    )
    run = PayrollRun.regular(year, month)
    planned = next(
        r
        for r in _ENGINE.calculate_competence_year(plan).period_results
        if r.run is not None and r.run.run_id == run.run_id
    )
    employment = plan.employment_for(run, planned.payment_date)
    assert isinstance(employment.contract_type, Apprentice)
    months = employment.contract_type.months_elapsed
    single = _ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=planned.payment_date,
            employment=employment,
            employer=plan.employer,
            facts=plan.default_facts,
            prior_year=plan.prior_year,
            current_year=plan.current_year,
        )
    )
    return (
        (planned.period_gross, planned.period_employer_cost),
        (single.period_gross, single.period_employer_cost),
        months,
    )


@pytest.mark.parametrize(
    ("ccnl", "level", "contract", "hired", "month", "months", "gross"),
    [
        (
            "cooperative-sociali",
            "C2",
            Apprentice(0, track="professionalizzante_18m"),
            date(2026, 1, 1),
            10,
            9,
            "1431.95",
        ),
        (
            "aziende-termali-federterme",
            "5",
            Apprentice(0, track="L5-terme-18m"),
            date(2026, 1, 1),
            10,
            9,
            "1489.74",
        ),
        ("bancari-abi", "3A1", Apprentice(17), date(2024, 8, 1), 2, 18, "2618.61"),
    ],
    ids=["cooperative-C2", "terme-5", "abi-3A1"],
)
def test_each_run_counts_the_months_of_its_month(
    ccnl: str,
    level: str,
    contract: Apprentice,
    hired: date,
    month: int,
    months: int,
    gross: str,
) -> None:
    """The plan pays the gross and the employer cost of the months completed."""
    planned, single, counted = _planned_and_single(
        ccnl, level, contract, hired, 2026, month
    )

    assert counted == months
    assert planned == single
    assert planned[0] == Decimal(gross)


@pytest.mark.parametrize(
    ("month", "months", "gross"),
    [(9, 7, "1352.40"), (10, 8, "1352.40"), (11, 9, "1542.10")],
)
def test_a_mid_month_hire_delays_the_percentage_step(
    month: int, months: int, gross: str
) -> None:
    """November pays EUR 1,431.95 at 90% plus EUR 110.15 for holidays."""
    planned, single, counted = _planned_and_single(
        "cooperative-sociali",
        "C2",
        Apprentice(0, track="professionalizzante_18m"),
        date(2026, 1, 16),
        2026,
        month,
    )

    assert counted == months
    assert planned == single
    assert planned[0] == Decimal(gross)


@pytest.mark.parametrize(
    ("month", "rate", "contribution"),
    [(5, "0.015", "21.48"), (6, "0.015", "21.48"), (7, "0.03", "42.96")],
)
def test_the_employer_rate_changes_after_the_first_year(
    month: int, rate: str, contribution: str
) -> None:
    """For a small employer the monthly IVS moves from 1.5% to 3% in July."""
    hired = date(2025, 6, 16)
    plan = year_plan(
        2026,
        "cooperative-sociali",
        "C2",
        employment_period=EmploymentPeriod(hired),
        contract_type=Apprentice(
            0, track="professionalizzante_18m", months_as_of=hired
        ),
    )
    result = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=plan.employment,
            employer=EmployerProfile(headcount=Headcount(8)),
        )
    )
    (ivs,) = (
        c for c in result.contribution_breakdown.components if c.name == "ivs_employer"
    )
    assert (ivs.rate, ivs.amount) == (Decimal(rate), Decimal(contribution))


@pytest.mark.parametrize("hired", [None, date(2026, 1, 1)])
def test_a_dated_balance_carries_into_the_next_year(hired: date | None) -> None:
    """Dated 1 January 2026, January 2027 counts twelve months."""
    contract = Apprentice(
        0, track="professionalizzante_18m", months_as_of=date(2026, 1, 1)
    )
    planned, single, counted = _planned_and_single(
        "cooperative-sociali", "C2", contract, hired, 2027, 1
    )

    assert counted == 12
    assert planned == single


@pytest.mark.parametrize("hired", [None, date(2026, 1, 1)])
def test_a_single_payslip_counts_from_the_dated_balance(hired: date | None) -> None:
    """With a first-day anniversary the October payslip counts nine months."""
    plan = year_plan(
        2026,
        "cooperative-sociali",
        "C2",
        employment_period=None if hired is None else EmploymentPeriod(hired),
    )
    run = PayrollRun.regular(2026, 10)

    def gross(contract: Apprentice) -> Decimal:
        return _ENGINE.calculate_period(
            PeriodInput(
                run=run,
                payment_date=date(2026, 10, 27),
                employment=replace(plan.employment, contract_type=contract),
                employer=plan.employer,
                facts=plan.default_facts,
                prior_year=plan.prior_year,
                current_year=plan.current_year,
            )
        ).period_gross

    track = "professionalizzante_18m"
    anchor = date(2026, 1, 1 if hired is None else 16)
    dated = Apprentice(0, track=track, months_as_of=anchor)
    assert gross(dated) == gross(Apprentice(9, track=track)) == Decimal("1431.95")
