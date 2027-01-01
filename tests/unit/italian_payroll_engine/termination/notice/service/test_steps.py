"""Annual notice thresholds and worker-favourable division."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.service.steps.rules import (
    AnnualNoticeSteps,
    stepped_notice,
)

_STEPS = AnnualNoticeSteps(
    after_months=24, days_per_year=15, rounding_months=6, cap_months=4
)


@pytest.mark.parametrize(
    ("day", "extra"),
    [
        (date(2026, 6, 30), (0, 0)),
        (date(2026, 7, 1), (0, 15)),
        (date(2026, 7, 2), (0, 15)),
        (date(2033, 6, 30), (0, 105)),
        (date(2033, 7, 1), (4, 0)),
        (date(2033, 7, 2), (4, 0)),
        (date(2034, 7, 1), (4, 0)),
        (date(2024, 1, 1), (0, 0)),
    ],
)
def test_annual_steps_at_the_threshold(day: date, extra: tuple[int, int]) -> None:
    """The half-year threshold is inclusive and the cap is in calendar months."""
    fact = SeniorityFact.since(date(2024, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    assert _STEPS.addition(fact.months_at(day)) == extra


@pytest.mark.parametrize(
    ("steps", "divisor", "up", "expected"),
    [
        (None, 1, True, (9, 0)),
        (_STEPS, 1, True, (9, 15)),
        (_STEPS, 4, False, (2, 11)),
        (_STEPS, 4, True, (2, 12)),
        (_STEPS, 2, False, (4, 22)),
        (None, 2, True, (4, 15)),
    ],
)
def test_fraction_of_calendar_notice(
    steps: AnnualNoticeSteps | None, divisor: int, up: bool, expected: tuple[int, int]
) -> None:
    """Keep whole calendar months and round only the residual days."""
    band = NoticeBand(
        levels=("1",),
        causes=(TerminationCause.DISMISSAL,),
        months=9,
        annual_steps=steps,
        notice_divisor=divisor,
    )
    resolved = stepped_notice(band, 30, round_up=up)
    assert (resolved.months, resolved.days) == expected
    assert resolved.annual_steps is None
    assert resolved.notice_divisor == 1


@pytest.mark.parametrize(
    "fields",
    [
        {"notice_divisor": 0},
        {"notice_divisor": 2, "working_days": True},
        {"annual_steps": _STEPS, "days_per_year": 10},
        {"annual_steps": _STEPS, "indemnity_months": 2},
        {"annual_steps": {**_STEPS.model_dump(), "rounding_months": 13}},
    ],
)
def test_conflicting_terms_are_rejected(fields: dict[str, object]) -> None:
    """A fraction or step operates on one unambiguous calendar and pay basis."""
    with pytest.raises(ValidationError):
        NoticeBand.model_validate({
            "levels": ["1"],
            "causes": ["dismissal"],
            "months": 8,
            **fields,
        })
