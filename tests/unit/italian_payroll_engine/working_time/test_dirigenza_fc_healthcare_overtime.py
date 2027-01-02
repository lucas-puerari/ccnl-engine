"""Healthcare-only overtime in the Area Funzioni Centrali agreement."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate

_AGREEMENT = "dirigenza-funzioni-centrali-aran"


@pytest.mark.census("dirigenza-funzioni-centrali-aran")
def test_healthcare_hour_uses_thirteenth_accrual_and_156_divisor() -> None:
    """Art. 71 cc. 3-4: one daytime hour is 115% of the stated hourly base."""
    ccnl = load_ccnl(_AGREEMENT)
    level = next(level for level in ccnl.levels if level.code == "DIRIGENTE_SANITARIO")
    day = date(2024, 1, 2)
    assert level.base_salary.value_at(day) == Decimal("3846.60")
    assert level.hourly_divisor is not None
    assert level.hourly_divisor.value_at(day) == Decimal(156)
    monthly = Decimal("50005.77") / Decimal(13)
    hourly = (monthly + monthly / Decimal(12)) / Decimal(156)
    event = OvertimeEvent(day, Decimal(1), kind=OvertimeKind.WEEKDAY)
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(ccnl, 2024, level.code))
    assert rate.band is not None
    assert rate.band.code == "OT_DIURNO"
    assert (hourly * rate.multiplier).quantize(Decimal("0.01")) == Decimal("30.72")


def test_the_derived_healthcare_hour_excludes_seniority() -> None:
    """The art. 71 hour is (3,846.60 + 320.55) / 156, with no scatto."""
    terms = HourlyTerms(
        ccnl=load_ccnl(_AGREEMENT),
        level_code="DIRIGENTE_SANITARIO",
        chain=MonthlyPayChain(
            base=Decimal("3846.60"), seniority=Decimal(25), allowances=()
        ),
    )
    base = terms.base(
        date(2026, 3, 12), "OvertimeEvent.hourly_rate", "overtime", overtime=True
    )
    assert base.monthly == Decimal("4167.15")
    assert base.divisor == Decimal(156)
    assert base.rate == Decimal("26.7125")


@pytest.mark.parametrize("code", ["PRIMA_FASCIA", "SECONDA_FASCIA"])
def test_general_managers_have_no_overtime_even_with_hourly_rate(code: str) -> None:
    """The caller's hourly rate does not make art. 71 available to a fascia."""
    ccnl = load_ccnl(_AGREEMENT)
    bands = CCNLOvertimeBands.of(ccnl, 2024, code)
    assert bands.bands == ()
    event = OvertimeEvent(
        date(2024, 1, 2), Decimal(1), Decimal(30), kind=OvertimeKind.WEEKDAY
    )
    with pytest.raises(MissingRuleError):
        resolve_overtime_rate(event, bands)
