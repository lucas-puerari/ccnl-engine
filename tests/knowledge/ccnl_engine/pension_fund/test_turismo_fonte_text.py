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
- a share below 0.55% is refused.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.pension_fund.inputs import PensionFundEnrolment
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId


def _june(employee_rate: Decimal) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 26),
            ccnl_id="turismo-federalberghi",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            pension_fund=PensionFundEnrolment("FONTE", employee_rate, tfr_to_fund=True),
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
