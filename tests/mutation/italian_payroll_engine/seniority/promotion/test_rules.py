"""The levels a worker moves through, and the promotion in force on each."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import SeniorityPromotion
from italian_payroll_engine.seniority.promotion.policies import promotion_months
from italian_payroll_engine.seniority.promotion.rules import (
    before_promotion,
    moved,
    trail_of,
    with_promotion,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_MARCH, _MAY, _JULY = date(2026, 3, 10), date(2026, 5, 1), date(2026, 7, 1)
_FROM_4 = SeniorityPromotion(_MARCH, "4")
_FROM_5 = SeniorityPromotion(date(2024, 1, 1), "5")


@pytest.mark.parametrize(
    ("levels", "promotion"),
    [
        (("3",), _FROM_4),
        (("3", "4"), None),
        (("3", "2"), SeniorityPromotion(_MAY, "3", _FROM_4)),
        (("3", "2", "4"), None),
        (("3", "2", "3"), _FROM_4),
        (("3", "4", "3"), SeniorityPromotion(_JULY, "4")),
        (("4",), None),
    ],
)
def test_the_promotion_after_the_moves_of_a_worker_of_level_4(
    levels: tuple[str, ...], promotion: SeniorityPromotion | None
) -> None:
    """A level held before puts back its promotion, any other is a new one."""
    trail = trail_of("4", None)
    for level, day in zip(levels, (_MARCH, _MAY, _JULY), strict=False):
        trail = moved(trail, level, day)

    assert trail[-1] == (levels[-1], promotion)


def test_a_stated_promotion_is_put_back() -> None:
    """Promoted from 5 in 2024, then 3 and back: the promotion of 2024."""
    trail = moved(trail_of("4", _FROM_5), "3", _MARCH)

    assert moved(trail, "4", _MAY)[-1] == ("4", _FROM_5)
    assert moved(trail, "5", _MAY) == (("5", None),)
    assert moved(trail, "2", _MAY)[-1] == (
        "2",
        SeniorityPromotion(_MAY, "3", SeniorityPromotion(_MARCH, "4", _FROM_5)),
    )


def test_the_level_before_keeps_its_own_promotion() -> None:
    """From 5 to 4 to 3: on 4 the promotion of 2024, on 5 none."""
    seniority = with_promotion(
        new_hire(2025), trail_of("3", SeniorityPromotion(_MARCH, "4", _FROM_5))
    )
    on_4 = before_promotion(seniority)

    assert on_4 is not None
    assert on_4.promotion == _FROM_5
    on_5 = before_promotion(on_4)
    assert on_5 == new_hire(2025)
    assert before_promotion(on_5) is on_5
    assert before_promotion(None) is None


@pytest.mark.parametrize("day", [_MARCH, _MAY])
def test_the_earlier_promotion_is_of_an_earlier_day(day: date) -> None:
    """Refused on the same day and after it."""
    with pytest.raises(InvalidInputError, match="is not before") as refused:
        SeniorityPromotion(_MARCH, "4", SeniorityPromotion(day, "5"))

    assert refused.value.field == "SeniorityPromotion.earlier"
    assert refused.value.feature == "employment_facts"


def test_the_seniority_takes_the_last_promotion() -> None:
    """The months stay; a seniority that is not stated stays so."""
    seniority = new_hire(2025)
    promoted = with_promotion(seniority, moved(trail_of("4", None), "3", _MARCH))

    assert promoted is not None
    assert (promoted.months, promoted.promotion) == (seniority.months, _FROM_4)
    assert with_promotion(promoted, trail_of("4", None)) == seniority
    assert with_promotion(None, trail_of("4", None)) is None


def test_restart_clock_only_on_a_qualifying_nomination() -> None:
    """The new clock ages in calendar months, without applying it to legacy hires."""
    rules = load_ccnl("bancari-abi").parameters.seniority_increments
    hire = date(2000, 1, 1)
    fact = new_hire(2000)
    promoted = replace(fact, promotion=SeniorityPromotion(date(2022, 3, 15), "QD3"))
    day = date(2026, 3, 1)
    assert promotion_months(rules, "QD4", promoted, hire, day) == 48
    assert promotion_months(rules, "QD2", promoted, hire, day) is None
    assert promotion_months(rules, "QD3", promoted, hire, day) is None
    assert promotion_months(rules, "QD4", None, hire, day) is None
    assert promotion_months(rules, "QD4", fact, hire, day) is None
    assert promotion_months(rules, "QD4", promoted, None, day) is None
    assert promotion_months(rules, "QD4", promoted, date(1995, 7, 1), day) is None
    assert promotion_months(rules, "QD4", promoted, hire, date(2022, 2, 1)) is None
    assert (
        promotion_months(
            rules.model_copy(update={"promotion_restart_hired_after": None}),
            "QD4",
            promoted,
            hire,
            day,
        )
        == 48
    )
