"""Ceramica industria, signed CCNL arts. 26, 37, 38 and 66."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    PieceworkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_AGREEMENT = "ceramica-industria-confindustria"
_JULY = date(2026, 7, 6)
_START = date(2026, 1, 1)
_SEPTEMBER = date(2026, 9, 1)
_HOSPITAL = date(2026, 3, 2)
_EMPLOYMENT = EmploymentPeriod(date(2025, 12, 1), None)
pytestmark = pytest.mark.census("ceramica-industria-confindustria")


def test_injury() -> None:
    """Art. 38 p. 56: July C3 2,133.51 / 26 x 3 = EUR 246.17.

    July first insured day: 2,133.51 / 173 x 40/6 x 13/12 x 60% = 53.44.
    Net target grossed back up after direct INAIL: 82.058 - 53.44/.9051.
    """
    result = commercio_run(
        WorkInjuryEvent(_JULY, date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code="C3",
        month=7,
        category=WorkerCategory.OPERAIO,
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal("246.17")
    assert decision.inputs["indemnity"] == Decimal("53.44")
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["integration"] == Decimal("23.02")


def test_inail_advance_if_declared() -> None:
    """Art. 38 p. 56: EUR 53.44 INAIL moves into payroll when eligible.

    Employer costs remain EUR 246.17 waiting plus EUR 23.02 top-up.
    """
    result = commercio_run(
        WorkInjuryEvent(_JULY, date(2026, 7, 10)),
        ccnl_id=_AGREEMENT,
        level_code="C3",
        month=7,
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"inail_advance_confirmed"}),
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.inputs["integration"] == Decimal("23.02")
    assert decision.amount == Decimal("322.63")


def test_sickness_reduced() -> None:
    """Art. 37 p. 55: April day 1 follows three calendar months.

    An uninsured clerk receives 2 x EUR 2,082.50 / 26 x 66% = EUR 105.73.
    """
    result = commercio_run(
        SicknessEpisode("s", _START, date(2026, 4, 2), hospital_stays=()),
        ccnl_id=_AGREEMENT,
        level_code="C3",
        month=4,
        category=WorkerCategory.IMPIEGATO,
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["band_full_pay_days"] == Decimal(90)
    assert decision.inputs["employer_integration"] == Decimal("105.73")


@pytest.mark.parametrize(
    ("hire", "month", "day", "expected"),
    [
        pytest.param(date(2025, 12, 1), 7, 1, "41.03", id="junior-half"),
        pytest.param(date(2021, 12, 1), 5, 4, "160.56", id="middle-intermediate"),
        pytest.param(date(2021, 12, 1), 8, 3, "83.06", id="middle-half"),
        pytest.param(date(2018, 12, 1), 7, 1, "83.55", id="senior-full"),
        pytest.param(date(2018, 12, 1), 8, 3, "83.55", id="senior-half"),
    ],
)
def test_calendar_month_band_cutoffs(
    hire: date, month: int, day: int, expected: str
) -> None:
    """Art. 37 p. 55: the clerk has no INPS offset, so gross-up cancels.

    July junior: 2133.51 / 26 x 50%. May middle: (2082.50 + 25.82)
    / 26 x 3 x 66%; August middle: (2133.51 + 25.82) / 26 x 2 x 50%.
    Senior July: (2133.51 + 38.73) / 26 x 100%; August: two at 50%.
    """
    result = commercio_run(
        SicknessEpisode("s", _START, date(2026, month, day), hospital_stays=()),
        ccnl_id=_AGREEMENT,
        level_code="C3",
        month=month,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(hire),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["employer_integration"] == Decimal(expected)


def test_hospital_extension() -> None:
    """Art. 37 p. 55: one qualifying day extends pay to day 244.

    2,133.51 / 26 x 50% = 41.03; no hospital stay gives zero on that day.
    """
    for stays, expected in ((((_HOSPITAL, _HOSPITAL),), "41.03"), ((), "0.00")):
        result = commercio_run(
            SicknessEpisode("s", _START, _SEPTEMBER, hospital_stays=stays),
            ccnl_id=_AGREEMENT,
            level_code="C3",
            month=9,
            category=WorkerCategory.OPERAIO,
            employment_period=_EMPLOYMENT,
        )
        (decision,) = [d for d in result.decisions if d.capability == "sickness"]
        assert decision.inputs["employer_integration"] == Decimal(expected)


def test_therapy_keeps_job_without_extending_pay() -> None:
    """Renewal p. 4: a certified eligible therapy day extends protection only."""
    result = commercio_run(
        SicknessEpisode(
            "s",
            _START,
            _SEPTEMBER,
            hospital_stays=(),
            excluded_comporto_days=(_HOSPITAL,),
        ),
        ccnl_id=_AGREEMENT,
        level_code="C3",
        month=9,
        category=WorkerCategory.OPERAIO,
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["employer_integration"] == Decimal("0.00")
    assert ":indemnified:" in str(decision.inputs["segments"])


def test_piecework() -> None:
    """Art. 26 p. 50: C3 without IPO, EUR 2,133.51 / 173 x 8 x 4% = 3.95."""
    result = commercio_run(
        PieceworkEvent(_JULY, Decimal(8), Decimal(0)),
        ccnl_id=_AGREEMENT,
        level_code="C3",
        month=7,
        category=WorkerCategory.OPERAIO,
    )
    (decision,) = [d for d in result.decisions if d.capability == "piecework"]
    assert decision.amount == Decimal("3.95")


def test_hourly_absence() -> None:
    """Art. 66 pp. 76-77: EUR 2,133.51 / 173 x 4 = 49.33, x 8 = 98.66."""
    result = commercio_run(
        AbsenceEvent(_JULY, Decimal(4)),
        ccnl_id=_AGREEMENT,
        level_code="C3",
        month=7,
        employment_period=_EMPLOYMENT,
    )
    assert result.unpaid_absence_deduction == Decimal("49.33")
    whole = commercio_run(
        AbsenceEvent(_JULY, Decimal(8), end_date=_JULY, working_days=1),
        ccnl_id=_AGREEMENT,
        level_code="C3",
        month=7,
        employment_period=_EMPLOYMENT,
    )
    assert whole.unpaid_absence_deduction == Decimal("98.66")
