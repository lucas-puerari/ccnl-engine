"""Laterizi, signed 2020 arts. 9, 32, 69 and 78 (PDF pp. 25, 49-50, 71, 74-75)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, PieceworkEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import Permanent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AGREEMENT = "laterizi-industria-f021"
_WORKER = Employment(
    ccnl_id=_AGREEMENT,
    level_code="CS",
    category=WorkerCategory.OPERAIO,
    contract_type=Permanent(),
)
_DAY = date(2026, 3, 10)
pytestmark = pytest.mark.census("laterizi-industria-f021")


def _run(event: AbsenceEvent | PieceworkEvent | WorkInjuryEvent) -> PeriodResult:
    return regular_period(employment=_WORKER, month=3, events=(event,))


def test_ordinary_hour_and_unverified_day() -> None:
    """Derived rule: 2077.70 / 174 = 11.94 hourly; whole-day posting stays gated."""
    assert _run(AbsenceEvent(_DAY, Decimal(1))).unpaid_absence_deduction == Decimal(
        "11.94"
    )
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        _run(AbsenceEvent(_DAY, Decimal(8), working_days=1))


def test_piecework_minimum() -> None:
    """EUR 1560.12 / 174 x 8 x 15% = EUR 10.76 when no actual profit is earned."""
    result = _run(PieceworkEvent(_DAY, Decimal(8), Decimal(0)))
    assert paid(result, "_piecework_minimum") == Decimal("10.76")


def test_injury_waiting_and_net_target() -> None:
    """Three full days at 2088.03/26; INAIL remains direct."""
    result = _run(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)))
    (injury,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert injury.inputs["carenza"] == Decimal("240.92")
    # 2088.03 / 174 x 40/6 x 13/12 x 60% = 52.00; grossed up against 80.31.
    assert injury.inputs["indemnity"] == Decimal("52.00")
    assert injury.inputs["indemnity_advanced"] == "no"
    assert injury.inputs["integration"] == Decimal("22.86")


def test_apprentice_has_no_ordinary_pay_cutoff() -> None:
    """After 18 months, the ordinary target is zero; the apprentice keeps 100%."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None and work.insured_absence is not None
    rules = work.insured_absence.injury
    assert rules is not None
    assert (
        rules.integration_bands[-1].month_from,
        rules.integration_bands[-1].rate,
    ) == (18, 0)
    assert tuple(band.rate for band in rules.apprentice_bands) == (Decimal(1),)
