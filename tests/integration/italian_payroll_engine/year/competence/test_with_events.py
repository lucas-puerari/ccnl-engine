"""Adding the events of a payslip to a plan, and moving on to the next year.

Commercio level 4: an absence added to March keeps the plan's common
facts; ``planned_payments`` unknown and none planned stay apart.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
    year,
)

_ENGINE = PayrollEngine.bundled()
_ABSENCE = AbsenceEvent(
    date(2026, 3, 2), Decimal(8), hourly_rate=Decimal(10), suspends_accrual=False
)


def test_an_event_keeps_the_common_facts() -> None:
    """March gets the residence of the plan and the absence; nothing else moves."""
    plan = year(commercio_l4())
    added = plan.with_events(3, _ABSENCE)

    march = added.facts_for(PayrollRun.regular(2026, 3))
    assert march == replace(RESIDENT_ALGHERO, events=(_ABSENCE,))
    assert added.facts_for(PayrollRun.regular(2026, 4)) == RESIDENT_ALGHERO
    assert plan.facts_by_run == {}
    assert added.with_events("2026-03-regular", _ABSENCE).facts_for(
        PayrollRun.regular(2026, 3)
    ).events == (_ABSENCE, _ABSENCE)


def test_a_run_outside_the_year_is_refused() -> None:
    """Month 13 or a run of 2027 is not a run of the plan."""
    plan = year(commercio_l4())
    for key in (13, "2027-01-regular"):
        with pytest.raises(InvalidInputError, match="with_events"):
            plan.with_events(key, _ABSENCE)


def test_unknown_and_no_planned_payments_stay_apart() -> None:
    """``None``: the calendar's payments follow; ``()``: January settles the year."""
    unknown = _ENGINE.calculate_period(period(commercio_l4(), 1))
    alone = _ENGINE.calculate_period(
        replace(period(commercio_l4(), 1), planned_payments=())
    )
    assert unknown.closing_state.cash.conguaglio is None
    assert alone.closing_state.cash.conguaglio is not None
    assert unknown.period_net != alone.period_net
