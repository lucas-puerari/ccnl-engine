"""Increments that keep an amount: stated as earned, matured before a promotion.

Each rule below is synthetic and small, so every expected amount is the sum
written in its docstring: level 1 pays 10.00 an increment, level 2 pays 20.00,
cadence 24 months, five increments at most, unless the test says otherwise.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.seniority.cadence.models import CadenceChange
from italian_payroll_engine.seniority.models import SeniorityIncrements
from italian_payroll_engine.seniority.repricing.rules import (
    earned_increment_span,
    earned_seniority,
    maxed_bonus,
    promoted_seniority,
)
from tests.unit.italian_payroll_engine.builders import TEST_PROV, _series

_AS_OF = date(2026, 3, 1)
_IMPIEGATO = WorkerCategory.IMPIEGATO


def _rules(**update: object) -> SeniorityIncrements:
    """Return the synthetic rules, with the fields of ``update`` replaced.

    Returns:
        The rules: cadence 24 months, five increments, level 1 at 10.00, level 2
        at 20.00.
    """
    data: dict[str, object] = {
        "cadence_months": 24,
        "maximum_count": 5,
        "amount_by_level": {"L1": _series("10.00"), "L2": _series("20.00")},
        "provenance": TEST_PROV,
    }
    data.update(update)
    return SeniorityIncrements.model_validate(data)


def _earned(
    rules: SeniorityIncrements,
    level: str,
    earned: EarnedIncrements,
    months_then: int,
    months_now: int,
    *,
    category: WorkerCategory | None = None,
) -> Decimal:
    return earned_seniority(
        rules,
        level,
        earned,
        months_then,
        months_now,
        _AS_OF,
        worker_category=category,
    )


def test_the_table_stops_at_the_maximum_of_the_level() -> None:
    """Nothing stated; 24 months give one increment, 200 months the level's 3.

    The level 1 maximum is 3: two more increments, 2 x 10.00 = 20.00.
    """
    rules = _rules(maximum_count_by_level={"L1": 3})

    assert _earned(rules, "L1", EarnedIncrements(0, Decimal(0)), 24, 200) == Decimal(
        "20.00"
    )


def test_a_stated_count_counts_against_the_level_maximum() -> None:
    """Two increments stated at 20.00; the level 1 maximum of 3 leaves one.

    One more at 10.00: 20.00 + 10.00 = 30.00.  Had the room been 5, the
    result would be 40.00.
    """
    rules = _rules(maximum_count_by_level={"L1": 3})

    assert _earned(rules, "L1", EarnedIncrements(2, Decimal("20.00")), 24, 200) == (
        Decimal("30.00")
    )


def test_the_table_stops_at_the_maximum_of_the_category() -> None:
    """Nothing stated; the category maximum of 3 gives two more at 10.00: 20.00."""
    rules = _rules(maximum_count_by_category={_IMPIEGATO: 3})

    assert _earned(
        rules, "L1", EarnedIncrements(0, Decimal(0)), 24, 200, category=_IMPIEGATO
    ) == Decimal("20.00")


def test_a_stated_count_counts_against_the_category_maximum() -> None:
    """Two stated at 20.00 against a category maximum of 3: one more, 30.00."""
    rules = _rules(maximum_count_by_category={_IMPIEGATO: 3})

    assert _earned(
        rules,
        "L1",
        EarnedIncrements(2, Decimal("20.00")),
        24,
        200,
        category=_IMPIEGATO,
    ) == Decimal("30.00")


def test_the_tiers_count_the_stated_increments_by_their_count() -> None:
    """Four stated at 100.00 after 120 months; the fifth matures at 168: 115.00.

    Tier 1 is 10.00 for 3 increments of 24 months (72 months), tier 2 15.00
    for 2 of 48 (120 and 168 months): the fifth is of tier 2, 15.00.
    """
    tiers = [
        {
            "cadence_months": 24,
            "maximum_count": 3,
            "amount_by_level": {"L1": _series("10.00")},
            "provenance": TEST_PROV,
        },
        {
            "cadence_months": 48,
            "maximum_count": 2,
            "amount_by_level": {"L1": _series("15.00")},
            "provenance": TEST_PROV,
        },
    ]
    rules = _rules(amount_by_level={}, tiers=tiers)

    assert _earned(rules, "L1", EarnedIncrements(4, Decimal("100.00")), 120, 168) == (
        Decimal("115.00")
    )


def _promoted(
    rules: SeniorityIncrements,
    level: str,
    passage: SeniorityPromotion | None,
    months_now: int,
    as_of: date,
    *,
    category: WorkerCategory | None = None,
) -> Decimal:
    seniority = SeniorityFact.since(date(2018, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    return promoted_seniority(
        rules,
        level,
        passage,
        replace(seniority, promotion=passage),
        months_now,
        as_of,
        worker_category=category,
    )


_FROM_L1 = SeniorityPromotion(date(2024, 4, 1), "L1")
_UP_TO_MAXIMUM = {
    "at_next_increment": False,
    "kept_fixed": True,
    "up_to_maximum": True,
    "full_restarts_cadence": True,
    "provenance": TEST_PROV,
}


def test_the_full_kept_amount_restarts_a_cadence_after_the_promotion() -> None:
    """Promoted from level 1 at 75 months, where level 1 maxes at 3 increments.

    Kept: 3 x 10.00 = 30.00.  The maximum of the level is reached, so the
    next increment matures 24 months after the promotion, and at 98 months
    that is not yet: 30.00, no more.  Read with the maximum of level 2 (5)
    one increment at 20.00 would be added: 50.00.
    """
    rules = _rules(
        maximum_count_by_level={"L1": 3},
        on_promotion=_UP_TO_MAXIMUM,
    )

    assert _promoted(rules, "L2", _FROM_L1, 98, _AS_OF) == Decimal("30.00")


def test_the_category_maximum_caps_the_up_to_maximum_count() -> None:
    """Category maximum 4; promoted from level 1 at 75 months, 200 months now.

    Kept: 3 x 10.00 = 30.00 (the maximum of 4 is not reached).  Five later
    increments at 20.00 would give 130.00, capped at the four of level 2:
    4 x 20.00 = 80.00.  With the level maximum of 5 instead it would be 100.00.
    """
    rules = _rules(
        maximum_count_by_category={_IMPIEGATO: 4},
        on_promotion=_UP_TO_MAXIMUM,
    )

    assert _promoted(
        rules, "L2", _FROM_L1, 200, _AS_OF, category=_IMPIEGATO
    ) == Decimal("80.00")


def test_the_kept_increments_take_the_level_maximum_of_their_level() -> None:
    """Level 1 maxes at 2, level 2 at 3; promoted at 96 months, 120 months now.

    Kept: 2 x 10.00 = 20.00 at level 1 (96 months would give four, the maximum
    caps them at two).  At 120 months level 2 has 3 increments, so one more
    at 20.00: 20.00 + 20.00 = 40.00.  Read with level 1 uncapped (four) the
    result is 20.00; with level 2 uncapped (five) it is 80.00.
    """
    rules = _rules(
        maximum_count_by_level={"L1": 2, "L2": 3},
        on_promotion={
            "at_next_increment": False,
            "kept_fixed": True,
            "provenance": TEST_PROV,
        },
    )

    assert _promoted(
        rules, "L2", SeniorityPromotion(date(2026, 1, 1), "L1"), 120, _AS_OF
    ) == Decimal("40.00")


_TWO_PERIODS_L2: list[dict[str, object]] = [
    {"valid_from": "2020-01-01", "valid_until": "2025-01-01", "value": "20.00"},
    {"valid_from": "2025-01-01", "valid_until": None, "value": "24.00"},
]


def _rules_current_rate(**update: object) -> SeniorityIncrements:
    """Return rules whose level 2 rises on 1 January 2025, priced by maturation.

    Returns:
        The rules, level 2 at 20.00 until 2025 and 24.00 from then; increments
        priced on the month they matured.
    """
    series = {
        "periods": [{**period, "provenance": TEST_PROV} for period in _TWO_PERIODS_L2]
    }
    return _rules(
        amount_by_level={"L2": series},
        priced_at_maturation=True,
        **update,
    )


def _promoted_from(
    rules: SeniorityIncrements,
    passage: SeniorityPromotion | None,
    months_now: int,
    as_of: date,
) -> Decimal:
    seniority = SeniorityFact.since(date(2019, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    return promoted_seniority(
        rules,
        "L2",
        passage,
        replace(seniority, promotion=passage),
        months_now,
        as_of,
        worker_category=None,
    )


def test_a_matured_increment_keeps_the_amount_of_its_month() -> None:
    """Service from 1 January 2019; 72 months on 1 January 2025; no promotion.

    Increments at 24, 48 and 72 months matured in 2021, 2023 and 2025: 20.00
    + 20.00 + 24.00 = 64.00.
    """
    rules = _rules_current_rate()

    assert _promoted_from(rules, None, 72, date(2025, 1, 1)) == Decimal("64.00")


def test_the_current_rate_reprices_every_increment_of_a_promotion() -> None:
    """Promoted to level 2 on 1 June 2023, with the rate of 1 January 2025.

    The rule reprices all the steps at the rate of today: 3 x 24.00 = 72.00,
    not the 64.00 of the months each one matured in.
    """
    rules = _rules_current_rate(
        on_promotion={
            "at_next_increment": False,
            "at_current_rate": True,
            "provenance": TEST_PROV,
        }
    )
    passage = SeniorityPromotion(date(2023, 6, 1), "L1")

    assert _promoted_from(rules, passage, 72, date(2025, 1, 1)) == Decimal("72.00")


def test_a_promotion_without_the_clause_keeps_the_matured_amounts() -> None:
    """No clause for promotions: the same 64.00 as a worker never promoted."""
    rules = _rules_current_rate()
    passage = SeniorityPromotion(date(2023, 6, 1), "L1")

    assert _promoted_from(rules, passage, 72, date(2025, 1, 1)) == Decimal("64.00")


def test_a_worker_never_promoted_keeps_the_matured_amounts() -> None:
    """The current rate is for a promotion only: no passage, 64.00."""
    rules = _rules_current_rate(
        on_promotion={
            "at_next_increment": False,
            "at_current_rate": True,
            "provenance": TEST_PROV,
        }
    )

    assert _promoted_from(rules, None, 72, date(2025, 1, 1)) == Decimal("64.00")


def _bonus_fact(since: date, earned: EarnedIncrements | None = None) -> SeniorityFact:
    fact = SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS)
    return replace(fact, earned=earned)


_MAXED = {"cutoff": "2024-12-31", "amount": "5.00"}


def test_the_maximum_in_the_cutoff_month_gets_the_raise() -> None:
    """Service from 1 December 2014: 120 months on 1 December 2024, at maximum.

    Five increments of 24 months; the raise of 5.00 applies in 2025.
    """
    rules = _rules(maxed_bonus=_MAXED)

    assert maxed_bonus(rules, _bonus_fact(date(2014, 12, 1)), date(2025, 1, 15)) == (
        Decimal("5.00")
    )


def test_no_raise_on_or_before_the_cutoff() -> None:
    """The raise is read from the day after the cutoff, 31 December 2024."""
    rules = _rules(maxed_bonus=_MAXED)

    assert maxed_bonus(rules, _bonus_fact(date(2014, 12, 1)), date(2024, 12, 31)) == (
        Decimal(0)
    )


def test_no_raise_for_119_months_on_the_first_of_the_cutoff_month() -> None:
    """Service from 2 December 2014: 119 months on 1 December 2024, 120 on the 2nd.

    The count is read on the first day of the cutoff month, so 119 months:
    under the 120 of five increments, no raise.
    """
    rules = _rules(maxed_bonus=_MAXED)

    assert maxed_bonus(rules, _bonus_fact(date(2014, 12, 2)), date(2025, 1, 15)) == (
        Decimal(0)
    )


def test_a_maximum_stated_as_earned_gets_the_raise() -> None:
    """Five increments stated: all the maximum, the raise of 5.00 as above."""
    rules = _rules(maxed_bonus=_MAXED)
    fact = _bonus_fact(date(2014, 12, 1), EarnedIncrements(5, Decimal("50.00")))

    assert maxed_bonus(rules, fact, date(2025, 1, 15)) == Decimal("5.00")


def test_fewer_than_the_maximum_stated_gets_no_raise() -> None:
    """Four increments stated, one short of the maximum: no raise."""
    rules = _rules(maxed_bonus=_MAXED)
    fact = _bonus_fact(date(2014, 12, 1), EarnedIncrements(4, Decimal("40.00")))

    assert maxed_bonus(rules, fact, date(2025, 1, 15)) == Decimal(0)


def test_a_worker_at_the_level_maximum_gets_nothing_more() -> None:
    """Level 1 maxes at 7 (the default is 5); nothing stated.

    200 months and 300 months both give the maximum of 7 increments, so no
    increment is left to add: 0.00.  Counted with the default of 5 at 200
    months, two more would wrongly be paid: 20.00.
    """
    rules = _rules(maximum_count_by_level={"L1": 7})

    assert _earned(rules, "L1", EarnedIncrements(0, Decimal(0)), 200, 300) == (
        Decimal("0.00")
    )


def test_a_worker_at_the_category_maximum_gets_nothing_more() -> None:
    """Impiegati max at 7 (the default is 5); nothing stated, 200 and 300 months.

    Both give the maximum of 7: 0.00.  Counted with the default of 5 at 200
    months, two more would wrongly be paid: 20.00.
    """
    rules = _rules(maximum_count_by_category={_IMPIEGATO: 7})

    assert _earned(
        rules, "L1", EarnedIncrements(0, Decimal(0)), 200, 300, category=_IMPIEGATO
    ) == Decimal("0.00")


@pytest.mark.parametrize(
    ("stated", "then_months", "now_months", "span"),
    [
        (1, 48, 96, (2, 2)),
        (4, 48, 96, (2, 1)),
        (5, 48, 96, (2, 0)),
        (1, 96, 48, (4, 0)),
    ],
    ids=["two-more", "one-slot-left", "no-slot-left", "service-went-back"],
)
def test_the_steps_after_the_award_stay_within_the_free_slots(
    stated: int, then_months: int, now_months: int, span: tuple[int, int]
) -> None:
    """Every 24 months one step, five at most: 48 months are 2 and 96 are 4."""
    earned = EarnedIncrements(stated, Decimal(0))
    assert (
        earned_increment_span(
            _rules(), "L1", earned, then_months, now_months, worker_category=None
        )
        == span
    )


def test_the_span_reads_the_category_maximum() -> None:
    """A category maximum of 3 caps 96 months and leaves one slot after two."""
    rules = _rules(maximum_count_by_category={_IMPIEGATO: 3})
    earned = EarnedIncrements(2, Decimal(0))
    assert earned_increment_span(
        rules, "L1", earned, 48, 96, worker_category=_IMPIEGATO
    ) == (2, 1)


@pytest.mark.parametrize(
    ("at_change", "span"), [(23, (3, 1)), (None, (2, 1))], ids=["across", "after"]
)
def test_the_span_counts_across_a_cadence_change(
    at_change: int | None, span: tuple[int, int]
) -> None:
    """The step under way keeps 12 months, then 36: 60 months are 3, 96 are 4."""
    change = CadenceChange(
        previous_cadence_months=12,
        changed_on=date(2020, 1, 1),
        provenance=RuleProvenance.model_validate(TEST_PROV),
    )
    rules = _rules(cadence_months=36, cadence_change=change)
    earned = EarnedIncrements(0, Decimal(0))
    assert (
        earned_increment_span(
            rules,
            "L1",
            earned,
            72,
            108,
            worker_category=None,
            months_at_change=at_change,
        )
        == span
    )
