"""Art. 43-44, FLAI 2022-2025 PDF pp. 48-49: two distinct wage tables.

At a stated contractual hourly wage of EUR 10, two overtime hours cost
EUR 25.00 (agricultural) or EUR 25.80 (floriculture). Eight ordinary
holiday hours add EUR 28.00 or EUR 32.00; eight ordinary night hours
add EUR 32.00 or EUR 38.40. The ordinary hour is separate from its premium.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")


@pytest.mark.parametrize(
    ("subsector", "month", "overtime", "holiday", "night"),
    [
        ("agricoli", 3, "25.00", "24.17", "27.62"),
        ("florovivaisti", 6, "25.80", "29.70", "35.64"),
    ],
)
def test_period_routes_all_three_events(
    subsector: str, month: int, overtime: str, holiday: str, night: str
) -> None:
    """March agricultural Area 1: EUR 1458.61 / 169, 8h at 35/40%.

    June floriculture Area 1, 9.28033 x 169 a month and back to the hour:
    8 x 9.28033 x .40 = EUR 29.70, x .48 = EUR 35.64.
    The event explicitly states EUR 10/hour for its two overtime hours.
    Provincial wages may differ from the national fallback.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(5), subsector=subsector),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="operai-agricoli-florovivaisti",
            level_code="Area1",
            opening_state=PeriodState.zero(),
            events=(
                OvertimeEvent(date(2026, month, 10), Decimal(2), Decimal(10)),
                HolidayWorkEvent(date(2026, month, 19), hours=Decimal(8)),
                NightShiftEvent(date(2026, month, 20), hours=Decimal(8)),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    amounts = {
        decision.capability: decision.amount
        for decision in result.decisions
        if decision.reason_code
        in {
            "ccnl_overtime_band_applied",
            "ccnl_supplement_applied",
        }
    }
    assert amounts == {
        "overtime": Decimal(overtime),
        "holiday_work": Decimal(holiday),
        "night_work": Decimal(night),
    }


@pytest.mark.parametrize(
    ("level", "floor", "premium"),
    [
        ("Area1", "9.28033", "29.70"),
        ("Area2", "8.50259", "27.21"),
        ("Area3", "7.9876", "25.56"),
    ],
)
def test_signed_floriculture_hourly_floor(level: str, floor: str, premium: str) -> None:
    """June Annex 1: 8 holiday hours x printed hourly floor x 40%.

    Area 1: 8 x 9.28033 x .40 = 29.70; Area 2: 27.21;
    Area 3: 25.56, each rounded to cents. The month is the hour x 169.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(5), subsector="florovivaisti"),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 27),
            ccnl_id="operai-agricoli-florovivaisti",
            level_code=level,
            opening_state=PeriodState.zero(),
            events=(HolidayWorkEvent(date(2026, 6, 19), hours=Decimal(8)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    decision = next(
        d for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    )
    assert decision.amount == Decimal(premium)
    rate = Decimal(str(decision.inputs["hourly_base_rate"]))
    assert abs(rate - Decimal(floor)) < Decimal("0.0001")


def test_floriculture_overtime_derives_hourly_floor() -> None:
    """Two June Area 1 hours: 2 x EUR 9.28033 x 1.29 = EUR 23.94.

    An unstated overtime hourly rate must use the floriculture table,
    not agricultural monthly EUR 1533 / 169.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(5), subsector="florovivaisti"),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 27),
            ccnl_id="operai-agricoli-florovivaisti",
            level_code="Area1",
            opening_state=PeriodState.zero(),
            events=(OvertimeEvent(date(2026, 6, 10), Decimal(2)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    decision = next(
        d for d in result.decisions if d.reason_code == "ccnl_overtime_band_applied"
    )
    assert decision.amount == Decimal("23.94")


def test_earlier_floriculture_hourly_floor() -> None:
    """Area 1, March 2026: the 2025 Tabella n. 2, never 1458.61 / 169.

    Accordo of 27/10/2023: 8 x 8.83 x .40 = 28.26.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(5), subsector="florovivaisti"),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="operai-agricoli-florovivaisti",
            level_code="Area1",
            opening_state=PeriodState.zero(),
            events=(HolidayWorkEvent(date(2026, 3, 19), hours=Decimal(8)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    decision = next(
        d for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    )
    assert decision.inputs["hourly_base_rate"] == Decimal("8.83")
    assert decision.amount == Decimal("28.26")
