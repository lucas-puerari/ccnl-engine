"""Telecomunicazioni: Telemaco, the health fund and the union dues.

Coordinated text of the CCNL of 11 November 2025.  Allegato 1, PDF p. 154: "1,6%
dal 01/01/2026" from the employer, to the members of the fund only (Allegato 10,
pp. 204-205).  At level C1 1.6% of 1,988.73 is 31.82, and the 1% of the worker
19.89, the minimum of the agreement of 30 April 2003.

Art. 55 c. 3, p. 123: "un contributo complessivo pro capite pari a 120€ annui a
carico azienda", 60.00 for the half year from 1 July 2026 (fund circular
1/2026), for fixed-term staff of 12 months or more.

Solidarity fund of the sector (D.I. of 4 August 2023, art. 7): 0.45% of every
enterprise, two thirds on the employer; 0.75% from February 2027 (D.I. of 1
September 2026).  Who is outside the CIGO pays "un contributo ordinario mensile
dello 0,80%" too, Allegato 6, p. 177.

Art. 13 c. 2, p. 22: dues of 1% of minimo and ex contingenza, 1,948.73 less the
EDR of 10.33: 19.38.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import InvalidInputError, PeriodResult
from italian_payroll_engine.events import InpsSicknessBase, MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    PensionFundEnrolment,
    TaxSector,
)
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")


def _member(rate: str) -> PeriodResult:
    fund = PensionFundEnrolment(
        fund_code="TELEMACO", employee_rate=Decimal(rate), tfr_to_fund=True
    )
    return run_tlc(employment={"pension_fund": fund})


def test_the_employer_pays_to_a_member_of_telemaco() -> None:
    """1.6% and 1% of 1,988.73."""
    assert cents(_member("0.01"), "pension_fund_employer", "pension_fund_employee") == {
        "pension_fund_employer": "31.82",
        "pension_fund_employee": "19.89",
    }


def test_less_than_the_minimum_of_the_worker_is_refused() -> None:
    """Half of 1%."""
    with pytest.raises(InvalidInputError, match="TELEMACO"):
        _member("0.005")


def test_nothing_is_owed_to_who_is_not_a_member() -> None:
    """No enrolment in the fund."""
    assert cents(run_tlc(), "pension_fund_employer") == {
        "pension_fund_employer": "0.00"
    }


def test_the_health_fund_from_july_2026() -> None:
    """Nothing in June, 60.00 in July."""
    paid = [cents(run_tlc(m), "sanita_tlc")["sanita_tlc"] for m in (6, 7)]

    assert paid == ["0.00", "60.00"]


@pytest.mark.parametrize(
    ("last", "paid"),
    [(date(2026, 11, 30), "0.00"), (date(2026, 12, 31), "60.00")],
    ids=["eleven-months", "twelve-months"],
)
def test_the_health_fund_of_fixed_term_staff(last: date, paid: str) -> None:
    """Contracts from 1 January 2026."""
    result = run_tlc(
        7,
        period=EmploymentPeriod(date(2026, 1, 1), last),
        employment={"contract_type": FixedTerm(renewals=0)},
    )

    assert cents(result, "sanita_tlc") == {"sanita_tlc": paid}


def test_the_health_fund_is_due_in_a_month_of_leave() -> None:
    """Art. 55 c. 3 e): "periodi di sospensione" paid by INPS, here the maternity."""
    leave = MaternityLeaveEvent(
        date(2026, 7, 1),
        date(2026, 7, 31),
        maternity_base_pay=InpsSicknessBase(Decimal(1989), Decimal(0)),
    )

    assert cents(run_tlc(7, events=(leave,)), "sanita_tlc") == {"sanita_tlc": "60.00"}


@pytest.mark.parametrize(
    ("year", "sector", "worker", "employer"),
    [
        (2026, TaxSector.INDUSTRIA, "2.98", "5.97"),
        (2027, TaxSector.INDUSTRIA, "5.16", "10.32"),
    ],
)
def test_the_solidarity_fund_inside_the_cigo(
    year: int, sector: TaxSector, worker: str, employer: str
) -> None:
    """0.15% and 0.30% of 1,989, then 0.25% and 0.50% of 2,064."""
    result = run_tlc(year=year, employer={"inps_sector": sector})
    paid = {c.name: str(c.amount) for c in result.contribution_breakdown.components}

    assert paid["solidarity_fund_employee"] == worker
    assert paid["solidarity_fund_employer"] == employer


@pytest.mark.parametrize(("year", "worker"), [(2026, "8.29"), (2027, "10.67")])
def test_the_solidarity_fund_outside_the_cigo(year: int, worker: str) -> None:
    """A third of 1.25% of 1,989, then a third of 1.55% of 2,064."""
    result = run_tlc(year=year, employer={"inps_sector": TaxSector.TERZIARIO})
    paid = {c.name: str(c.amount) for c in result.contribution_breakdown.components}

    assert paid["non_ivs_employee"] == worker
