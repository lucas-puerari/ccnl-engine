"""The parts of a placed fixed term and the level each day of a run is at."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from itertools import starmap

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.entry.term.rules import (
    on_term_level,
    part_starts,
)
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.errors import (
    InvalidInputError,
    MissingRequiredFactError,
    UnknownLevelError,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_ID = "comunicazione-artigianato-confartigianato"
_CCNL = load_ccnl(_ID)
_RULE = _CCNL.fixed_term_entry_pay

_PART_TIME = WeeklyHours(Decimal(20))


def _request(
    hired: date | None = date(2026, 1, 15),
    *,
    months: int | None = 4,
    month: int = 3,
    level: str = "4",
    ends: date | None = None,
    run: PayrollRun | None = None,
    segments: tuple[MonthSegment, ...] = (),
    hours: WeeklyHours | None = None,
) -> PeriodCalculationRequest:
    """Return a month of 2026 of a worker on the entry pay of a fixed term.

    Returns:
        The request, at the level of the duties.
    """
    return PeriodCalculationRequest(
        period_id=PeriodId(2026, month),
        payment_date=date(2026, month, 27),
        ccnl_id=_ID,
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(20)),
        contract_type=FixedTerm(
            planned_months=months, term_ends_on=ends, entry_pay=True
        ),
        employment_period=None if hired is None else EmploymentPeriod(hired),
        run=run,
        month_segments=segments,
        weekly_hours=hours,
    )


def _stretches(
    request: PeriodCalculationRequest,
) -> list[tuple[date, str, WeeklyHours | None]]:
    """Return the start, level and hours of each stretch of the placed month.

    Returns:
        One tuple a stretch, empty for a month at one level.
    """
    placed = on_term_level(request, _CCNL)
    return [(s.starts_on, s.level_code, s.weekly_hours) for s in placed.month_segments]


@pytest.mark.parametrize(
    ("below", "months", "starts"),
    [
        ((2, 1), 12, [(2026, 1, 31), (2026, 7, 31)]),
        ((2, 1), 3, [(2026, 1, 31), (2026, 2, 28)]),
        ((2, 1), 1, [(2026, 1, 31), (2026, 1, 31)]),
        ((3, 2, 1), 10, [(2026, 1, 31), (2026, 4, 30), (2026, 7, 31)]),
    ],
)
def test_the_first_day_of_each_part(
    below: tuple[int, ...], months: int, starts: list[tuple[int, int, int]]
) -> None:
    """Whole months, the earlier parts the shorter ones."""
    assert _RULE is not None
    rule = _RULE.model_copy(update={"levels_below": below})

    found = part_starts(rule, date(2026, 1, 31), months)

    assert list(found) == list(starmap(date, starts))


def test_a_part_that_starts_inside_the_month_splits_it() -> None:
    """Level 4 is two ranks up from 5: four months from 15 January halve in March."""
    request = _request(hours=_PART_TIME)

    assert on_term_level(request, _CCNL).level_code == "5bis"
    assert _stretches(request) == [
        (date(2026, 3, 1), "5", _PART_TIME),
        (date(2026, 3, 15), "5bis", _PART_TIME),
    ]


@pytest.mark.parametrize(
    ("hired", "months", "month", "split_on"),
    [
        (date(2026, 1, 2), 4, 3, date(2026, 3, 2)),
        (date(2026, 1, 31), 2, 2, date(2026, 2, 28)),
    ],
    ids=["second_day", "last_day"],
)
def test_a_part_may_start_on_any_day_after_the_first(
    hired: date, months: int, month: int, split_on: date
) -> None:
    """The stretch before it runs from the first of the month."""
    request = _request(hired, months=months, month=month)

    assert _stretches(request) == [
        (split_on.replace(day=1), "5", None),
        (split_on, "5bis", None),
    ]


@pytest.mark.parametrize(
    ("hired", "months", "month", "level"),
    [
        (date(2026, 1, 1), 4, 3, "5bis"),
        (date(2026, 1, 1), 12, 3, "5"),
        (date(2026, 1, 15), 4, 1, "5"),
    ],
    ids=["part_from_the_first", "part_after_the_month", "month_of_the_hire"],
)
def test_a_month_of_one_part_is_not_split(
    hired: date, months: int, month: int, level: str
) -> None:
    """The whole month is at the level of the part."""
    placed = on_term_level(_request(hired, months=months, month=month), _CCNL)

    assert (placed.level_code, placed.month_segments) == (level, ())


@pytest.mark.parametrize(
    "run", [PayrollRun.thirteenth(2026, 3), PayrollRun.fourteenth(2026, 3)]
)
def test_an_extra_month_run_takes_the_level_of_the_last_day(run: PayrollRun) -> None:
    """It pays no days of the month, so it has no stretches."""
    placed = on_term_level(_request(run=run), _CCNL)

    assert (placed.level_code, placed.month_segments) == ("5bis", ())


@pytest.mark.parametrize("level", ["5", "6"])
def test_the_lowest_level_is_the_floor(level: str) -> None:
    """Two ranks below level 5 there is only level 6."""
    placed = on_term_level(_request(date(2026, 3, 1), month=3, level=level), _CCNL)

    assert placed.level_code == "6"


def test_a_promotion_in_the_month_is_placed_below_its_own_level() -> None:
    """Level 3 from the 10th, and the second half of the term from the 15th."""
    request = _request(
        level="3",
        segments=(
            MonthSegment(date(2026, 3, 1), "4"),
            MonthSegment(date(2026, 3, 10), "3"),
        ),
    )

    assert on_term_level(request, _CCNL).level_code == "4"
    assert _stretches(request) == [
        (date(2026, 3, 1), "5", None),
        (date(2026, 3, 10), "5bis", None),
        (date(2026, 3, 15), "4", None),
    ]


def test_a_level_the_ccnl_lacks_is_refused() -> None:
    """The level of the duties must be on the ladder."""
    with pytest.raises(UnknownLevelError) as error:
        on_term_level(_request(level="9"), _CCNL)

    assert (error.value.level_code, error.value.ccnl_id) == ("9", _ID)


@pytest.mark.parametrize(
    ("hired", "months"),
    [(None, 12), (date(2026, 1, 15), None)],
    ids=["no_employment_period", "no_planned_months"],
)
def test_the_length_of_the_term_is_needed(
    hired: date | None, months: int | None
) -> None:
    """Without the hire and the months no part can be dated."""
    with pytest.raises(MissingRequiredFactError) as error:
        on_term_level(_request(hired, months=months), _CCNL)

    assert str(error.value) == (
        "the level of a fixed term on the entry pay depends on its length"
    )
    assert (error.value.feature, error.value.ruleset) == ("base_salary", _ID)
    assert error.value.remediation == (
        "State Employment.employment_period and FixedTerm.planned_months."
    )


@pytest.mark.parametrize(
    ("months", "ends"),
    [(24, None), (12, date(2028, 1, 14))],
    ids=["agreed_for_24_months", "extended_to_the_last_day_of_24"],
)
def test_a_term_of_at_most_24_months_is_placed(months: int, ends: date | None) -> None:
    """Hired on 15 January 2026, the 24 months end on 14 January 2028."""
    placed = on_term_level(_request(months=months, ends=ends), _CCNL)

    assert placed.level_code == "5"


@pytest.mark.parametrize(
    ("agreement", "months", "ends", "message"),
    [
        (
            _ID,
            25,
            None,
            f"the entry pay of a fixed term is for 24 months at most in {_ID}, extensions included",
        ),
        (
            _ID,
            25,
            date(2027, 1, 1),
            f"the entry pay of a fixed term is for 24 months at most in {_ID}, extensions included",
        ),
        (
            _ID,
            12,
            date(2028, 1, 15),
            f"the entry pay of a fixed term is for 24 months at most in {_ID}, extensions included",
        ),
        (
            "commercio-confcommercio",
            4,
            None,
            "commercio-confcommercio sets no entry pay of a fixed term",
        ),
    ],
    ids=["agreed_for_25_months", "agreed_too_long", "extended_past_24", "no_clause"],
)
def test_entry_pay_requires_a_clause_and_a_term_within_its_limit(
    agreement: str, months: int, ends: date | None, message: str
) -> None:
    """A reduction in rank needs an applicable clause and cannot outlast its limit."""
    request = replace(_request(months=months, ends=ends), ccnl_id=agreement)

    with pytest.raises(InvalidInputError) as error:
        on_term_level(request, load_ccnl(agreement))

    assert str(error.value) == message
    assert (error.value.field, error.value.feature) == (
        "FixedTerm.entry_pay",
        "base_salary",
    )


def test_a_level_of_the_employer_subsector_is_on_the_ladder() -> None:
    """With 5bis for one sub-sector alone, its employer places a level 4 there."""
    levels = tuple(
        level.model_copy(update={"subsectors": ("press",)})
        if level.code == "5bis"
        else level
        for level in _CCNL.levels
    )
    ccnl = _CCNL.model_copy(update={"levels": levels})
    request = replace(
        _request(date(2026, 1, 1)),
        employer=EmployerProfile(headcount=Headcount(20), subsector="press"),
    )

    assert on_term_level(request, ccnl).level_code == "5bis"
