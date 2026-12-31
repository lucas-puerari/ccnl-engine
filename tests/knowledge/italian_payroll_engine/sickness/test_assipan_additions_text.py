"""ASSIPAN Art. 47, PDF p. 60: add 25% or 30% to the INPS indemnity."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

pytestmark = pytest.mark.census("panificazione-assipan")
_LAST = date(2026, 6, 1)


def _decision(
    day: int, recognition: bool | None, *, absent: bool = True
) -> CalculationDecision:
    """Place one chain day in the pay month, with a distinct INPS base.

    Returns:
        The payroll decision recording its two pay components.
    """
    options = {"regional_sickness_fund": "unestablished"} if absent else {}
    result = commercio_run(
        SicknessEpisode(
            "s",
            _LAST - timedelta(days=day - 1),
            _LAST,
            inps_recognized=recognition,
            inps_base=InpsSicknessBase(Decimal(1560), Decimal(0), paid_days=26),
        ),
        month=6,
        ccnl_id="panificazione-assipan",
        level_code="IIIB",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(10), options=options),
    )
    return next(d for d in result.decisions if d.capability == "sickness")


@pytest.mark.parametrize(
    ("day", "insurer", "ordinary", "additive"),
    [
        pytest.param(4, "35.20", "44.88", "20.02", id="day-4"),
        pytest.param(20, "35.20", "44.88", "20.02", id="day-20"),
        pytest.param(21, "46.93", "33.15", "24.02", id="day-21"),
    ],
)
def test_an_indemnified_day_adds_ordinary_pay(
    day: int, insurer: str, ordinary: str, additive: str
) -> None:
    """Multiply the EUR 80.08 company quota by .25 or .30, without a top-up."""
    previous, actual = _decision(day, True, absent=False), _decision(day, True)
    assert (
        previous.inputs["inps_indemnity"]
        == actual.inputs["inps_indemnity"]
        == Decimal(insurer)
    )
    assert previous.inputs["employer_integration"] == Decimal(ordinary)
    assert actual.inputs["employer_integration"] == Decimal(additive)


@pytest.mark.parametrize("recognition", [None, False])
def test_no_addition_without_insurer_recognition(recognition: bool | None) -> None:
    """Do not replace an unknown or denied indemnity with company pay."""
    result = _decision(4, recognition)
    assert result.inputs["employer_integration"] == 0
    assert (result.reason_code == "sickness_recognition_unknown") == (
        recognition is None
    )


def test_waiting_day_is_not_an_addition() -> None:
    """The option leaves the common waiting-day entitlement unchanged."""
    result = _decision(3, True)
    assert result.inputs["employer_integration"] == 0
    assert result.inputs["carenza_pay"] == Decimal("80.08")
