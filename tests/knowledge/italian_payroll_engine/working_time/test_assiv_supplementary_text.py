"""2013 art. 61, PDF pp. 49-50: immediate 38% settlement.

At level 4 in April 2026 the hourly minimum is 1468.88 / 173.
Two part-time supplementary hours with immediate accrual settlement cost
1468.88 / 173 x 2 x 1.38 = EUR 23.43. The additional 50% above 120
supplementary hours annually adds 50% to the hourly pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, IndividualElement
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_two_supplementary_hours_with_immediate_settlement() -> None:
    """The two hours and their 38% settlement total EUR 23.43."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(
                OvertimeEvent(
                    date(2026, 4, 8), Decimal(2), kind=OvertimeKind.SUPPLEMENTARY
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal("23.43")


def test_two_hours_after_the_yearly_120() -> None:
    """Art. 61 p. 50: two hours at 38% plus 50% cost EUR 31.92.

    EUR 1,468.88 / 173 x 2 x 1.88 rounds to EUR 31.92.
    The timesheet supplies the hours already worked in this year.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(
                OvertimeEvent(
                    date(2026, 4, 8),
                    Decimal(2),
                    kind=OvertimeKind.SUPPLEMENTARY,
                    yearly_overtime_hours_before=Decimal(120),
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal("31.92")


def test_deferred_option_pays_only_the_hours_now() -> None:
    """Art. 61 p. 50: two hours cost EUR 16.98 now, not EUR 23.43.

    Under the deferred option, the worker earns 2 x 1,468.88 / 173 now;
    contractual accruals are due separately when each institute liquidates.
    The caller states the option with multiplier 1.00, not the 38% band.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(
                OvertimeEvent(
                    date(2026, 4, 8),
                    Decimal(2),
                    multiplier=Decimal("1.00"),
                    kind=OvertimeKind.SUPPLEMENTARY,
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal("16.98")


def test_the_superminimo_counts_in_the_premium() -> None:
    """Art. 61 p. 50: the 38% is on the pay of the supplementary hour.

    With EUR 100 of superminimo: 1,568.88 / 173 x 2 x 1.38 = EUR 25.03.
    """
    event = OvertimeEvent(date(2026, 4, 8), Decimal(2), kind=OvertimeKind.SUPPLEMENTARY)
    result = commercio_run(
        event,
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        individual_elements=(IndividualElement("superminimo", Decimal(100)),),
    )
    assert sum(amounts(result, "2026-04-regular_evt0"), Decimal(0)) == Decimal("25.03")
