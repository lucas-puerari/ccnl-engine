"""Distribuzione cooperativa funds: Coopersalute, quadri cover, Previcooper.

Renewal 2024 art. 16: Coopersalute 14 EUR a month by the employer from
January 2025, quadri excluded; testo 2011 art. 58: quadri 1,000 EUR a year
by the employer and 100 by the quadro (a twelfth a month: 83.33 and 8.33);
the 10% INPS solidarity contribution on the employer share.  Art. 16 c. 6 (2024,
p. 5): 30 euro once "per ciascun iscritto"; c. 2 and 3: full time, part time and
apprentices alike.  Art. 15 (2011, CNEL 92765, p. 27): Previcooper 1.55% and
0.55%, 15.50 euro once, 3.62 of them by the worker.  Allegato 10 (p. 156): a
service contribution of 0.10% each, when the employer names it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import items, run

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")


def _funds(level: str, funds: frozenset[str]) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="distribuzione-cooperativa-ancc",
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), None),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10), contractual_funds=funds),
        )
    )
    return {
        i.item_id.replace("_2026-03-regular", ""): i.amount
        for i in result.pay_items
        if i.item_id.startswith(("coopersalute", "sanitaria_quadri"))
    }


def test_coopersalute_for_a_level_4_worker() -> None:
    """14.00 and its 1.40 solidarity."""
    assert _funds("4", frozenset({"coopersalute", "sanitaria_quadri"})) == {
        "coopersalute_er": Decimal("14.00"),
        "coopersalute_solidarity": Decimal("1.40"),
    }


def test_the_quadro_takes_the_quadri_cover_not_coopersalute() -> None:
    """83.33 by the employer, 8.33 by the quadro, 8.33 of solidarity."""
    assert _funds("Q", frozenset({"coopersalute", "sanitaria_quadri"})) == {
        "sanitaria_quadri_er": Decimal("83.33"),
        "sanitaria_quadri_emp": Decimal("8.33"),
        "sanitaria_quadri_solidarity": Decimal("8.33"),
    }


@pytest.mark.parametrize("contract", ["full-time", "part-time", "apprentice"])
def test_coopersalute_is_the_same_for_every_contract(contract: str) -> None:
    """Art. 16 cc. 2-4: 14.00 for who is hired for good and the apprentices."""
    worker: dict[str, dict[str, Any]] = {
        "full-time": {},
        "part-time": {
            "weekly_hours": WeeklyHours(Decimal(24)),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
        },
        "apprentice": {"contract_type": Apprentice(months_elapsed=6)},
    }

    assert items(run(3, employment=worker[contract]), "coopersalute") == {
        "coopersalute_er": Decimal("14.00"),
        "coopersalute_solidarity": Decimal("1.40"),
    }


def test_the_first_enrolment_costs_30_euro_more() -> None:
    """Hired in March 2026: 14.00 + 30.00, and 4.40 of solidarity."""
    assert items(run(3, hired=date(2026, 3, 1)), "coopersalute") == {
        "coopersalute_er": Decimal("44.00"),
        "coopersalute_solidarity": Decimal("4.40"),
    }


@pytest.mark.parametrize(
    ("contract", "worker", "employer"),
    [("permanent", "13.32", "39.22"), ("apprentice", "11.20", "33.25")],
)
def test_previcooper_in_the_month_of_the_enrolment(
    contract: str, worker: str, employer: str
) -> None:
    """1,764.02 x 0.55% + 3.62 and x 1.55% + 11.88; an apprentice on 1,378.97."""
    fund = PensionFundEnrolment(
        fund_code="PREVICOOPER",
        enrolled_on=date(2026, 3, 1),
        employee_rate=Decimal("0.0055"),
        tfr_to_fund=True,
    )
    terms = Permanent() if contract == "permanent" else Apprentice(months_elapsed=6)
    result = run(3, employment={"pension_fund": fund, "contract_type": terms})

    assert items(result, "pension_fund") == {
        "pension_fund_employee": Decimal(worker),
        "pension_fund_employer": Decimal(employer),
    }


def test_the_service_contribution_the_employer_names() -> None:
    """1,764.02 x 0.10% = 1.76 by each side; nothing when it is not named."""
    named = {"contractual_funds": frozenset({"coopersalute", "contributo_servizio"})}

    assert items(run(3, employer=named), "contributo_servizio") == {
        "contributo_servizio_er": Decimal("1.76"),
        "contributo_servizio_emp": Decimal("1.76"),
    }
    assert not items(run(3), "contributo_servizio")
