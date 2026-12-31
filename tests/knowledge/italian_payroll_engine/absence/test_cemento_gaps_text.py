"""Cemento, signed 2025 arts. 25, 56 and 72 (PDF pp. 62, 154-155, 177-178)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AGREEMENT = "cemento-calce-gesso-industria"
pytestmark = pytest.mark.census("cemento-calce-gesso-industria")


def _run(event: AbsenceEvent | WorkInjuryEvent) -> PeriodResult:
    return regular_period(
        ccnl_id=_AGREEMENT, level_code="AC1", month=3, events=(event,)
    )


def test_injury_waiting_and_gross_target() -> None:
    """3 x (1800.59 + 519.55 + 10.33)/26 = EUR 268.90 for waiting."""
    result = _run(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)))
    (injury,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert injury.inputs["carenza"] == Decimal("268.90")
    # INAIL: EUR 2330.47/175 x 40/6 x 13/12 x 60% = EUR 57.71.
    # Gross target EUR 2330.47/26 = EUR 89.63; residual EUR 31.92.
    assert injury.inputs["indemnity"] == Decimal("57.71")
    assert injury.inputs["indemnity_advanced"] == "no"
    assert injury.inputs["integration"] == Decimal("31.92")


def test_hourly_quota_and_day_gate() -> None:
    """Standard hour EUR 2330.47/175 = EUR 13.32; special Art. 72 ratio is gated."""
    day = date(2026, 3, 10)
    assert _run(AbsenceEvent(day, Decimal(1))).unpaid_absence_deduction == Decimal(
        "13.32"
    )
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        _run(AbsenceEvent(day, Decimal(8), working_days=1))


def test_apprentice_until_end_of_inail() -> None:
    """At month 19, the ordinary target is zero; an apprentice still has 100%."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None and work.insured_absence is not None
    rules = work.insured_absence.injury
    assert rules is not None
    assert (
        rules.integration_bands[-1].month_from,
        rules.integration_bands[-1].rate,
    ) == (18, 0)
    assert [band.rate for band in rules.apprentice_bands] == [Decimal(1)]
