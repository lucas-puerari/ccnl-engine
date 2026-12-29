"""Pulizia artigianato: EBNA, SAN.ARTI., Fon.Te. and the pay in their place.

- Art. 7 of the renewal of 27 October 2022 (pp. 4-6) and the inter-confederal
  agreement of 17 December 2021: 11.65 a month to EBNA and 10.42 to SAN.ARTI.; the
  firm outside pays the worker 30.00 a month (E.A.R.) and 25.00 (art. 18, p. 7), for
  thirteen months.
- INPS takes 10% of the EBNA share that goes to assistance, 3.1359% of it, and of
  the SAN.ARTI. one.
- Art. 32 of the CCNL of 18 September 2014 (pp. 18-19): 1% a side of the tabellare
  to the pension fund, 13.05 at level 5.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    PensionFundEnrolment,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_ID = "pulizia-artigianato-confartigianato"


def _run(*funds: str, **worker: Any) -> PeriodResult:  # noqa: ANN401
    firm = EmployerProfile(headcount=Headcount(20), contractual_funds=frozenset(funds))
    return commercio_run(ccnl_id=_ID, level_code="5", employer=firm, **worker)


def _paid(result: PeriodResult) -> Decimal:
    account = AccountKind.BILATERAL_FUND_EMPLOYER
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


@pytest.mark.parametrize(
    ("funds", "paid", "gross"),
    [
        (("ebna", "sanarti"), "22.07", "1444.26"),
        (("ebna",), "11.65", "1469.26"),
        (("sanarti",), "10.42", "1474.26"),
        ((), "0", "1499.26"),
    ],
    ids=["both", "no-sanarti", "no-ebna", "neither"],
)
def test_the_funds_or_the_pay_in_their_place(
    funds: tuple[str, ...], paid: str, gross: str
) -> None:
    """11.65 and 10.42 to the funds, or 30.00 and 25.00 to the worker."""
    result = _run(*funds)

    assert abs(_paid(result)) == Decimal(paid)
    assert result.period_gross == Decimal(gross)


def test_the_tredicesima_of_a_firm_outside() -> None:
    """1,381.09 and both amounts for the thirteenth month."""
    result = _run(run=PayrollRun.thirteenth(2026, 12), month=12)

    assert result.period_gross == Decimal("1436.09")


@pytest.mark.parametrize(
    ("ends", "paid"), [(date(2026, 12, 31), "22.07"), (date(2026, 12, 30), "11.65")]
)
def test_the_fixed_terms_of_twelve_months(ends: date, paid: str) -> None:
    """SAN.ARTI. enrols a fixed term of twelve months, not of less."""
    result = _run(
        "ebna",
        "sanarti",
        contract_type=FixedTerm(),
        employment_period=EmploymentPeriod(date(2026, 1, 1), ends),
    )

    assert abs(_paid(result)) == Decimal(paid)


@pytest.mark.parametrize(
    ("headcount", "firm", "worker"), [(15, "6.80", "2.27"), (16, "11.33", "3.78")]
)
def test_the_wage_integration_fund(headcount: int, firm: str, worker: str) -> None:
    """FSBA: 0.60% to fifteen employees and 1% above, a quarter withheld.

    On the INPS base, raised to the 1,511 of the minimum daily pay of 2026.
    """
    employer = EmployerProfile(
        headcount=Headcount(headcount), contractual_funds=frozenset({"ebna", "sanarti"})
    )
    result = commercio_run(ccnl_id=_ID, level_code="5", employer=employer)
    found = {c.name: c.amount for c in result.contribution_breakdown.components}

    assert found["solidarity_fund_employer"] == Decimal(firm)
    assert found["solidarity_fund_employee"] == Decimal(worker)


def test_one_percent_a_side_to_the_pension_fund() -> None:
    """1,304.97 x 1% = 13.05, and 10% of it to INPS."""
    result = _run(
        "ebna",
        "sanarti",
        pension_fund=PensionFundEnrolment("FONTE", Decimal("0.01"), tfr_to_fund=True),
    )

    assert amounts(result, "pension_fund_employee") == [Decimal("13.05")]
    assert amounts(result, "pension_fund_employer") == [Decimal("13.05")]
    assert amounts(result, "pension_solidarity") == [Decimal("1.31")]
