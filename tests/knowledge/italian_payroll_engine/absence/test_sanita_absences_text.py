"""Comparto Sanità: the absences the employer pays, by the text.

CCNL 27.10.2025 (pages of the PDF):

- Art. 40 cc. 1 and 11 (pp. 58-60): 18 months of job kept in three years, the
  first nine paid in full, three at 90%, six at 50%.
- Art. 25 c. 3 (p. 36): in probation "lo stesso trattamento economico previsto
  per il personale non in prova".
- Art. 42 c. 1 (p. 62): an injury, "la retribuzione di cui all'art. 59, comma 2,
  lett. c)".
- Art. 45 c. 4 (p. 65): a day of parental leave by the hour is the "orario
  convenzionale di cui all'art. 27, comma 1": 7 hours and 12 minutes on five
  days, 6 hours on six.

CCNL 2.11.2022 art. 62 c. 1 (p. 88): "150 ore per ciascun anno solare".

A nurse has 2,298.21 a month; the day of the engine rounds each element of it.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveTaken,
    SicknessEpisode,
    StudyPermitEvent,
    StudyPermitKind,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import FixedTerm
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.sanita_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("sanita-aran")

_PAY = Decimal("2298.21")
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_END = date(2026, 3, 31)


def _kept(result: PeriodResult) -> Decimal:
    """Return the pay of the month after the deduction of the days.

    Returns:
        The gross less the days off, once.
    """
    return gross_before_public_tfr(result) - paid(result, "_abs")


@pytest.mark.parametrize(
    ("days_before", "share"),
    [(0, "2298.21"), (270, "2068.39"), (360, "1149.11"), (540, "0")],
    ids=["first-nine-months", "three-at-90", "six-at-50", "past-eighteen"],
)
def test_a_whole_month_of_sickness(days_before: int, share: str) -> None:
    """March 2026 sick: 100%, 90% or 50% of 2,298.21, nothing past the 18 months."""
    first = date(2026, 3, 1) - timedelta(days=days_before)
    result = run(3, SicknessEpisode("illness", first, _END))

    assert _kept(result) == pytest.approx(Decimal(share), abs=Decimal("0.02"))


def test_the_same_sick_pay_in_probation() -> None:
    """Ten days of sickness in the second month of a new job: the whole pay."""
    result = run(
        3,
        SicknessEpisode("illness", _WEEK[0], date(2026, 3, 11)),
        hired=date(2026, 1, 12),
        probation_until=date(2026, 5, 12),
    )

    assert _kept(result) == _PAY


def test_an_injury_keeps_the_whole_pay() -> None:
    """The three days of the waiting period and those INAIL insures."""
    result = run(3, WorkInjuryEvent(_WEEK[0], date(2026, 3, 20)))

    assert _kept(result) == _PAY
    assert paid(result, "_crnz") == Decimal("265.19")
    assert paid(result, "_inail") > 0


@pytest.mark.parametrize(
    ("day_hours", "whole", "lost"),
    [("7.2", 5, "0"), ("6", 6, "17.68")],
    ids=["five-day-week", "six-day-week"],
)
def test_the_days_of_parental_leave_by_the_hour(
    day_hours: str, whole: int, lost: str
) -> None:
    """A week of 36 hours is five days of a five-day week, six of a six-day one.

    Five of the thirty days of the whole pay are left (art. 44 c. 3): the sixth
    day has 80% and loses 20% of 6 x 2,298.21 / 156 = 88.39.
    """
    hours = Decimal(day_hours)
    leave = HourlyParentalLeaveEvent(
        tuple(LeaveHours(_WEEK[0] + timedelta(days=n), hours) for n in range(whole)),
        date(2025, 6, 1),
        ParentalLeaveTaken(25, 25, 0),
        hours,
        topped_up_days_before=Decimal(25),
        protection_ended_on=date(2025, 9, 1),
    )
    result = run(3, leave)

    assert paid(result, "_abs") - paid(result, "_own") == Decimal(lost)


def test_the_150_hours_of_study() -> None:
    """The 150th hour is in the pay, the one after it is refused."""

    def study(before: int) -> StudyPermitEvent:
        return StudyPermitEvent(
            _WEEK[0], StudyPermitKind.RIGHT_TO_STUDY, Decimal(1), Decimal(before)
        )

    assert gross_before_public_tfr(run(3, study(149))) == _PAY
    with pytest.raises(InvalidInputError, match="of the 150 the CCNL pays"):
        run(3, study(150))


def test_fixed_term_study_bank_uses_agreed_days_in_the_year() -> None:
    """Art. 62 c. 2, PDF p. 88: 150 x 212 / 365 = 87.1233 hours.

    On the January through July term, five approved March hours after 82
    preserve EUR 2,298.21. Another hour would exceed the prorated allowance.
    """
    term = FixedTerm(term_ends_on=date(2026, 7, 31))
    leave = StudyPermitEvent(
        _WEEK[0], StudyPermitKind.RIGHT_TO_STUDY, Decimal(5), Decimal(82)
    )
    result = run(3, leave, hired=date(2026, 1, 1), fixed_term=term)
    (decision,) = (d for d in result.decisions if d.rule.endswith(".fixed_term_bank"))

    assert gross_before_public_tfr(result) == _PAY
    assert round(Decimal(decision.inputs["hours_granted"]), 4) == Decimal("87.1233")
    with pytest.raises(InvalidInputError, match="hours of right_to_study"):
        run(
            3,
            StudyPermitEvent(
                _WEEK[0], StudyPermitKind.RIGHT_TO_STUDY, Decimal(6), Decimal(82)
            ),
            hired=date(2026, 1, 1),
            fixed_term=term,
        )
