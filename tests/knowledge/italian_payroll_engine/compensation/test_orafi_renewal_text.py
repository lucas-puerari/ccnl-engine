"""Orafi, renewal of 10 February 2026: minimums, night, holiday, operai notice.

PDF p. 4, "Tabella minimi contrattuali lordi mensili": the columns of October
2026 and June 2027, and the increments of October 2026 (before it a minimum is
the column less the increment).  Art. 5 ter (p. 19): night "non a turni 30%",
"Lavoro Festivo 45%", on the "paga base di fatto", without the seniority
steps.  Disciplina speciale Parte prima art. 7 (p. 8): 15, 20 and 30 "giorni
di lavoro" up to 5 years of service, up to 10 and beyond.

Level 5, October 2026: 1,980.70 / 173 = 11.4491 an hour, 91.5931 for 8 hours;
30% is 27.48 and 45% is 41.22.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
)
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_ORAFI = "orafi-argentieri-industria-federorafi"
pytestmark = pytest.mark.census("orafi-argentieri-industria-federorafi")


@pytest.mark.parametrize(
    ("level", "september", "october", "june_2027"),
    [
        ("2", "1574.39", "1617.24", "1665.23"),
        ("5", "1928.22", "1980.70", "2039.47"),
        ("5S", "2058.07", "2114.08", "2176.81"),
        ("7Q", "2405.58", "2471.05", "2544.37"),
    ],
)
def test_the_minimum_of_the_renewal(
    level: str, september: str, october: str, june_2027: str
) -> None:
    """The base salary of the payslip either side of each date."""
    paid = [
        amounts(
            regular_period(ccnl_id=_ORAFI, level_code=level, year=year, month=month),
            "base_salary",
        )
        for year, month in ((2026, 9), (2026, 10), (2027, 6))
    ]

    assert paid == [[Decimal(v)] for v in (september, october, june_2027)]


@pytest.mark.parametrize(
    ("event", "capability", "premium"),
    [
        (NightShiftEvent(date(2026, 10, 12), hours=Decimal(8)), "night_work", "27.48"),
        (
            HolidayWorkEvent(
                date(2026, 12, 8), hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY
            ),
            "holiday_work",
            "41.22",
        ),
    ],
    ids=["night-not-in-shifts", "holiday"],
)
def test_the_premium_of_art_5_ter(
    event: NightShiftEvent | HolidayWorkEvent, capability: str, premium: str
) -> None:
    """The share of eight hours of the base pay."""
    result = regular_period(
        ccnl_id=_ORAFI,
        level_code="5",
        month=event.event_date.month,
        events=(event,),
    )
    (found,) = [d for d in result.decisions if d.capability == capability]

    assert found.amount == Decimal(premium)


@pytest.mark.parametrize(
    ("hired", "days"),
    [(2022, "15"), (2019, "20"), (2015, "30")],
    ids=["up-to-5", "5-to-10", "over-10"],
)
def test_the_working_days_of_the_operai_notice(hired: int, days: str) -> None:
    """A level 5 operaio who resigns in November 2026."""
    leaver = Leaver(_ORAFI, "5", date(hired, 3, 1), WorkerCategory.OPERAIO)
    owed = decision(
        terminate(leaver, date(2026, 11, 16), TerminationCause.RESIGNATION),
        "notice_withheld_from_worker",
    )

    assert owed.inputs["unworked_days"] == days


@pytest.mark.parametrize(
    ("cause", "reason"),
    [
        (TerminationCause.DISMISSAL, "notice_indemnity_due"),
        (TerminationCause.RESIGNATION, "notice_withheld_from_worker"),
    ],
)
@pytest.mark.parametrize(
    ("hired", "expected"),
    [
        pytest.param(date(2021, 11, 16), "1532.93", id="five"),
        pytest.param(date(2021, 11, 16) - timedelta(days=1), "2043.91", id="over-five"),
        pytest.param(date(2016, 11, 16), "2103.30", id="ten"),
        pytest.param(date(2016, 11, 16) - timedelta(days=1), "3154.96", id="over-ten"),
    ],
)
def test_the_operai_notice_pays_the_missing_hours(
    hired: date, expected: str, cause: TerminationCause, reason: str
) -> None:
    """Art. 7: at 5/10 years pay 120/160 hours; just after, 160/240 hours.

    Level 5: (1,980.70 plus 2 or 4 steps of 29.64) x 13/12 over 173.
    Resignation withholds the equivalent of the unworked notice.
    """
    worker = Leaver(_ORAFI, "5", hired, WorkerCategory.OPERAIO)

    assert decision(terminate(worker, date(2026, 11, 16), cause), reason).amount == (
        Decimal(expected)
    )
