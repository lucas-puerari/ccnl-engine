"""Waiting days paid by the absences of the calendar year before.

Legno arredamento art. 76 B: 50% for an illness of at most nine days after more
than three absences "nel precedente anno solare", else 100%.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.sickness.comporto.models import ComportoWindow
from italian_payroll_engine.sickness.cumulation.handlers import year_issues
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.previous.rules import (
    previous_year_issues,
    previous_year_rate,
)
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.integration.condition.models import (
    CarenzaByEvent,
    ShortAbsenceReduction,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present

_ONE, _HALF = Decimal(1), Decimal("0.5")
_SHORT = ShortAbsenceReduction(
    max_days=9, from_event=5, first_days=3, rates=(_HALF,), counted_year="previous"
)
_RULES = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    comporto_windows=(
        ComportoWindow(
            seniority_months_from=0,
            window_months=30,
            comporto_days=395,
            window_days=910,
        ),
    ),
    short_absences=_SHORT,
)
_MAY = SicknessEpisode("may", date(2026, 5, 4), date(2026, 5, 8))


def _past(*starts: date) -> tuple[SicknessEpisode, ...]:
    return tuple(SicknessEpisode(f"past-{d.isoformat()}", d, d) for d in starts)


_FOUR = _past(date(2025, 1, 1), date(2025, 4, 1), date(2025, 7, 1), date(2025, 12, 31))


def _year(
    earlier: tuple[SicknessEpisode, ...] = _FOUR,
    episode: SicknessEpisode = _MAY,
    *,
    known: date | None = None,
    hired: date | None = None,
    carried: bool = True,
    rules: SicknessRules = _RULES,
    offset: int = 0,
) -> YearTreatment:
    worker = SicknessWorker(known_from=known, hired_on=hired, history_carried=carried)
    return YearTreatment(rules, episode, earlier, worker, lambda _: _ONE, offset)


def test_after_four_absences_the_first_three_days_are_half() -> None:
    """The first and the last day of 2025 count; the fourth day is whole."""
    year = _year()

    assert [previous_year_rate(year, n) for n in (1, 2, 3, 4)] == [
        _HALF,
        _HALF,
        _HALF,
        _ONE,
    ]
    assert year.carenza_rate == _HALF
    assert year.day(3, date(2026, 5, 6)).carenza_rate == _HALF
    assert year.day(4, date(2026, 5, 7)).carenza_rate == _ONE


@pytest.mark.parametrize(
    "earlier",
    [
        pytest.param(_FOUR[:3], id="three"),
        pytest.param((*_FOUR[:3], *_past(date(2024, 12, 31))), id="year-before-last"),
        pytest.param((*_FOUR[:3], *_past(date(2026, 1, 1))), id="year-of-the-illness"),
        pytest.param(
            (*_FOUR[:3], replace(_FOUR[3], relapse_of=_FOUR[2].episode_id)),
            id="relapse",
        ),
        pytest.param(
            (*_FOUR[:3], replace(_FOUR[3], episode_id="work-injury:2025-12-31")),
            id="work-injury",
        ),
    ],
)
def test_three_absences_or_fewer_pay_the_whole(
    earlier: tuple[SicknessEpisode, ...],
) -> None:
    """Other years, a relapse and a work injury are no absence of the clause."""
    assert previous_year_rate(_year(earlier), 1) == _ONE


def test_an_absence_of_any_length_counts() -> None:
    """The clause counts the times, not the days."""
    long = replace(_FOUR[0], ended_on=date(2025, 3, 20))

    assert previous_year_rate(_year((long, *_FOUR[1:])), 1) == _HALF


@pytest.mark.parametrize(
    ("last", "offset", "rate"),
    [(12, 0, _HALF), (13, 0, _ONE), (8, 4, _HALF), (8, 5, _ONE)],
    ids=["nine-days", "ten-days", "nine-with-relapse", "ten-with-relapse"],
)
def test_more_than_nine_days_are_whole(last: int, offset: int, rate: Decimal) -> None:
    """Nine days from 4 May end on the 12th; the days it continues count."""
    episode = replace(_MAY, ended_on=date(2026, 5, last))

    assert previous_year_rate(_year(episode=episode, offset=offset), 1) == rate


def test_a_relapse_reads_the_year_before_its_illness() -> None:
    """An illness of December 2025 that comes back counts the year 2024."""
    first = _FOUR[3]
    relapse = SicknessEpisode(
        "back", date(2026, 1, 7), date(2026, 1, 8), relapse_of=first.episode_id
    )
    before = _past(
        date(2024, 1, 1), date(2024, 2, 1), date(2024, 3, 1), date(2024, 4, 1)
    )

    assert previous_year_rate(_year(_FOUR, relapse, offset=1), 2) == _ONE
    assert previous_year_rate(_year((*before, first), relapse, offset=1), 2) == _HALF


def test_without_the_clause_nothing_changes() -> None:
    """Every other agreement: whole, and no notice."""
    plain = _RULES.model_copy(update={"short_absences": None})
    year = _year(rules=plain, known=date(2026, 1, 1))

    assert previous_year_rate(year, 1) == _ONE
    assert previous_year_issues(year) == []


def test_a_year_not_recorded_is_a_notice() -> None:
    """Paid in full; the payslip stays payable."""
    year = _year((), known=date(2025, 1, 2))

    (issue,) = previous_year_issues(year)
    assert issue.code == "sickness_previous_year_unknown"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "sickness_known_from"
    assert issue.capability == "sickness"
    assert not issue.blocks
    assert issue.message == (
        "sickness episode 'may': the waiting days are paid less after too many "
        "absences in the year before, which is not recorded in full: they are "
        "paid in full; state the episodes of that year and "
        "OpeningBalances.sickness_known_from"
    )
    assert issue in year_issues(_MAY, year)
    assert year.carenza_rate == _ONE


@pytest.mark.parametrize(
    ("known", "hired", "earlier", "last"),
    [
        pytest.param(None, None, (), 8, id="all-recorded"),
        pytest.param(date(2025, 1, 1), None, (), 8, id="from-january"),
        pytest.param(date(2026, 1, 1), date(2026, 1, 1), (), 8, id="hired-after"),
        pytest.param(date(2026, 3, 1), date(2026, 2, 1), (), 8, id="hired-later"),
        pytest.param(date(2026, 1, 1), None, _FOUR, 8, id="already-four"),
        pytest.param(date(2026, 1, 1), None, (), 13, id="long-illness"),
    ],
)
def test_no_notice_when_the_rate_is_settled(
    known: date | None,
    hired: date | None,
    earlier: tuple[SicknessEpisode, ...],
    last: int,
) -> None:
    """A complete year, a later hire, four absences already, or ten days."""
    episode = replace(_MAY, ended_on=date(2026, 5, last))

    year = _year(earlier, episode, known=known, hired=hired)
    assert previous_year_issues(year) == []


@pytest.mark.parametrize(
    ("hired", "carried", "asked"),
    [
        pytest.param(None, False, 1, id="hire-not-stated"),
        pytest.param(date(2025, 12, 31), False, 1, id="hired-on-the-last-day"),
        pytest.param(date(2026, 1, 1), False, 0, id="hired-after"),
        pytest.param(date(2019, 1, 1), True, 0, id="state-of-before"),
    ],
)
def test_a_run_without_the_payroll_of_before_asks(
    hired: date | None, asked: int, *, carried: bool
) -> None:
    """Nobody said how often the worker was ill in 2025."""
    year = _year((), hired=hired, carried=carried)

    assert len(previous_year_issues(year)) == asked
    assert year.carenza_rate == _ONE


def test_a_hire_within_the_year_before_still_asks() -> None:
    """Hired in March 2025 and recorded from June: the spring is missing."""
    year = _year((), known=date(2025, 6, 1), hired=date(2025, 3, 1))
    assert len(previous_year_issues(year)) == 1
    whole = _year((), known=date(2025, 3, 1), hired=date(2025, 3, 1))
    assert previous_year_issues(whole) == []


@pytest.mark.parametrize(
    "update",
    [
        pytest.param(
            {"short_absences": _SHORT.model_copy(update={"counted_year": "same"})},
            id="same-year",
        ),
        pytest.param({"comporto_windows": ()}, id="no-window"),
        pytest.param(
            {"carenza_by_event": CarenzaByEvent(from_event=3, rates=(_HALF,))},
            id="two-counts",
        ),
    ],
)
def test_the_clause_needs_a_window_and_no_other_count(
    update: dict[str, object],
) -> None:
    """Refused rather than left unread."""
    data = {**_RULES.model_dump(), **update}

    with pytest.raises(ValidationError, match="short_absences outside a cumulation"):
        SicknessRules.model_validate(data)


def test_a_cumulation_counts_the_same_year() -> None:
    """Federmeccanica: the previous year would not be read there."""
    work = present(load_ccnl("metalmeccanico-federmeccanica").work_rules)
    cumulation = present(present(work.sickness_rules).cumulation)
    short = present(cumulation.short_absences)
    assert short.counted_year == "same"

    with pytest.raises(ValidationError, match="absences of the same year"):
        type(cumulation).model_validate({
            **cumulation.model_dump(),
            "short_absences": {**short.model_dump(), "counted_year": "previous"},
        })
