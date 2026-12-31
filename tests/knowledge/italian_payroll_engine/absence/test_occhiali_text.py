"""Occhiali signed 2023 arts. 73, 75 and 84, and 2026 renewal art. 53."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    PieceworkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_AGREEMENT = "occhiali-occhialeria-industria"
_JULY = date(2026, 7, 6)
_EMPLOYMENT = EmploymentPeriod(date(2026, 1, 1), None)
pytestmark = pytest.mark.census("occhiali-occhialeria-industria")


def test_injury() -> None:
    """2026 art. 53 pp. 22-23: waiting 3 x 2,126.94/26 = EUR 245.42.

    Day 4 direct INAIL: 2,126.94/173 x 40/6 x 13/12 x 60% = EUR 53.28.
    Add 2,126.94/26 - 53.28/.9051 = EUR 22.93 on the contribution-net target.
    """
    result = commercio_run(
        WorkInjuryEvent(_JULY, date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code="4S",
        month=7,
        category=WorkerCategory.OPERAIO,
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal("245.42")
    assert decision.inputs["indemnity"] == Decimal("53.28")
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["integration"] == Decimal("22.93")


def test_inail_advance_if_declared() -> None:
    """2026 art. 53 p. 23: add EUR 53.28 INAIL to payroll once eligible.

    Employer costs remain EUR 245.42 waiting plus EUR 22.93 top-up.
    """
    result = commercio_run(
        WorkInjuryEvent(_JULY, date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code="4S",
        month=7,
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"inail_advance_confirmed"}),
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.inputs["integration"] == Decimal("22.93")
    assert decision.amount == Decimal("321.63")


def test_hourly_absence() -> None:
    """Art. 75 b p. 91: 2,126.94/184 x 4 = EUR 46.24 with a stated rate.

    Hours alone use the hourly divisor: 2,126.94/173 x 4 = EUR 49.18.  A day
    needs the hours of the month: 2,126.94/184 x 8 = EUR 92.48.
    """
    rules = load_ccnl(_AGREEMENT).work_rules
    assert rules is not None
    assert (
        rules.absence_rules_by_category[WorkerCategory.OPERAIO].daily_divisor_method
        == "by_month_hours"
    )
    for rate, expected in ((None, "49.18"), (Decimal("2126.94") / 184, "46.24")):
        result = commercio_run(
            AbsenceEvent(_JULY, Decimal(4), hourly_rate=rate),
            ccnl_id=_AGREEMENT,
            level_code="4S",
            month=7,
            category=WorkerCategory.OPERAIO,
            employment_period=_EMPLOYMENT,
        )
        assert result.unpaid_absence_deduction == Decimal(expected)
    day = AbsenceEvent(_JULY, Decimal(8), end_date=_JULY, working_days=1)
    with pytest.raises(InvalidInputError, match="contractual month hours are unknown"):
        _absent(day)
    stated = replace(day, contract_month_hours=Decimal(184))
    assert _absent(stated).unpaid_absence_deduction == Decimal("92.48")


def _absent(event: AbsenceEvent) -> PeriodResult:
    return commercio_run(
        event,
        ccnl_id=_AGREEMENT,
        level_code="4S",
        month=7,
        category=WorkerCategory.OPERAIO,
        employment_period=_EMPLOYMENT,
    )


def test_piecework() -> None:
    """Art. 73 b p. 89: EUR 2,126.94/173 x 8 x 8% = EUR 7.87."""
    result = commercio_run(
        PieceworkEvent(_JULY, Decimal(8), Decimal(0)),
        ccnl_id=_AGREEMENT,
        level_code="4S",
        month=7,
        category=WorkerCategory.OPERAIO,
    )
    (decision,) = [d for d in result.decisions if d.capability == "piecework"]
    assert decision.amount == Decimal("7.87")


@pytest.mark.parametrize(
    ("start", "end", "pay"),
    [
        pytest.param(_JULY, date(2026, 7, 10), "409.03", id="full-pay"),
        pytest.param(date(2026, 1, 1), date(2026, 7, 2), "114.53", id="reduced-pay"),
    ],
)
def test_intermediate_sickness(start: date, end: date, pay: str) -> None:
    """Art. 84 p. 96: full pay for five July days = 2,126.94 / 26 x 5.

    An uninsured intermedio gets 70% of two days after the calendar sixth
    month: 2,126.94 / 26 x 2 x 70% = EUR 114.53, no insurer offset.
    """
    result = commercio_run(
        SicknessEpisode("s", start, end),
        ccnl_id=_AGREEMENT,
        level_code="4S",
        month=7,
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"intermedio"}),
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["inps_indemnity"] == Decimal(0)
    assert decision.amount == Decimal(pay)
