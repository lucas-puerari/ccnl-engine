"""Turismo art. 162 c. 4-6, 2010 text p. 143: the Fon.Te. contributions.

"0,55% ... della retribuzione utile per il computo del TFR a carico del
lavoratore" and "0,55% ... a carico del datore di lavoro"; c. 6: the worker
"potrà ... elevare" the contribution.  The Fon.Te. table of the CCNL
(https://fondofonte.it/wp-content/uploads/2022/06/Allegato-1-info-tab-contribuzione.pdf)
still lists 0,55% and 0,55%.  Level 4, June 2026, TFR base 1695.69:
- each side 1695.69 x 0.55% = 9.33; INPS solidarity 10% of 9.33 = 0.93;
- the whole TFR to the fund: 1695.69 / 13.5 = 125.61 less the 0.50% IVS
  of 1696 (8.48) = 117.13;
- a worker raising the share to 2% pays 33.91, the employer still 9.33;
- a share below 0.55% is refused;
- c. 4: "una quota una tantum [...] da versarsi all'atto dell'iscrizione,
  pari a euro 15,50 di cui euro 11,88 a carico dell'azienda e euro 3,62 a
  carico del lavoratore" (the Fon.Te. instructions of 28 November 2025, p.
  11, set the same): in the month of joining 9.33 + 11.88 = 21.21 and 9.33 +
  3.62 = 12.95, solidarity 2.12; in the minor hotels, on 1688.98, 9.29 +
  11.88 = 21.17 and 12.91, solidarity 2.12.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _june(
    employee_rate: Decimal,
    enrolled_on: date | None = None,
    ccnl_id: str = "turismo-federalberghi",
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 26),
            ccnl_id=ccnl_id,
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            pension_fund=PensionFundEnrolment(
                "FONTE", employee_rate, tfr_to_fund=True, enrolled_on=enrolled_on
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _amounts(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.removesuffix("_2026-06-regular"): i.amount
        for i in result.pay_items
        if i.item_id.startswith(("pension_", "tfr_"))
    }


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("rate", "employee"),
    [(Decimal("0.0055"), Decimal("9.33")), (Decimal("0.02"), Decimal("33.91"))],
    ids=["minimum", "raised-to-2"],
)
def test_the_fonte_contributions(rate: Decimal, employee: Decimal) -> None:
    """0.55% of the employer, the worker's share, the TFR to the fund."""
    assert _amounts(_june(rate)) == {
        "pension_fund_employee": employee,
        "pension_fund_employer": Decimal("9.33"),
        "pension_solidarity": Decimal("0.93"),
        "tfr": Decimal("117.13"),
    }


@pytest.mark.census("turismo-federalberghi")
def test_a_share_below_the_minimum_is_refused() -> None:
    """The worker contributes at least 0.55%."""
    with pytest.raises(InvalidInputError):
        _june(Decimal("0.005"))


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("ccnl_id", "employer", "employee"),
    [
        ("turismo-federalberghi", Decimal("21.21"), Decimal("12.95")),
        ("turismo-federalberghi-alberghi-minori", Decimal("21.17"), Decimal("12.91")),
    ],
    ids=["turismo-federalberghi", "turismo-federalberghi-alberghi-minori"],
)
def test_the_enrolment_fee_in_the_month_of_joining(
    ccnl_id: str, employer: Decimal, employee: Decimal
) -> None:
    """11.88 of the firm and 3.62 of the worker, once."""
    joined = _amounts(_june(Decimal("0.0055"), date(2026, 6, 10), ccnl_id))
    assert joined["pension_fund_employer"] == employer
    assert joined["pension_fund_employee"] == employee
    assert joined["pension_solidarity"] == Decimal("2.12")

    before = _amounts(_june(Decimal("0.0055"), date(2026, 5, 11), ccnl_id))
    assert before["pension_fund_employer"] == employer - Decimal("11.88")
    assert before["pension_fund_employee"] == employee - Decimal("3.62")
