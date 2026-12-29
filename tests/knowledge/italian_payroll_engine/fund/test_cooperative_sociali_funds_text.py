"""Cooperative sociali: Previdenza Cooperativa, the health fund, the service fee.

CCNL 2023-2025, Legacoopsociali edition (sha256
3ed1d09098959f8b7fb50da86d4f6f1bf3a22023bf1d8852614899ed88919440), PDF pages.

- Art. 86 (p. 113): "un'aliquota pari all'1,5%" of the TFR base from the
  employer, 1% at least from the worker; 10 euro once "All'atto del primo
  versamento contributivo successivo all'adesione", and the contributions run
  "dal mese di presentazione della domanda".  A new employer goes on "senza
  obbligo di versamento della quota d'iscrizione" (p. 114).  C1, 1,545.21:
  23.18 and 15.45; 10% of solidarity on the share of the employer.
- Art. 87 (p. 114): 5 euro a month, "ulteriori 5 €" from January 2025.
- Disposizione finale (p. 116): 0.1% of the gross pay, 0.015% for the members
  of Federsolidarietà, 0.02% for those of Legacoopsociali and AGCI.  C1 with a
  scatto, 1,563.80; the 14th 781.90.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun, PeriodResult
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)

pytestmark = pytest.mark.census("cooperative-sociali")

_CCNL, _FUND = "cooperative-sociali", ("PREVIDENZA_COOPERATIVA", "0.01")


def _run(*funds: str, fourteenth: bool = False) -> PeriodResult:
    month = 6 if fourteenth else 3
    return commercio_run(
        month=month,
        run=PayrollRun.fourteenth(2026, 6) if fourteenth else None,
        ccnl_id=_CCNL,
        level_code="C1",
        employment_period=EmploymentPeriod(date(2023, 9, 1)),
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset(funds)
        ),
    )


@pytest.mark.parametrize(
    ("hired", "enrolled", "expected"),
    [
        (date(2024, 9, 1), date(2026, 3, 10), ("33.18", "15.45", "3.32")),
        (date(2024, 9, 1), date(2026, 2, 10), ("23.18", "15.45", "2.32")),
        (date(2026, 3, 1), date(2020, 5, 1), ("23.18", "15.45", "2.32")),
    ],
    ids=["month-of-the-enrolment", "month-after", "enrolled-with-the-former-employer"],
)
def test_the_pension_fund_and_its_fee(
    hired: date, enrolled: date, expected: tuple[str, ...]
) -> None:
    """March 2026: the whole TFR goes to the fund."""
    result = member_run(_CCNL, "C1", _FUND, 3, enrolled, hired=hired)

    assert posted(result) == shares(*expected)
    assert [q.amount for q in result.closing_state.accrual.tfr_quotas] == [Decimal(0)]


def test_the_health_fund() -> None:
    """10.00 from the employer, 1.00 of solidarity, nothing in the 14th."""
    assert amounts(_run("sanita_integrativa"), "sanita_integrativa") == [
        Decimal("10.00"),
        Decimal("1.00"),
    ]
    assert amounts(_run(fourteenth=True), "sanita_integrativa") == []


@pytest.mark.parametrize(
    ("fund", "month", "fourteenth"),
    [
        ("servizio_contrattuale", "1.56", "0.78"),
        ("servizio_contrattuale_federsolidarieta", "0.23", "0.12"),
        ("servizio_contrattuale_legacoop_agci", "0.31", "0.16"),
    ],
)
def test_the_service_contribution_when_the_employer_names_it(
    fund: str, month: str, fourteenth: str
) -> None:
    """On each pay, by the association; the worker's net is unchanged."""
    named = _run("sanita_integrativa", fund)

    assert amounts(named, "servizio") == [Decimal(month)]
    assert amounts(_run(fund, fourteenth=True), "servizio") == [Decimal(fourteenth)]
    assert amounts(_run("sanita_integrativa"), "servizio") == []
    assert named.period_net == _run("sanita_integrativa").period_net
