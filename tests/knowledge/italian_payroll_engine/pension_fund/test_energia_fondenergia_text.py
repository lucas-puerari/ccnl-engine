"""Fondenergia on the CCNL Energia e Petrolio, Parte X (27 July 2026, pp. 2-3).

"Le aliquote contributive da computarsi sulla retribuzione utile per il
calcolo del T.F.R": the employer 2.725% for a worker with INPS contributions
before 1 January 1996, 2.775% for any other, the worker 2%; the enrolment
costs 15.00 EUR, 12.00 to the company and 3.00 to the worker.

Level 4-1 in May 2026: 2596.61 minimum + 53.39 C.R.E.A. = 2650.00.  The
51.00 E.D.R. IPCA stays out: art. 34 point 2 gives it no effect on the TFR.

- 2.775% = 73.5375 -> 73.54, 2.725% = 72.2125 -> 72.21, worker 53.00,
  solidarity 7.35 and 7.22;
- April carries the fee of a worker who joined in March: 85.54 and 56.00,
  solidarity 8.55.
"""

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)

pytestmark = pytest.mark.census("energia-petrolio-confindustria")

_MEMBER = ("energia-petrolio-confindustria", "4-1", ("FONDENERGIA", "0.02"))
_JOINED = date(2026, 3, 10)
_UNKNOWN = "pension_fund_first_insurance_unknown"


@pytest.mark.parametrize(
    ("first_insured", "employer", "solidarity", "unknown"),
    [
        (date(1995, 12, 31), "72.21", "7.22", False),
        (date(1996, 1, 1), "73.54", "7.35", False),
        (None, "73.54", "7.35", True),
    ],
    ids=["before_1996", "from_1996", "not_stated"],
)
def test_the_employer_share_follows_the_first_insurance(
    first_insured: date | None, employer: str, solidarity: str, unknown: bool
) -> None:
    """Five hundredths of a point more for a worker insured from 1996."""
    result = member_run(*_MEMBER, 5, _JOINED, first_insured=first_insured)
    assert posted(result) == shares(employer, "53.00", solidarity)
    assert (_UNKNOWN in {i.code for i in result.issues}) is unknown


def test_the_fee_is_paid_with_the_first_contribution() -> None:
    """12.00 and 3.00 EUR in the month after the enrolment."""
    result = member_run(*_MEMBER, 4, _JOINED, first_insured=date(2000, 1, 1))
    assert posted(result) == shares("85.54", "56.00", "8.55")


def test_the_tfr_alone_owes_no_share_and_asks_no_first_insurance() -> None:
    """Without the worker's share the company owes none."""
    tfr_only = ("FONDENERGIA", "0")
    result = member_run(*_MEMBER[:2], tfr_only, 5, _JOINED)
    assert posted(result) == (Decimal(0), Decimal(0), Decimal(0))
    assert _UNKNOWN not in {i.code for i in result.issues}
