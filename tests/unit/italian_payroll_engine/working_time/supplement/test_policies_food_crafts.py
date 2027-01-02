"""Resolve food-craft supplement bands against a supplied hourly base."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod
from italian_payroll_engine.working_time.supplement.policies import resolve_supplement

_DAY = date(2026, 5, 9)
_HOURS = Decimal(8)
_MONTHLY = Decimal("1741.84")
_DIVISOR = Decimal(173)


@pytest.mark.parametrize(
    ("event", "amount", "eligibility"),
    [
        pytest.param(
            HolidayWorkEvent(_DAY, hours=_HOURS, kind=HolidayWorkKind.REST_DAY),
            "32.22",
            ("weekly rest day",),
            id="rest-day",
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=_HOURS, kind=ShiftKind.NIGHT),
            "24.16",
            ("continuous cycle",),
            id="continuous-night-shift",
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=_HOURS, kind=ShiftKind.DAY),
            "5.24",
            ("rotating or not", "Do not report shifts with a meal break"),
            id="day-shift-without-meal-break",
        ),
    ],
)
def test_resolve_food_craft_premium(
    event: HolidayWorkEvent | ShiftWorkEvent, amount: str, eligibility: tuple[str, ...]
) -> None:
    """Arts. 24/26 (pp. 63, 68) and 27 (pp. 68-69): 40%, 30%, and 6.50%.

    Returns:
        None.
    """  # noqa: DOC202
    ccnl, _ = with_subsector(
        load_ccnl("panificazione-artigianato-confartigianato"),
        "alimentazione",
        WorkerCategory.OPERAIO,
        level_code="4",
    )
    base = HourlyBase(
        _MONTHLY / _DIVISOR,
        _MONTHLY,
        _DIVISOR,
        HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
        (("base_salary", _MONTHLY),),
    )
    with patch.object(HourlyTerms, "base", return_value=base):
        pay = resolve_supplement(event, HourlyTerms(ccnl=ccnl, level_code="4"))

    assert pay.amount == Decimal(amount)
    assert all(text in pay.band.description for text in eligibility)
