"""Commercio art. 53: the ROL of a worker whose apprenticeship has ended.

2026 text, art. 53 (PDF p. 75): the further hours of art. 161 "verranno
riconosciute in misura pari al 50% decorso un periodo pari alla metà della
durata del contratto e in misura pari al 100% dal termine del periodo di
apprendistato".  Art. 161 alone would give a worker hired since March 2011
50% after two years and 100% after four, counted from the first hire.

Level 4, hired on 1 March 2023, training until 28 February 2026, 20
employees (72 further hours a year, 6 a month):
- February 2026, second half of the apprenticeship: 50%, 3 hours;
- March 2026, the apprenticeship over: 100%, 6 hours, not the 3 of the
  art. 161 ramp at 36 months that a worker hired on 1 March 2023 on an
  ordinary contract accrues.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.support import regular_period

_HIRED = date(2023, 3, 1)


def _rol(month: int, contract: Apprentice | Permanent) -> Decimal:
    result = regular_period(
        month=month,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            contract_type=contract,
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
    )
    (balance,) = (
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.ROL
    )
    return Decimal(balance.accrued_twelfths) / 12


def _apprentice(months: int) -> Apprentice:
    return Apprentice(
        months_elapsed=months,
        track="livelli_2_5",
        training_ends_on=date(2026, 2, 28),
        hired_on_unemployment_benefit=False,
    )


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("month", "contract", "hours"),
    [
        (2, _apprentice(35), Decimal(3)),
        (3, _apprentice(36), Decimal(6)),
        (3, Permanent(), Decimal(3)),
    ],
    ids=["second-half", "apprenticeship-over", "ordinary-hire"],
)
def test_the_rol_of_the_month(
    month: int, contract: Apprentice | Permanent, hours: Decimal
) -> None:
    """50% in the second half, 100% once trained, 50% by art. 161."""
    assert _rol(month, contract) == hours
