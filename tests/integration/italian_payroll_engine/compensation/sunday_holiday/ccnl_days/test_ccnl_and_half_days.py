"""Marittimi, Sezione 15, art. 12: 16 August and the semifestive days.

"c) le seguenti Festività: [...] 16 agosto" and "5 - Qualora una delle
giornate semifestive cada di domenica, ai lavoratori è dovuto [...] un
importo pari a metà di una quota giornaliera" (PDF p. 13); on the five-day
week a Saturday counts too (c. 4).  In August 2026, 15 August is a Saturday
and 16 August a Sunday: two quotas of a 26th of the pay without the EAR.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.sunday_holiday import services
from italian_payroll_engine.compensation.sunday_holiday.services import CAPABILITY
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )

_CENT = Decimal("0.01")
_CCNL = "marittimi-industria-armatoriale"


def test_august_pays_15_and_16_august() -> None:
    """Saturday 15 (national) and Sunday 16 (CCNL) August: two quotas."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 8),
            payment_date=date(2026, 8, 27),
            ccnl_id=_CCNL,
            level_code="IV",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            sector=EmploymentSector.PRIVATE,
            weekly_rest_day=Weekday.SUNDAY,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = [d for d in result.decisions if d.capability == CAPABILITY]
    assert decision.amount is not None
    assert str(decision.inputs["days"]) == "2026-08-15,2026-08-16"
    monthly = Decimal(str(decision.inputs["monthly"]))
    assert decision.amount == (monthly / 26 * 2).quantize(_CENT, rounding=ROUND_HALF_UP)


def _ctx(year: int, month: int, *, saturday: bool) -> tuple[Any, SundayHolidayPay]:
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    assert rules.sunday_holidays is not None
    clause = rules.sunday_holidays.model_copy(update={"on_saturday": saturday})
    request = SimpleNamespace(
        period_id=SimpleNamespace(year=year, month=month),
        employment_period=None,
        weekly_rest_day=SimpleNamespace(number=6),
        weekly_rest_days=None,
    )
    return SimpleNamespace(request=request), clause


def test_a_half_day_pays_half_a_quota(monkeypatch: pytest.MonkeyPatch) -> None:
    """A half day on Sunday 23 August with Saturday 15 August: 1.5 quotas."""
    _ctx_unused, clause = _ctx(2026, 8, saturday=True)
    half = clause.model_copy(update={"ccnl_days": (), "half_days": ("08-23",)})
    monkeypatch.setattr(services, "clause_of", lambda _ctx: half)
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 8),
            payment_date=date(2026, 8, 27),
            ccnl_id=_CCNL,
            level_code="IV",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            sector=EmploymentSector.PRIVATE,
            weekly_rest_day=Weekday.SUNDAY,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = [d for d in result.decisions if d.capability == CAPABILITY]
    assert decision.amount is not None
    assert str(decision.inputs["half_days"]) == "2026-08-23"
    monthly = Decimal(str(decision.inputs["monthly"]))
    expected = (monthly / 26 * Decimal("1.5")).quantize(_CENT, rounding=ROUND_HALF_UP)
    assert decision.amount == expected


def test_each_day_at_the_pay_in_force_on_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """Half time from 17 August: the 15th whole, the half day of the 23rd halved.

    A quota of the full pay and a half of the quota of the half pay: 1.25.
    """
    _ctx_unused, clause = _ctx(2026, 8, saturday=True)
    half = clause.model_copy(update={"ccnl_days": (), "half_days": ("08-23",)})
    monkeypatch.setattr(services, "clause_of", lambda _ctx: half)
    full, part = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 8),
            payment_date=date(2026, 8, 27),
            ccnl_id=_CCNL,
            level_code="IV",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            sector=EmploymentSector.PRIVATE,
            weekly_rest_day=Weekday.SUNDAY,
            weekly_hours=part,
            full_time_weekly_hours=full,
            month_segments=(
                MonthSegment(date(2026, 8, 1), "IV", full),
                MonthSegment(date(2026, 8, 17), "IV", part),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = [d for d in result.decisions if d.capability == CAPABILITY]
    whole = Decimal(str(decision.inputs["monthly_2026-08-15"]))
    halved = Decimal(str(decision.inputs["monthly_2026-08-23"]))
    assert (whole, halved) == (Decimal("1989.32"), Decimal("994.66"))
    assert decision.amount == ((whole + halved / 2) / 26).quantize(
        _CENT, rounding=ROUND_HALF_UP
    )
