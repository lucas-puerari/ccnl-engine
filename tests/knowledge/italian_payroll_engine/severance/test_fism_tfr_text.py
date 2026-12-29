"""FISM art. 93 (pp. 56-57): the TFR.

"una quota pari e comunque non superiore all'importo della retribuzione dovuta per
l'anno stesso divisa per 13,5", with the months of more than fifteen days, the pay due
in a sickness, an injury and a maternity, 1.5% and 75% of the ISTAT index, and an
advance of up to 70% after eight years.

Level VI hired in January 2016 who leaves on 31 January 2026: 1,721.55 with the
salario di anzianità, 143.47 of 13th, 165.53 of ferie and 22.07 of art. 65, 2,052.62:
/ 13.5 = 152.05, less 0.50% of 2,053.00 = 141.78.  Of the 15,000.00 accrued 7,000.00
were advanced: 8,000.00 are left and grow by 29.04 less 17%, 24.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    MaternityLeaveEvent,
    SicknessEpisode,
    TerminationTFREvent,
    WorkEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    TfrFundBalance,
)
from tests.knowledge.italian_payroll_engine.fism_cases import item, school

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("scuole-materne-fism")

_HIRED, _END = date(2016, 1, 1), date(2026, 1, 31)
_FIRST, _LAST = date(2026, 3, 1), date(2026, 3, 31)


def _base(result: PeriodResult) -> object:
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    return tfr.inputs["base"]


def test_the_fund_grows_and_is_paid_less_the_advance() -> None:
    """8,000.00 + 141.78 + 24.10."""
    fund = TfrFundBalance(
        2025,
        Decimal(8000),
        revaluations=Decimal(1000),
        advances=Decimal(7000),
        advances_taxable=Decimal(6400),
        advances_tax=Decimal(1472),
    )
    period = EmploymentPeriod(
        _HIRED, _END, TerminationCause.RESIGNATION, just_cause=False
    )
    result = school(
        TerminationTFREvent(_END), month=1, employment_period=period, tfr_fund=fund
    )

    assert _base(result) == Decimal("2052.62")
    assert item(result, "evt0") == Decimal("8165.88")


@pytest.mark.parametrize(
    "event",
    [
        SicknessEpisode("ill", _FIRST, _LAST),
        WorkInjuryEvent(_FIRST, _LAST),
        MaternityLeaveEvent(_FIRST, _LAST),
    ],
    ids=["sickness", "injury", "maternity"],
)
def test_a_month_of_absence_counts_the_pay_due(event: WorkEvent) -> None:
    """The whole month is in the base."""
    assert _base(school(event)) == Decimal("1659.55")
