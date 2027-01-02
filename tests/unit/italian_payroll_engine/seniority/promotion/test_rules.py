"""The levels a worker moves through, and the promotion in force on each."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import SeniorityFact, SeniorityPromotion
from italian_payroll_engine.seniority.freeze.models import SeniorityFreeze
from italian_payroll_engine.seniority.promotion.policies import (
    legacy_promotion_clocks,
    restart_passage,
)
from italian_payroll_engine.seniority.promotion.rules import (
    before_promotion,
    moved,
    trail_of,
    with_promotion,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.seniority.models import SeniorityIncrements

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


def promotion_months(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact,
    hired: date | None,
    pay: date,
) -> int | None:
    """Read the day-based compatibility path.

    Returns:
        The nomination override, if any.
    """
    return legacy_promotion_clocks(
        rules, level, fact, hired, pay, rules.step_start.default, fact.months
    )[0]


def test_restart_clock_only_on_a_qualifying_nomination() -> None:
    """The new clock ages in calendar months, without applying it to legacy hires."""
    rules = load_ccnl("bancari-abi").parameters.seniority_increments
    hire = date(2000, 1, 1)
    fact = new_hire(2000)
    promoted = replace(fact, promotion=SeniorityPromotion(date(2022, 3, 15), "QD2"))
    day = date(2026, 3, 1)
    assert promotion_months(rules, "QD4", promoted, hire, day) == 48
    assert promotion_months(rules, "QD2", promoted, hire, day) is None
    assert promotion_months(rules, "QD3", promoted, hire, day) == 48
    assert restart_passage(rules, "QD4", None, hire) is None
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


def test_qd4_keeps_a_stated_qd3_clock_without_restarting_it() -> None:
    """The QD4 change in February does not move the QD3 step due in March."""
    rules = load_ccnl("bancari-abi").parameters.seniority_increments
    hire, march = date(2000, 1, 1), date(2026, 3, 1)
    promoted = SeniorityPromotion(date(2026, 2, 1), "QD3")
    fact = replace(new_hire(2000), promotion=promoted)
    assert promotion_months(rules, "QD3", fact, hire, march) is None
    assert promotion_months(rules, "QD4", fact, hire, march) is None
    earlier = SeniorityPromotion(date(2022, 3, 15), "QD2")
    fact = replace(fact, promotion=replace(promoted, earlier=earlier))
    assert promotion_months(rules, "QD4", fact, hire, promoted.effective_on) == 47
    assert promotion_months(rules, "QD4", fact, hire, march) == 48


def test_award_anchored_before_nomination_uses_zero_on_the_new_clock() -> None:
    """The bank may retain an older award, but the new schedule starts at zero."""
    rules = load_ccnl("bancari-abi").parameters.seniority_increments
    hire, march = date(2000, 1, 1), date(2026, 3, 1)
    fact = replace(
        new_hire(2000), promotion=SeniorityPromotion(date(2022, 3, 15), "QD2")
    )
    assert legacy_promotion_clocks(
        rules, "QD3", fact, hire, march, "same_month", 314
    ) == (
        48,
        (0, 48),
    )


def _restart_rules(**update: object) -> SeniorityIncrements:
    """Return the bancari rules of the restart clock, without the CCNL freezes.

    Args:
        **update: Fields replacing the ones of the CCNL.

    Returns:
        The rules with no freeze, and the restart open to every hire date.
    """
    rules = load_ccnl("bancari-abi").parameters.seniority_increments
    return rules.model_copy(
        update={"freezes": (), "promotion_restart_hired_after": None, **update}
    )


def test_the_clock_is_zero_in_the_month_of_the_nomination() -> None:
    """Nominated 15 March 2022, the clock of 1 March 2022 has no month yet."""
    rules = load_ccnl("bancari-abi").parameters.seniority_increments
    promoted = replace(
        new_hire(2000), promotion=SeniorityPromotion(date(2022, 3, 15), "QD2")
    )

    assert (
        promotion_months(rules, "QD4", promoted, date(2000, 1, 1), date(2022, 3, 1))
        == 0
    )
    assert (
        promotion_months(rules, "QD4", promoted, date(2000, 1, 1), date(2022, 2, 1))
        is None
    )


def test_a_frozen_period_takes_its_months_off_the_clock() -> None:
    """The CCNL counts QD4 from 1 January 2024: the clock loses Mar 2022 to Dec 2023.

    Nominated 15 March 2022, on 1 March 2026 the clock is 48 months; the 22
    months from 1 March 2022 to 1 January 2024 are not counted for QD4: 26.
    """
    rules = _restart_rules(counted_from_by_level={"QD4": date(2024, 1, 1)})
    promoted = replace(
        new_hire(2000), promotion=SeniorityPromotion(date(2022, 3, 15), "QD2")
    )

    assert (
        promotion_months(rules, "QD4", promoted, date(2000, 1, 1), date(2026, 3, 1))
        == 26
    )


def test_a_freeze_of_earlier_hires_does_not_reach_a_later_hire() -> None:
    """Freeze to 1 Jan 2024 for staff hired by 10 March 2022 only.

    Hired 20 March 2022, nominated 25 March 2022: on 15 April 2022 the clock is
    one month and the freeze does not apply, so it stays at 1.
    """
    freeze = SeniorityFreeze(
        valid_from=date.min, valid_until=date(2024, 1, 1), hired_until=date(2022, 3, 10)
    )
    rules = _restart_rules(freezes=(freeze,))
    promoted = replace(
        new_hire(2000), promotion=SeniorityPromotion(date(2022, 3, 25), "QD2")
    )

    assert (
        promotion_months(rules, "QD4", promoted, date(2022, 3, 20), date(2022, 4, 15))
        == 1
    )


def test_an_unknown_hire_date_is_aged_by_the_months_served() -> None:
    """Without a hire date the freeze for staff hired by 31 Dec 2021 is left out.

    48 months served on 1 March 2026 put the hire in March 2022, after the
    freeze cohort: the clock keeps its 48 months.
    """
    freeze = SeniorityFreeze(
        valid_from=date.min,
        valid_until=date(2024, 1, 1),
        hired_until=date(2021, 12, 31),
    )
    rules = _restart_rules(freezes=(freeze,))
    promoted = replace(
        new_hire(2000), promotion=SeniorityPromotion(date(2022, 3, 15), "QD2")
    )

    assert promotion_months(rules, "QD4", promoted, None, date(2026, 3, 1)) == 48
