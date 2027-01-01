"""The notice period a resignation opens."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.resignation.rules import (
    resignation_period,
    resignation_unworked_days,
)
from italian_payroll_engine.termination.notice.types import NoticeStart
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

_R = TerminationCause.RESIGNATION


def _band(**changes: object) -> NoticeBand:
    facts: dict[str, object] = {"levels": ("D",), "causes": (_R,), "months": 1}
    return NoticeBand.model_validate(facts | changes)


def _poste(band: NoticeBand, **changes: object) -> object:
    work = load_ccnl("poste-italiane-k700").work_rules
    assert work is not None
    assert work.notice is not None
    return work.notice.model_copy(update={"bands": (band,)} | changes)


def _days(received: date, **facts: object) -> tuple[date, date] | None:
    period = resignation_period(NoticeIndemnityEvent(received), _terms(**facts))
    return None if period is None else (period.first_day, period.last_day)


def test_a_fixed_term_ratio_shortens_the_notice_of_the_band() -> None:
    """365 days hold 24 completed blocks of 15: halved up, 12 days."""
    work = load_ccnl("universita-aran").work_rules
    assert work is not None
    assert work.notice is not None
    rules = _poste(
        _band(),
        fixed_term_contract_notice=work.notice.fixed_term_contract_notice,
        fixed_term_resignation=None,
    )

    assert _days(
        date(2026, 1, 1),
        rules=rules,
        fixed_term=FixedTerm(term_ends_on=date(2026, 12, 31)),
        hired_on=date(2026, 1, 1),
        permanent=False,
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    ) == (date(2026, 1, 2), date(2026, 1, 13))


@pytest.mark.parametrize(
    ("ended_on", "first", "last"),
    [
        (date(2026, 1, 31), date(2026, 2, 1), date(2026, 3, 2)),
        (date(2026, 1, 15), date(2026, 1, 2), date(2026, 2, 1)),
    ],
    ids=["at_the_end_of_the_training", "before_it"],
)
def test_the_training_end_notice_needs_the_employment_to_reach_it(
    ended_on: date, first: date, last: date
) -> None:
    """Thirty days from 1 February, else the month of the band."""
    rules = _poste(_band(), starts="day_after", apprentice_end_days=30)

    assert _days(
        date(2026, 1, 1),
        rules=rules,
        training_ended_on=date(2026, 1, 31),
        ended_on=ended_on,
    ) == (first, last)


def test_the_notice_starts_when_the_ccnl_says() -> None:
    """Received on 3 January, the month runs from the 16th."""
    rules = _poste(_band(), starts="first_or_sixteenth")

    assert _days(date(2026, 1, 3), rules=rules) == (
        date(2026, 1, 16),
        date(2026, 2, 15),
    )


def test_working_days_are_counted_on_the_week_of_the_worker() -> None:
    """Ten working days of a five-day week from Saturday 3 January 2026.

    5, 7, 8 and 9, 12 to 16, and 19 January: the 6th is Epiphany.
    """
    rules = _poste(_band(months=0, days=10, working_days=True), starts="day_after")

    assert _days(
        date(2026, 1, 2),
        rules=rules,
        week_days=5,
        holidays=load_national_holidays(),
    ) == (date(2026, 1, 3), date(2026, 1, 19))


def test_an_act_before_the_new_start_rule_opens_notice_the_day_after() -> None:
    """The act on 3 January predates the switch to the 1st or 16th."""
    rules = _poste(
        _band(), starts=NoticeStart.FIRST_OR_SIXTEENTH, starts_from=date(2026, 1, 4)
    )

    assert _days(date(2026, 1, 3), rules=rules) == (
        date(2026, 1, 4),
        date(2026, 2, 3),
    )


def test_notice_starts_on_the_first_scheduled_day_of_the_next_week() -> None:
    """After Friday 6 March, a Tuesday-Friday schedule starts on the 10th."""
    rules = _poste(
        _band(
            months=0,
            days=14,
            scheduled_hours=True,
            starts=NoticeStart.NEXT_WORKING_WEEK,
        )
    )
    pattern = WorkPattern(weekday_hours=tuple(map(Decimal, (0, 10, 10, 10, 10, 0, 0))))

    assert _days(date(2026, 3, 6), rules=rules, work_pattern=pattern) == (
        date(2026, 3, 10),
        date(2026, 3, 23),
    )


def test_unworked_resignation_days_stop_at_the_agreed_term() -> None:
    """Art. 58: 15 days from 2 April, but only 8 to 10 April are owed."""
    work = load_ccnl("alimentari-pmi-unionalimentari").work_rules
    assert work is not None
    assert work.notice is not None
    ended = date(2026, 4, 7)
    terms = _terms(
        rules=work.notice,
        level="5",
        category=WorkerCategory.IMPIEGATO,
        ended_on=ended,
        permanent=False,
        fixed_term=FixedTerm(term_ends_on=date(2026, 4, 10)),
    )

    assert (
        resignation_unworked_days(NoticeIndemnityEvent(date(2026, 4, 1)), terms, ended)
        == 3
    )
