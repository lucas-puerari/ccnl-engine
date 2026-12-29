"""Building crafts, impiegati: marriage, higher category, holidays, dues and TFR.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.
Level 5 in 2026: 1,646.04 + 522.91 + 10.33 = 2,179.28 a month; level 6, 1,975.08 +
529.11 + 10.33 = 2,514.52.

- Art. 47 (p. 83): a week of 40 hours of five days, 173 a month (art. 48, p. 85):
  eight hours unpaid take 2,168.95 / 173 x 8 off, the 10.33 of the EDR kept;
- art. 59 (p. 89): the days in a higher category at the pay of that category;
- art. 61 (pp. 90-91): a holiday on a Sunday pays 1/25 more, 87.17; art. 47 (p. 84)
  the same for 4 November;
- art. 68 (p. 95): fifteen days for the marriage at the whole pay;
- art. 70 (p. 96): 2,179.28 / 13.5 = 161.43, less the 0.50% of L. 297/1982 on 2,179,
  10.90; the tredicesima and the premio annuo enter it whole, the overtime does not;
- art. 76 (p. 99): the dues of a delegation come off the net.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.events import AbsenceEvent, OvertimeEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_FIFTH = "edilizia-artigianato-cna 5 impiegato"
_MONTH = Decimal("2179.28")
_OVERTIME = OvertimeEvent(event_date=date(2026, 3, 10), hours=Decimal(10))


def test_the_hour_of_the_week_of_forty() -> None:
    """A day of eight hours is 8/173 of the month without the EDR."""
    day = AbsenceEvent(date(2026, 3, 3), Decimal(8), no_pay_due=True)
    result = building_payslip(_FIFTH, events=(day,))
    assert result.unpaid_absence_deduction == Decimal("100.30")


def test_the_marriage_leaves_the_month_whole() -> None:
    """The caller leaves the fifteen days out: nothing is taken off."""
    result = building_payslip(_FIFTH, 5)
    assert result.period_gross == _MONTH
    assert result.unpaid_absence_deduction == 0


def test_the_days_in_a_higher_category() -> None:
    """Nine of the 22 days of March at level 6: 335.24 x 9 / 22 more."""
    segments = (
        MonthSegment(date(2026, 3, 1), "5"),
        MonthSegment(date(2026, 3, 10), "6"),
        MonthSegment(date(2026, 3, 21), "5"),
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="edilizia-artigianato-cna",
            level_code="5",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 5, 1), None),
            month_segments=segments,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert result.period_gross == Decimal("2316.42")


@pytest.mark.parametrize(
    ("month", "quotas"),
    [
        (8, {}),
        (11, {"sunday_holiday": "87.17", "ex_november_fourth": "87.17"}),
    ],
    ids=["august", "november"],
)
def test_the_holidays_of_a_sunday(month: int, quotas: dict[str, str]) -> None:
    """15 August is a Saturday in 2026, 1 November a Sunday."""
    paid = {
        i.item_id.split("_2026")[0]: str(i.amount)
        for i in building_payslip(_FIFTH, month).pay_items
        if "november" in i.item_id or "holiday" in i.item_id
    }
    assert paid == quotas


def test_the_dues_of_a_delegation() -> None:
    """20.00 a month signed by the worker come off the net alone."""
    plain, delegated = building_payslip(_FIFTH), building_payslip(_FIFTH, dues="20.00")
    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - Decimal("20.00")


@pytest.mark.parametrize(
    ("run", "event", "quota"),
    [
        (None, None, "150.53"),
        (PayrollRun.thirteenth(2026, 12), None, "150.53"),
        (PayrollRun.fourteenth(2026, 6), None, "150.53"),
        (None, _OVERTIME, "149.68"),
    ],
    ids=["month", "tredicesima", "premio_annuo", "overtime"],
)
def test_the_tfr_of_the_list_of_art_70(
    run: PayrollRun | None, event: WorkEvent | None, quota: str
) -> None:
    """A month over 13.5 less the 0.50%; 169.25 of overtime take 0.85 more off."""
    month = 3 if run is None else run.month
    result = building_payslip(
        _FIFTH,
        month,
        run=run,
        events=() if event is None else (event,),
    )
    assert tfr_quota(result) == Decimal(quota)
