"""Orafi, signed 2017 Arts. 34, Part I 2-4 and Annex 3, with 2026 sickness bands."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, PieceworkEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import HomeWorkFacts, Permanent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AGREEMENT = "orafi-argentieri-industria-federorafi"
_DAY = date(2026, 3, 10)
pytestmark = pytest.mark.census("orafi-argentieri-industria-federorafi")


def _run(*events: AbsenceEvent | PieceworkEvent | WorkInjuryEvent) -> PeriodResult:
    return regular_period(ccnl_id=_AGREEMENT, level_code="4", month=3, events=events)


def test_injury_waiting_and_net_target() -> None:
    """3 x EUR 1804.87/26 = 208.25; the net target grosses up direct INAIL EUR 45.21."""
    result = _run(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)))
    (injury,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert injury.inputs["carenza"] == Decimal("208.25")
    # INAIL: EUR 1804.87 / 173 x 40/6 x 13/12 x 60% = EUR 45.21.
    assert injury.inputs["indemnity"] == Decimal("45.21")
    assert injury.inputs["indemnity_advanced"] == "no"
    assert injury.inputs["integration"] == Decimal("19.47")


def test_hourly_quota_and_day_gate() -> None:
    """Ordinary hour 1804.87/173 = EUR 10.43; scheduled eight-hour day stays gated."""
    assert _run(AbsenceEvent(_DAY, Decimal(1))).unpaid_absence_deduction == Decimal(
        "10.43"
    )
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        _run(AbsenceEvent(_DAY, Decimal(8), working_days=1))


def test_piecework_floor() -> None:
    """EUR 1804.87 / 173 x 8 x 1.5% = EUR 1.25."""
    result = _run(PieceworkEvent(_DAY, Decimal(8), Decimal(0)))
    assert paid(result, "_piecework_minimum") == Decimal("1.25")


def test_piecework_conversion() -> None:
    """The caller certifies unchanged output: eight hours x EUR 2 = EUR 16 retained."""
    event = PieceworkEvent(
        _DAY, Decimal(8), Decimal(0), "average", average_profit=Decimal(2)
    )
    assert _run(event).period_gross - _run().period_gross == Decimal("16.00")


def test_home_work_flat_shares() -> None:
    """The certified EUR 1000 tariff earns 220 indirect and 74 TFR before 6.10 offset."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_AGREEMENT,
                level_code="4",
                contract_type=Permanent(),
                roles=frozenset({"lavorante_a_domicilio"}),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(home_work=HomeWorkFacts(Decimal(1000)), presence_days=15),
        )
    )
    assert result.period_gross == Decimal("1220.00")
    assert next(
        i.amount for i in result.pay_items if i.item_id.startswith("tfr_")
    ) == Decimal("67.90")
