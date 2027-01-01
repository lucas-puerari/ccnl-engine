"""ASSIPAN Art. 47, PDF p. 60: add 25% or 30% to the INPS indemnity."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import LeaveTakenEvent, SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.turismo_cases import amount

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

pytestmark = pytest.mark.census("panificazione-assipan")
_LAST = date(2026, 6, 1)


def _decision(
    day: int,
    recognition: bool | None,
    *,
    absent: bool = True,
    established: bool = False,
) -> CalculationDecision:
    """Place one chain day in the pay month, with a distinct INPS base.

    Returns:
        The payroll decision recording its two pay components.
    """
    choice = "established_nonmember" if established else "unestablished"
    options = {"regional_sickness_fund": choice} if absent or established else {}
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


@pytest.mark.parametrize(
    ("hire", "first_half", "full", "half"),
    [
        pytest.param(date(2023, 1, 1), 31, "87.81", "43.91", id="lower"),
        pytest.param(date(2010, 1, 1), 62, "92.68", "46.34", id="higher"),
    ],
)
def test_assipan_uncovered_clerk(
    hire: date, first_half: int, full: str, half: str
) -> None:
    """The two uninsured clerical bands halve the applicable daily quota."""
    last = date(2026, 3, 2)
    for index, expected in ((first_half - 1, full), (first_half, half)):
        event = SicknessEpisode("sick", last - timedelta(days=index - 1), last)
        result = commercio_run(
            event,
            ccnl_id="panificazione-assipan",
            level_code="II",
            category=WorkerCategory.IMPIEGATO,
            roles=frozenset({"mutual_sickness_uncovered"}),
            employment_period=EmploymentPeriod(hire),
        )
        (decision,) = [row for row in result.decisions if row.capability == "sickness"]
        assert decision.inputs["employer_integration"] == Decimal(expected)


def test_established_fund_nonmember() -> None:
    """An established nonmember tops EUR 35.20 up to the whole EUR 80.08."""
    result = _decision(4, True, established=True)
    assert result.inputs["inps_indemnity"] == Decimal("35.20")
    assert result.inputs["employer_integration"] == Decimal("44.88")


def test_assipan_waiting_pay_comparators() -> None:
    """The known EUR 260 monthly extra adds EUR 30 only for the longer spell."""
    start = date(2026, 3, 2)
    for days, addition, expected in (
        (5, Decimal(260), "240.24"),
        (6, Decimal(260), "270.24"),
        (6, None, "240.24"),
    ):
        event = SicknessEpisode(
            "episode",
            start,
            start + timedelta(days=days - 1),
            waiting_monthly_global_addition=addition,
        )
        run = commercio_run(
            event,
            ccnl_id="panificazione-assipan",
            level_code="IIIB",
            category=WorkerCategory.OPERAIO,
        )
        assert amount(run, "_crnz") == Decimal(expected)
        assert any(
            issue.code == "sickness_global_waiting_wage_unknown" for issue in run.issues
        ) == (addition is None)


def test_assipan_dated_ferie_suspends() -> None:
    """A dated ferie debit is restored, without altering the sick waiting pay."""
    day = date(2026, 3, 2)
    leave = LeaveTakenEvent(day, LeaveBucket.FERIE, Decimal(1))
    for stays, days_taken in (((), 1), (((day, day),), 0)):
        episode = SicknessEpisode("episode", day, day, hospital_stays=stays)
        run = commercio_run(
            leave,
            episode,
            ccnl_id="panificazione-assipan",
            level_code="IIIB",
            category=WorkerCategory.OPERAIO,
        )
        assert (
            sum(b.taken_twelfths for b in run.closing_state.accrual.leave.balances)
            == days_taken * 12
        )
        assert amount(run, "_crnz") == Decimal("80.08")
