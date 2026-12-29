"""2013 arts. 116 and SF 11, PDF pp. 79, 111-112: separate rates."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_gpg_hour_does_not_inherit_the_sf_overtime_rate() -> None:
    """Two GPG hours: 2 * EUR 1,468.88 / 173 * 130% = EUR 22.08.

    SF's first tier is 25%, not the GPG's 30%, and is in another agreement.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            events=(
                OvertimeEvent(date(2026, 4, 8), Decimal(2), kind=OvertimeKind.WEEKDAY),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("22.08")
    gpg = load_ccnl("vigilanza-privata-assiv").work_rules
    sf = load_ccnl("vigilanza-privata-assiv-sf").work_rules
    assert gpg is not None
    assert sf is not None
    assert gpg.time_supplements is not None
    assert sf.time_supplements is not None
    assert gpg.time_supplements.overtime_bands[0].rate.periods[0].value == Decimal(
        "0.30"
    )
    assert sf.time_supplements.overtime_bands[0].rate.periods[0].value == Decimal(
        "0.25"
    )
