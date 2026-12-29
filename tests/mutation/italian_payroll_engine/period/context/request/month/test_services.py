"""A month the apprenticeship training ends inside is paid by stretches.

Assofarm level 4, hired on 1 January 2023: 1,522.17 a month as an
apprentice in its last phase, 1,652.61 at the level attained.  January 2026
has 27 payable days at the daily quota (31 less four Sundays).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentChange,
    EmploymentPeriod,
    Permanent,
    WeeklyHours,
)
from italian_payroll_engine.period.context.request.month import services
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
    year,
)

_ENGINE = PayrollEngine.bundled()
_WORKER = replace(
    commercio_l4(),
    ccnl_id="farmacie-municipalizzate-assofarm",
    level_code="4",
    employment_period=EmploymentPeriod(date(2023, 1, 1)),
)


def _gross(contract: Apprentice | Permanent, month: int = 1) -> Decimal:
    result = _ENGINE.calculate_period(
        period(replace(_WORKER, contract_type=contract), month)
    )
    return result.period_gross


def _ending(day: date) -> Apprentice:
    return Apprentice(36, training_ends_on=day, hired_on_unemployment_benefit=False)


@pytest.mark.parametrize(
    ("end", "gross"),
    [
        # 12 of 27 days as an apprentice, 15 qualified:
        # 1,522.17 x 12/27 + 1,652.61 x 15/27 = 676.52 + 918.12.
        (date(2026, 1, 14), Decimal("1594.64")),
        # The whole month as an apprentice, the last day included.
        (date(2026, 1, 31), Decimal("1522.17")),
        # The whole month qualified, the training over the month before.
        (date(2025, 12, 31), Decimal("1652.61")),
    ],
)
def test_the_month_of_the_end_pays_each_stretch(end: date, gross: Decimal) -> None:
    """The days up to the end as an apprentice, the days after at the level."""
    assert _gross(_ending(end)) == gross


@pytest.mark.parametrize(
    ("ended", "level_attained"),
    [(date(2026, 1, 13), False), (date(2026, 1, 14), False), (date(2026, 1, 15), True)],
    ids=["before-the-end", "with-the-training", "a-day-after"],
)
def test_an_employment_that_ends_with_the_training(
    ended: date, *, level_attained: bool
) -> None:
    """No day at the level attained unless the employment goes on."""
    worker = replace(
        _WORKER,
        contract_type=_ending(date(2026, 1, 14)),
        employment_period=EmploymentPeriod(date(2023, 1, 1), ended),
    )
    result = _ENGINE.calculate_period(period(worker, 1))
    apprentice = replace(worker, contract_type=_ending(date(2026, 1, 31)))
    whole = _ENGINE.calculate_period(period(apprentice, 1))

    assert (result.period_gross > whole.period_gross) is level_attained


def test_a_month_after_the_end_is_not_split() -> None:
    """February after a January end: the qualified pay."""
    assert _gross(_ending(date(2026, 1, 14)), month=2) == _gross(Permanent(), month=2)


def test_an_end_on_the_first_day_leaves_the_first_day_as_apprentice() -> None:
    """Training over on 1 January: that day as an apprentice, the rest qualified."""
    gross = _gross(_ending(date(2026, 1, 1)))
    assert Decimal("1522.17") < gross < Decimal("1652.61")


def test_a_month_that_cannot_be_split_stays_apprentice(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No daily quota to split the month by: the whole month as an apprentice."""

    def _no_quota(*_: object) -> tuple[Decimal, ...]:
        msg = "no daily quota"
        raise InvalidInputError(msg)

    monkeypatch.setattr(services, "segment_shares", _no_quota)
    assert _gross(_ending(date(2026, 1, 14))) == Decimal("1522.17")


def _january_with_hours(end: date, hours_from: date) -> Decimal:
    """Compute January in the year plan, with 20 hours from ``hours_from``.

    Returns:
        The gross of January, the training over on ``end``.
    """
    employment = replace(
        _WORKER,
        contract_type=_ending(end),
        weekly_hours=WeeklyHours(Decimal(40)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    plan = year(
        employment,
        changes=(EmploymentChange(hours_from, weekly_hours=WeeklyHours(Decimal(20))),),
    )
    first = _ENGINE.calculate_competence_year(plan).period_results[0]
    return first.period_gross


def _alone(contract: Apprentice | Permanent, hours: int) -> Decimal:
    worker = replace(
        _WORKER,
        contract_type=contract,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    return _ENGINE.calculate_period(period(worker, 1)).period_gross


@pytest.mark.parametrize(
    ("end", "hours_from", "apprentice_full", "qualified_full", "qualified_half"),
    [
        # Training over on the 14th, 20 hours from the 15th: 12 payable days
        # as a full-time apprentice, 15 qualified at half time.
        (date(2026, 1, 14), date(2026, 1, 15), 12, 0, 15),
        # Over on the 1st: one day as an apprentice, 13 qualified full time.
        (date(2026, 1, 1), date(2026, 1, 15), 1, 11, 15),
        # Hours first, training later: 1-9 apprentice full, 10-19 apprentice
        # half, then qualified at half time.
        (date(2026, 1, 19), date(2026, 1, 10), 8, 0, 11),
    ],
    ids=["14th-and-15th", "1st", "hours-before-the-end"],
)
def test_the_end_of_training_holds_when_the_hours_change(
    end: date,
    hours_from: date,
    apprentice_full: int,
    qualified_full: int,
    qualified_half: int,
) -> None:
    """Each stretch at the contract and the hours of its first day."""
    days = {
        "apprentice_full": (_alone(_ending(date(2026, 12, 31)), 40), apprentice_full),
        "apprentice_half": (
            _alone(_ending(date(2026, 12, 31)), 20),
            27 - apprentice_full - qualified_full - qualified_half,
        ),
        "qualified_full": (_alone(Permanent(), 40), qualified_full),
        "qualified_half": (_alone(Permanent(), 20), qualified_half),
    }
    expected = sum((gross * count / 27 for gross, count in days.values()), Decimal(0))
    assert abs(_january_with_hours(end, hours_from) - expected) <= Decimal("0.03")


def test_a_training_over_on_the_last_day_keeps_the_hours_split_only() -> None:
    """Over on 31 January: the whole month as an apprentice, by its hours."""
    assert abs(
        _january_with_hours(date(2026, 1, 31), date(2026, 1, 15))
        - (
            _alone(_ending(date(2026, 12, 31)), 40) * 12 / 27
            + _alone(_ending(date(2026, 12, 31)), 20) * 15 / 27
        )
    ) <= Decimal("0.03")
