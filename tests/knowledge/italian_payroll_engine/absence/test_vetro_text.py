"""Vetro, coordinated CCNL, arts. 29, 31 and 53."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, PieceworkEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_AGREEMENT = "vetro-meccanizzato-assovetro"
_FIRST = date(2026, 7, 6)
_EMPLOYMENT = EmploymentPeriod(date(2026, 1, 1), None)
pytestmark = pytest.mark.census("vetro-meccanizzato-assovetro")


def test_injury() -> None:
    """Art. 53 C pp. 124-125: net pay for group 3, with separate INAIL.

    July D3 has EUR 2,294.29 + EUR 10.33. Over 26 that is EUR 88.64.
    Three waiting days are EUR 265.92; day 4 INAIL is 2,304.62 / 173
    x 40/6 x 13/12 x 60% = EUR 57.73. The gross-up of the net shortfall
    is 88.64 - 57.73 / 0.9051 = EUR 24.86.
    """
    result = commercio_run(
        WorkInjuryEvent(_FIRST, date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code="D3",
        month=7,
        category=WorkerCategory.OPERAIO,
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal("265.92")
    assert decision.inputs["indemnity"] == Decimal("57.73")
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["integration"] == Decimal("24.86")


def test_inail_advance_if_declared() -> None:
    """Art. 53 C p. 124: shift EUR 57.73 INAIL into payroll when eligible.

    Employer costs remain EUR 265.92 + EUR 24.86 = EUR 290.78.
    """
    result = commercio_run(
        WorkInjuryEvent(_FIRST, date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code="D3",
        month=7,
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"operai_inail_advance_confirmed"}),
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.inputs["integration"] == Decimal("24.86")
    assert decision.amount == Decimal("348.51")


def test_clerical_injury() -> None:
    """Art. 53 C p. 125: level D 2,091.25 / 26 minus 52.38 INAIL.

    Round the absence components separately: 2,080.92 / 26 rounds to 80.04,
    10.33 / 26 to 0.40, so the top-up is EUR 28.06.
    """
    result = commercio_run(
        WorkInjuryEvent(_FIRST, date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code="D",
        month=7,
        category=WorkerCategory.IMPIEGATO,
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["indemnity"] == Decimal("52.38")
    assert decision.inputs["integration"] == Decimal("28.06")


def test_hourly_absence() -> None:
    """Art. 29 b, CNEL 192160 p. 96: EUR 2,304.62 / 173 x 4 = 53.29."""
    result = commercio_run(
        AbsenceEvent(_FIRST, Decimal(4)),
        ccnl_id=_AGREEMENT,
        level_code="D3",
        month=7,
        category=WorkerCategory.OPERAIO,
        employment_period=_EMPLOYMENT,
    )
    assert result.unpaid_absence_deduction == Decimal("53.29")
    with pytest.raises(MissingRuleError, match="status derived"):
        commercio_run(
            AbsenceEvent(_FIRST, Decimal(8), end_date=_FIRST, working_days=1),
            ccnl_id=_AGREEMENT,
            level_code="D3",
            month=7,
            category=WorkerCategory.OPERAIO,
            employment_period=_EMPLOYMENT,
        )


def test_settling() -> None:
    """Art. 31 p. 104: 8 x EUR 3 x 80% or 85% = EUR 19.20 or 20.40."""
    result = commercio_run(
        PieceworkEvent(_FIRST, Decimal(8), Decimal(10), "settling", Decimal(3)),
        PieceworkEvent(_FIRST, Decimal(8), Decimal(10), "long_settling", Decimal(3)),
        ccnl_id=_AGREEMENT,
        level_code="D3",
        month=7,
        category=WorkerCategory.OPERAIO,
    )
    assert [d.amount for d in result.decisions if d.capability == "piecework"] == [
        Decimal("19.20"),
        Decimal("20.40"),
    ]


def test_secondary_workings_floor() -> None:
    """Art. 31 p. 102: TR_3 table pay EUR 1,457.44 / 173 x 8 x 12%."""
    result = commercio_run(
        PieceworkEvent(_FIRST, Decimal(8), Decimal(0)),
        ccnl_id=_AGREEMENT,
        level_code="TR_3",
        month=7,
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(subsector="trasformazione", headcount=Headcount(20)),
    )
    (decision,) = [d for d in result.decisions if d.capability == "piecework"]
    assert decision.amount == Decimal("8.09")
