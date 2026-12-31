"""Ceramica sanitaria, CNEL 68 arts. 26, 36, 38 and 66, and Part V."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, PieceworkEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_AGREEMENT = "ceramica-sanitaria-stoviglieria-confindustria"
_JULY = date(2026, 7, 6)
_EMPLOYMENT = EmploymentPeriod(date(2026, 1, 1), None)
pytestmark = pytest.mark.census("ceramica-sanitaria-stoviglieria-confindustria")


def test_injury() -> None:
    """Art. 38 pp. 61-62: July F 1,602.65 / 26 x 3 = EUR 184.92.

    Day 4 INAIL is 1,602.65/173 x 40/6 x 13/12 x 60% = EUR 40.14.
    No unqualified advance. Net target grossed back up after direct INAIL
    is 1,602.65/26 - 40.14/.9051 = EUR 17.29.
    """
    result = commercio_run(
        WorkInjuryEvent(_JULY, date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code="F",
        month=7,
        category=WorkerCategory.OPERAIO,
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal("184.92")
    assert decision.inputs["indemnity"] == Decimal("40.14")
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["integration"] == Decimal("17.29")


def test_inail_advance_if_declared() -> None:
    """Art. 38 p. 62: add EUR 40.14 INAIL to payroll once eligible.

    Employer costs remain EUR 184.92 waiting plus EUR 17.29 top-up.
    """
    result = commercio_run(
        WorkInjuryEvent(_JULY, date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code="F",
        month=7,
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"inail_advance_confirmed"}),
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.inputs["integration"] == Decimal("17.29")
    assert decision.amount == Decimal("242.35")


def test_hourly_absence() -> None:
    """Chapter VII Art. 66 p. 124: EUR 1,602.65 / 173 x 4 = 37.06, x 8 = 74.11."""
    result = commercio_run(
        AbsenceEvent(_JULY, Decimal(4)),
        ccnl_id=_AGREEMENT,
        level_code="F",
        month=7,
        employment_period=_EMPLOYMENT,
    )
    assert result.unpaid_absence_deduction == Decimal("37.06")
    whole = commercio_run(
        AbsenceEvent(_JULY, Decimal(8), end_date=_JULY, working_days=1),
        ccnl_id=_AGREEMENT,
        level_code="F",
        month=7,
        employment_period=_EMPLOYMENT,
    )
    assert whole.unpaid_absence_deduction == Decimal("74.11")


def test_piecework() -> None:
    """Art. 26 p. 54: F without IPO, EUR 1,602.65 / 173 x 8 x 4%."""
    result = commercio_run(
        PieceworkEvent(_JULY, Decimal(8), Decimal(0)),
        ccnl_id=_AGREEMENT,
        level_code="F",
        month=7,
        category=WorkerCategory.OPERAIO,
    )
    (decision,) = [d for d in result.decisions if d.capability == "piecework"]
    assert decision.amount == Decimal("2.96")


def test_vertical_annual_leave() -> None:
    """Part V p. 22 and Art. 36 p. 103: 20 x 3/5 = 12 days/year.

    One complete month accrues one day. The horizontal 24-hour schedule
    retains 20/12 days in the month.
    """
    zero = Decimal(0)
    vertical = (Decimal(8),) * 3 + (zero,) * 4
    horizontal = (Decimal("4.8"),) * 5 + (zero,) * 2
    for hours, week, annual in (
        (vertical, 5, 12),
        (vertical, 6, 12),
        (horizontal, 5, 20),
    ):
        result = commercio_run(
            ccnl_id=_AGREEMENT,
            level_code="F",
            month=1,
            employment_period=_EMPLOYMENT,
            weekly_hours=WeeklyHours(Decimal(24)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            full_time_week_days=week,
            work_pattern=WorkPattern(hours),
        )
        balance = result.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026)
        assert balance.accrued == Decimal(annual) / 12
