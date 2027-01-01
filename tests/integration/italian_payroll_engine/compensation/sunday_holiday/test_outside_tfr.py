"""The holiday quota on an element of the worker the TFR leaves out.

The quota is measured on the whole monthly pay; its part on the element stays
out of the TFR base, as the element itself.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, IndividualElement
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(
    ccnl: tuple[str, str], month: PeriodId, started: date, *elements: IndividualElement
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=month,
            payment_date=date(month.year, month.month, 27),
            ccnl_id=ccnl[0],
            level_code=ccnl[1],
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            employment_period=EmploymentPeriod(started),
            individual_elements=elements,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _base(result: PeriodResult) -> Decimal:
    (found,) = (d for d in result.decisions if d.reason_code == "accrued")
    return Decimal(found.inputs["base"])


_CONFAPI = (("metalmeccanico-confapi", "4"), PeriodId(2027, 4))
_CERAMICA = (("ceramica-industria-confindustria", "D1"), PeriodId(2026, 8))


@pytest.mark.parametrize(
    ("case", "started", "monthly", "quota"),
    [
        (_CONFAPI, date(2020, 1, 1), "260.00", "10.00"),
        (_CERAMICA, date(2020, 1, 1), "173.00", "8.00"),
        (_CERAMICA, date(2026, 1, 2), "173.00", "8.00"),
    ],
    ids=["25-april-on-a-sunday", "ex-4-november", "ex-4-november-part-year"],
)
def test_the_quota_on_the_element_is_out_of_the_tfr(
    case: tuple[tuple[str, str], PeriodId], started: date, monthly: str, quota: str
) -> None:
    """260.00 / 26 and 173.00 x 8 / 173: paid, and not in the TFR base."""
    ccnl, month = case

    def run(*, tfr: bool) -> PeriodResult:
        element = IndividualElement(
            "element", Decimal(monthly), absorbable=False, tfr_relevant=tfr
        )
        return _run(ccnl, month, started, element)

    without = _run(ccnl, month, started)
    outside, inside = run(tfr=False), run(tfr=True)
    more = Decimal(monthly) + Decimal(quota)

    assert outside.period_gross == inside.period_gross
    assert abs(outside.period_gross - without.period_gross - more) <= Decimal("0.01")
    assert abs(_base(outside) - _base(without)) <= Decimal("0.01")
    assert abs(_base(inside) - _base(without) - more) <= Decimal("0.01")
