"""Pelli, signed 22 December 2023, arts. 56, 73, 77, 80, 88 and 97."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import (
    PieceworkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "pelli-cuoio-industria-assopellettieri"
_EMPLOYMENT = EmploymentPeriod(date(2026, 1, 1), None)
_FIRST = date(2026, 2, 2)
pytestmark = pytest.mark.census("pelli-cuoio-industria-assopellettieri")


def test_injury() -> None:
    """Art. 56 pp. 92-93: 2,000.26 / 20 x 3 = 300.04 waiting pay."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        month=2,
        events=(WorkInjuryEvent(date(2026, 2, 2), date(2026, 2, 6)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal("300.04")
    # INAIL: 2,000.26 / 173 x 40/6 x 13/12 x 60% = 50.10, paid directly.
    assert decision.inputs["indemnity"] == Decimal("50.10")
    assert decision.inputs["indemnity_advanced"] == "no"
    # Normal contribution-net 100.013 x .9051, less 50.10, grossed up.
    assert decision.inputs["integration"] == Decimal("44.66")


def test_operai_waiting() -> None:
    """Art. 80 p. 121: 3 x 2,000.26/20 x 50% = 150.02 gross."""
    result = commercio_run(
        SicknessEpisode("s", _FIRST, date(2026, 2, 4)),
        ccnl_id=_AGREEMENT,
        month=2,
        category=WorkerCategory.OPERAIO,
        employment_period=_EMPLOYMENT,
    )
    assert result.unpaid_absence_deduction == Decimal("300.04")
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["carenza_pay"] == Decimal("150.02")


def test_clerk_sickness() -> None:
    """Art. 97 p. 132: one 2,000.26/20 day fully restored in months 1-4."""
    result = commercio_run(
        SicknessEpisode("s", _FIRST, _FIRST),
        ccnl_id=_AGREEMENT,
        month=2,
        category=WorkerCategory.IMPIEGATO,
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert (
        decision.inputs["absence"]
        == decision.inputs["carenza_pay"]
        == Decimal("100.01")
    )


def test_intermediate_sickness() -> None:
    """Art. 88 p. 126: first day likewise restores the full EUR 100.01."""
    result = commercio_run(
        SicknessEpisode("s", _FIRST, _FIRST),
        ccnl_id=_AGREEMENT,
        month=2,
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"intermedio"}),
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert (
        decision.inputs["absence"]
        == decision.inputs["carenza_pay"]
        == Decimal("100.01")
    )


def test_piecework() -> None:
    """Art. 77 B p. 118: 8 hours x 2,000.26 / 173 x 3.14% = 2.90."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        month=2,
        events=(PieceworkEvent(date(2026, 2, 2), Decimal(8), Decimal(0)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "piecework"]
    assert decision.amount == Decimal("2.90")


def test_home_work() -> None:
    """Art. 73 F p. 112: 1,000 x 22.50% and 7.40% on the tariff."""
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"home_worker"}),
        facts=PeriodFacts(home_work=HomeWorkFacts(Decimal(1000))),
    )
    amounts = {
        i.item_id.removesuffix("_2026-03-regular"): i.amount for i in result.pay_items
    }
    assert amounts["base_salary"] == Decimal("1000.00")
    assert amounts["allowance_home_work_indirect"] == Decimal("225.00")
    # EUR 74 less the 0.5% statutory deduction on EUR 1,225.
    assert amounts["tfr"] == Decimal("67.87")
