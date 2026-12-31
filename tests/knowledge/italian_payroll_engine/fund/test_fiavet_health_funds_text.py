"""FIAVET health funds: Fondo EST (art. 161) and Qu.A.S. (art. 139).

- Fondo EST, permanent workers other than the quadri: "12,00 euro mensili,
  per dodici mensilità, di cui 10 euro mensili a carico del datore di lavoro
  e di 2 euro mensili a carico del lavoratore. A decorrere da gennaio 2027,
  il contributo obbligatorio a favore del Fondo e incrementato di 3 euro
  mensili a carico del datore di lavoro" (renewal of 26 July 2024, pp.
  31-32). A firm that does not pay owes "un elemento distinto della
  retribuzione non assorbibile di importo pari ad euro 16,00 lordi, da
  corrispondere per 14 mensilità" (2019 text, art. 161 c. 12, p. 63).
- Qu.A.S., quadri: 340 EUR a year from the employer, 20 more from 2025 and 20
  more from 2026, and 50 from the quadro (renewal, p. 28).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.results import AccountKind

pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")

_HIRED = date(2025, 1, 1)


def _run(funds: frozenset[str], year: int = 2026) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=date(year, 3, 27),
            employment=Employment(
                ccnl_id="agenzie-viaggio-fiavet",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10), contractual_funds=funds),
        )
    )


def _posted(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


@pytest.mark.parametrize(("year", "employer"), [(2026, "10.00"), (2027, "13.00")])
def test_fondo_est_paid_posts_both_shares(year: int, employer: str) -> None:
    """10 EUR from the employer, 13 from 2027; 2 EUR from the worker."""
    result = _run(frozenset({"fondo_est"}), year)
    assert _posted(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal(employer)
    assert _posted(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal("2.00")


def test_fondo_est_unpaid_owes_the_element() -> None:
    """Omitting both funds owes EUR 16 for EST and EUR 1640.69 x .006 for EBNT."""
    result = _run(frozenset())
    elements = {
        i.item_id.split("_element")[0]: i.amount
        for i in result.pay_items
        if "_element" in i.item_id
    }
    assert elements == {
        "allowance_fondo_est": Decimal("16.00"),
        "allowance_ebnt": Decimal("9.84"),
    }


def test_quas_rates_of_art_139() -> None:
    """340, 360 in 2025, 380 in 2026 from the employer; 50 from the quadro."""
    funds = {
        f.code: f for f in load_ccnl("agenzie-viaggio-fiavet").parameters.health_funds
    }
    quas = funds["quas"]
    assert quas.levels == frozenset({"QA", "QB"})
    assert quas.employer is not None
    assert quas.employer.annual is not None
    assert quas.employer.annual.value_at(date(2024, 6, 1)) == Decimal(340)
    assert quas.employer.annual.value_at(date(2025, 6, 1)) == Decimal(360)
    assert quas.employer.annual.value_at(date(2026, 6, 1)) == Decimal(380)
    assert quas.employee is not None
    assert quas.employee.annual is not None
    assert quas.employee.annual.value_at(date(2026, 6, 1)) == Decimal(50)
