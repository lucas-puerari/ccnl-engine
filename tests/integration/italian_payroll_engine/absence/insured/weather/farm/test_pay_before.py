"""The CISOA of a farm on the pay of the month before (INPS sheet), Area 2.

June 2026: 1,432.17 a month, 55.08 a day; May 1,364.33, 52.47 a day.  x 14/12 x
80% x 94.16% = 48.41 and 46.11.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.weather.farm.handlers import (
    PAY_BEFORE_UNKNOWN,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    agri_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.decision.models import CalculationIssue

D = Decimal


def _run(month: int, before: str | None = None) -> PeriodResult:
    stop = WeatherStopEvent(
        (WeatherStopDay(date(2026, month, 10), D("6.5")),),
        days_in_year=0,
        daily_pay_before=None if before is None else D(before),
    )
    return agri_run(stop, month=month)


def _asked(result: PeriodResult) -> list[CalculationIssue]:
    return [i for i in result.issues if i.code == PAY_BEFORE_UNKNOWN]


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_month_after_a_rise_is_measured_on_the_one_before() -> None:
    """The advance alone moves: the deduction and the share of the CCNL do not."""
    unknown, stated = posted(_run(6)), posted(_run(6, "52.47"))
    keys = ("evt0_days", "evt0_inps", "evt0_top_up")
    assert [unknown[k] for k in keys] == [D("55.08"), D("48.41"), D("5.51")]
    assert [stated[k] for k in keys] == [D("55.08"), D("46.11"), D("5.51")]


def test_the_pay_is_asked_for_after_a_rise_only() -> None:
    """In June, when it is not stated."""
    (issue,) = _asked(_run(6))
    assert issue.code == "farm_stop_pay_before_unknown"
    assert issue.message == (
        "INPS measures the CISOA on the pay of the month before, when the minimo was "
        "another: the pay of this month is used; set WeatherStopEvent.daily_pay_before"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == "weather_stop"
    assert (issue.cause, issue.fact) == (IssueCause.FACT, "daily_pay_before")
    assert _asked(_run(6, "52.47")) == []
    assert _asked(_run(3)) == []
    assert _asked(_run(7)) == []


def test_a_building_site_refuses_it() -> None:
    """The integration of ANCE is by the hour."""
    stop = WeatherStopEvent(
        (WeatherStopDay(date(2026, 3, 10), D(8)),), daily_pay_before=D(50)
    )
    with pytest.raises(InvalidInputError, match="CISOA of a farm") as error:
        building_payslip("edilizia-ance 3 operaio", hours=168, events=(stop,))
    assert error.value.field == "WeatherStopEvent.daily_pay_before"
