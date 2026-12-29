"""Pubblici esercizi and ristorazione collettiva: the Fon.Te. enrolment fee.

CCNL of 8 February 2018, art. 185 c. 3 (PDF p. 129): "una quota una tantum,
non utile ai fini pensionistici, da versarsi all'atto dell'iscrizione, pari a
euro 15,50 di cui euro 11,88 a carico dell'azienda e euro 3,62 a carico del
lavoratore"; the operating instructions of the fund of 28 November 2025
(p. 11) charge the same split.  Art. 185 c. 1 names the fund for every
sector of the CCNL.

Level 4 in 2026, 1652.69 a month until June in the pubblici esercizi and in
the ristorazione collettiva, Fon.Te. 0.55% on each side: 9.09 (1652.69 x
0.0055 = 9.0898).  The month of joining: employer 9.09 + 11.88 = 20.97,
worker 9.09 + 3.62 = 12.71.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PensionFundEnrolment,
    Permanent,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CCNLS = [
    pytest.param(ccnl_id, marks=pytest.mark.census(ccnl_id), id=ccnl_id)
    for ccnl_id in (
        "pubblici-esercizi-fipe-angem",
        "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
    )
]


def _run(ccnl_id: str, month: int, enrolled_on: date | None) -> PeriodResult:
    return regular_period(
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code="4",
            seniority=new_hire(),
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            pension_fund=PensionFundEnrolment(
                "FONTE", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=enrolled_on
            ),
        ),
        month=month,
    )


def _shares(result: PeriodResult) -> tuple[Decimal, Decimal]:
    def total(account: str) -> Decimal:
        return sum(
            (e.amount for e in result.ledger_entries if e.account == account),
            Decimal(0),
        )

    return total("pension_fund_employer"), total("pension_fund_employee")


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_the_fee_falls_in_the_month_of_joining_alone(ccnl_id: str) -> None:
    """Joined on 12 March: 20.97 and 12.71 in March, 9.09 each in April."""
    joined = date(2026, 3, 12)
    assert _shares(_run(ccnl_id, 3, joined)) == (Decimal("20.97"), Decimal("12.71"))
    assert _shares(_run(ccnl_id, 4, joined)) == (Decimal("9.09"), Decimal("9.09"))


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_the_month_of_hiring_asks_for_the_day_of_joining(ccnl_id: str) -> None:
    """January, the hiring: without the day the fee is a missing fact."""
    blocked = {(i.code, i.fact) for i in _run(ccnl_id, 1, None).issues if i.blocks}
    assert ("pension_fund_enrolled_on_unknown", "enrolled_on") in blocked
