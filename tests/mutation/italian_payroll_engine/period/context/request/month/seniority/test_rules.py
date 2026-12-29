"""The promotion in force on each stretch of a month.

A stretch at the level of the run has the seniority the run states, so the last
one agrees with what else the run pays: a promotion left out stays so.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from itertools import starmap

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import SeniorityPromotion
from italian_payroll_engine.period.context.request.month.seniority.rules import (
    stretch_seniorities,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_SENIORITY = new_hire(2020)
_IN_2024 = SeniorityPromotion(date(2024, 1, 1), "5")
_ON_THE_TENTH = SeniorityPromotion(date(2026, 3, 10), "4")
_DAYS = (date(2026, 3, 1), date(2026, 3, 10), date(2026, 3, 21))


def _request(
    promotion: SeniorityPromotion | None, segments: tuple[MonthSegment, ...]
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 28),
        ccnl_id="commercio-confcommercio",
        level_code=segments[-1].level_code,
        opening_state=PeriodState.zero(),
        seniority=replace(_SENIORITY, promotion=promotion),
        month_segments=segments,
    )


def _segments(*levels: str) -> tuple[MonthSegment, ...]:
    return tuple(starmap(MonthSegment, zip(_DAYS, levels, strict=False)))


@pytest.mark.parametrize(
    ("stated", "levels", "promotions"),
    [
        (None, ("4", "3", "4"), (None, _ON_THE_TENTH, None)),
        (_IN_2024, ("4", "3", "4"), (_IN_2024, _ON_THE_TENTH, _IN_2024)),
        (_ON_THE_TENTH, ("4", "3"), (None, _ON_THE_TENTH)),
        (None, ("4", "3"), (None, None)),
    ],
    ids=["none-stated", "an-older-one", "that-of-the-month", "left-out"],
)
def test_the_changes_of_the_month_give_the_promotion(
    stated: SeniorityPromotion | None,
    levels: tuple[str, ...],
    promotions: tuple[SeniorityPromotion | None, ...],
) -> None:
    """Without a seniority on the stretches."""
    found = stretch_seniorities(_request(stated, _segments(*levels)))

    assert found == tuple(replace(_SENIORITY, promotion=p) for p in promotions)


def test_a_stretch_with_its_seniority_keeps_it() -> None:
    """A stretch begun in February: level 3 since the 10th of that month."""
    since = replace(_SENIORITY, promotion=SeniorityPromotion(date(2026, 2, 10), "4"))
    first, second = _segments("3", "4")
    segments = (replace(first, seniority=since), replace(second, seniority=_SENIORITY))

    assert stretch_seniorities(_request(None, segments)) == (since, _SENIORITY)


def test_no_seniority_stated() -> None:
    """None on each stretch."""
    request = replace(_request(None, _segments("4", "3")), seniority=None)

    assert stretch_seniorities(request) == (None, None)
