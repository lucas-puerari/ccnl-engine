"""Signed ABI arts. 94(3) and 107, coordinated PDF pp. 227, 253-254."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def _pay(
    level: str,
    month: int,
    *,
    months: int = 0,
    elements: tuple[IndividualElement, ...] = (),
    earned: EarnedIncrements | None = None,
    promotion: SeniorityPromotion | None = None,
) -> Decimal:
    """Calculate an ABI period with employer-stated seniority and elements.

    Returns:
        The gross period pay.
    """
    return commercio_run(
        month=month,
        ccnl_id="bancari-abi",
        level_code=level,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        seniority=SeniorityFact(
            months,
            date(2026, month, 1),
            SenioritySource.PAYSLIP,
            earned=earned,
            promotion=promotion,
        ),
        individual_elements=elements,
    ).period_gross


def test_qd3_minimum_annual_increase_and_next_minimum_absorption() -> None:
    """Art. 94(3): (4356.02 - 3926.69 - 300) * 13 = 1681.29.

    Shortfall 3000 - 1681.29 = 1318.71; /13 = 101.43923, paid 101.44.
    Art. 94(3-4), p. 227: the March increase absorbs only 40.86 - 38.79
    (QD2) = 2.07, not 40.86. The element becomes 99.37, not 60.58.
    No other allowance applies to this worker.
    """
    before = _pay("QD2", 2, elements=(IndividualElement("old", Decimal(300)),))
    element = IndividualElement(
        "ex_intesa_2007", Decimal("101.44"), absorbable=True, as_of=date(2026, 2, 1)
    )
    after = _pay("QD3", 2, elements=(element,))
    renewed = _pay("QD3", 3, elements=(element,))
    assert before == Decimal("4226.69")
    assert after == Decimal("4457.46")
    assert after - before == Decimal("230.77")
    assert (after - before) * 13 == Decimal("3000.01")
    assert renewed == Decimal("4496.25")
    assert renewed - Decimal("4396.88") == Decimal("99.37")


def test_qd3_step_absorbs_only_the_difference_from_the_qd2_step() -> None:
    """Initial shortfall with already paid steps: 101.44 - (109.61 - 49.54).

    This is not the absorption of a future step under art. 94(3).
    """
    before = _pay(
        "QD2", 2, months=48, elements=(IndividualElement("old", Decimal(300)),)
    )
    adjusted = IndividualElement(
        "ex_intesa_2007",
        Decimal("41.37"),
        absorbable=True,
        as_of=date(2026, 2, 1),
    )
    after = _pay("QD3", 2, months=48, elements=(adjusted,))
    assert before == Decimal("4276.23")
    assert after == Decimal("4507.00")
    assert after - before == Decimal("230.77")


def test_new_qd3_step_absorbs_only_the_bare_step_differential() -> None:
    """Art. 94(3), p. 227: a step absorbs 95.31 - 41.55 = 53.76.

    From February to March the EUR 101.44 guarantee falls to 45.61 after
    both the 2.07 minimum absorption and the new 53.76 step absorption.
    Pay is 4396.88 + 109.61 (full step including restructuring) + 45.61.
    """
    guarantee = IndividualElement(
        "ex_intesa_2007", Decimal("101.44"), absorbable=True, as_of=date(2026, 2, 1)
    )
    assert _pay("QD3", 3, months=48, elements=(guarantee,)) == Decimal("4552.10")


def test_two_personal_balances_share_one_step_without_the_guarantee() -> None:
    """The 109.61 step exhausts 100.00 and takes only 9.61 from 150.00."""
    elements = tuple(
        IndividualElement(
            code, Decimal(balance), as_of=date(2026, 2, 1), steps_only=True
        )
        for code, balance in (("first", "100.00"), ("second", "150.00"))
    )
    before, after = (
        commercio_run(
            ccnl_id="bancari-abi",
            level_code="QD3",
            month=month,
            employment_period=EmploymentPeriod(date(2022, 3, 15)),
            individual_elements=elements,
        )
        for month in (2, 3)
    )
    assert before.period_gross == Decimal("4606.02")  # 4356.02 + 250.00
    assert after.period_gross == Decimal("4646.88")  # 4396.88 + 109.61 + 140.39
    assert {
        d.inputs["element"]: d.amount for d in after.decisions if "element" in d.inputs
    } == {"first": Decimal("0.00"), "second": Decimal("140.39")}


@pytest.mark.parametrize(
    ("personal", "total"),
    [("40.85", "4496.87"), ("40.86", "4496.88"), ("40.87", "4496.89")],
)
def test_a_table_rise_is_shared_with_the_guarantee(personal: str, total: str) -> None:
    """The guarantee can use the unused cent, not another 2.07 of the rise."""
    as_of = date(2026, 2, 1)
    guarantee = IndividualElement("ex_intesa_2007", Decimal(100), True, as_of)
    ordinary = IndividualElement("ordinary", Decimal(personal), True, as_of)
    assert _pay("QD3", 2, elements=(guarantee, ordinary)) == Decimal(total)
    assert _pay("QD3", 3, elements=(guarantee, ordinary)) == Decimal(total)


def test_no_element_when_the_table_already_exceeds_three_thousand() -> None:
    """Art. 94(3): 429.33 * 13 = 5581.29, so no ex intesa element."""
    before = _pay("QD2", 2)
    after = _pay("QD3", 2)
    assert before == Decimal("3926.69")
    assert after == Decimal("4356.02")
    assert (after - before) * 13 == Decimal("5581.29")
    assert after - Decimal("4356.02") == Decimal(0)


def test_promotion_shortfall_at_the_cent_boundary() -> None:
    """Art. 94(3): 230.77 * 13 = 3000.01 needs no element.

    One cent more of prior pay gives 230.76 * 13 = 2999.88;
    an employer-stated one-cent monthly element restores 230.77.
    """
    enough = _pay("QD2", 2, elements=(IndividualElement("old", Decimal("198.56")),))
    short = _pay("QD2", 2, elements=(IndividualElement("old", Decimal("198.57")),))
    table = _pay("QD3", 2)
    added = _pay(
        "QD3",
        2,
        elements=(
            IndividualElement(
                "ex_intesa_2007",
                Decimal("0.01"),
                absorbable=True,
                as_of=date(2026, 2, 1),
            ),
        ),
    )
    assert enough == Decimal("4125.25")
    assert short == Decimal("4125.26")
    assert table == Decimal("4356.02")
    assert (table - enough) * 13 == Decimal("3000.01")
    assert (table - short) * 13 == Decimal("2999.88")
    assert added == Decimal("4356.03")
    assert (added - short) * 13 == Decimal("3000.01")


def test_art_107_first_paragraph_keeps_the_number_at_new_rates() -> None:
    """3A4 to QD1: two steps of 49.54 remain two steps of 49.54."""
    before = _pay("3A4", 3, months=84)
    after = _pay("QD1", 3, months=84)
    assert before == Decimal("3440.98")  # 3341.90 + 99.08
    assert after == Decimal("3842.29")  # 3743.21 + 99.08


@pytest.mark.parametrize(
    ("old_steps", "new_steps", "award", "total", "excess"),
    [(3, 2, "99.08", "3183.43", "193.94"), (4, 3, "148.62", "3218.09", "179.06")],
    ids=["round-down", "round-up"],
)
def test_art_107_nearest_total_on_both_sides_of_midpoint(
    old_steps: int, new_steps: int, award: str, total: str, excess: str
) -> None:
    """Direct Unified Area → 3A2, not the 3A1 destination of c. 1.

    Annex 2: 3 x 34.66 = 103.98, 4 x 34.66 = 138.64. The midpoint
    between 2 and 3 new steps is (99.08 + 148.62)/2 = 123.85. Old pay
    2479.45 + steps + 600 is 3183.43 or 3218.09. New table pay + steps
    is 2890.41 + 99.08 or 148.62; c. 5 preserves 193.94 or 179.06.
    """
    months = 48 + (old_steps - 1) * 36
    before = _pay(
        "1e2A",
        3,
        months=months,
        elements=(IndividualElement("old_personal", Decimal(600)),),
    )
    personal = IndividualElement(
        "promotion_personal", Decimal(excess), steps_only=True, as_of=date(2026, 3, 1)
    )
    after = _pay(
        "3A2",
        3,
        months=months,
        elements=(personal,),
        earned=EarnedIncrements(new_steps, Decimal(award)),
        promotion=SeniorityPromotion(date(2026, 3, 1), "1e2A"),
    )
    assert before == after == Decimal(total)
    assert after - Decimal(excess) - Decimal("2890.41") == Decimal(award)


@pytest.mark.parametrize(
    ("steps", "old_gross", "balance", "new_gross"),
    [(3, "4714.10", "547.99", "4944.87"), (4, "4763.64", "597.53", "4994.41")],
    ids=["3", "4"],
)
def test_qd3_guarantee_replaces_lost_steps_and_personal_pay(
    steps: int, old_gross: str, balance: str, new_gross: str
) -> None:
    """QD2: 3965.48 + 3 or 4 x 49.54 + 600 = 4714.10 or 4763.64.

    Art. 94 displaces art. 107 conversion. QD3 pays 4396.88 without any
    new step. The shortfall is 4714.10 or 4763.64 less 4396.88, plus
    3000/13 = 230.77. Only the resulting 547.99 or 597.53 is stated.
    """
    months = 48 + (steps - 1) * 36
    before = _pay(
        "QD2",
        3,
        months=months,
        elements=(IndividualElement("old_personal", Decimal(600)),),
    )
    nomination = SeniorityPromotion(date(2026, 3, 1), "QD2")
    guarantee = IndividualElement(
        "ex_intesa_2007",
        Decimal(balance),
        absorbable=True,
        as_of=nomination.effective_on,
    )
    assert before == Decimal(old_gross)
    assert _pay("QD3", 3, months=months, promotion=nomination) == Decimal("4396.88")
    after = _pay("QD3", 3, months=months, promotion=nomination, elements=(guarantee,))
    assert after == Decimal(new_gross)
    assert (after - before) * 13 == Decimal("3000.01")


def test_qd4_absorbs_the_guarantee_at_the_promotion() -> None:
    """The March rise 5160.06 - 4396.88 = 763.18 takes 800 down to 36.82.

    The employer states that new balance, so total pay stays at 5196.88;
    art. 94(3) does not grant another EUR 3000 on this move.
    """
    promotion = SeniorityPromotion(
        date(2026, 3, 1), "QD3", earlier=SeniorityPromotion(date(2025, 6, 1), "QD2")
    )
    original = IndividualElement(
        "ex_intesa_2007", Decimal(800), absorbable=True, as_of=promotion.effective_on
    )
    new_balance = IndividualElement(
        "ex_intesa_2007",
        Decimal("36.82"),
        absorbable=True,
        as_of=promotion.effective_on,
    )
    assert _pay("QD3", 3, elements=(original,), promotion=promotion.earlier) == Decimal(
        "5196.88"
    )
    assert _pay("QD4", 3, promotion=promotion) == Decimal("5160.06")
    assert _pay("QD4", 3, elements=(new_balance,), promotion=promotion) == Decimal(
        "5196.88"
    )


def test_bank_kept_award_absorbs_only_when_the_next_nomination_step_is_paid() -> None:
    """The bank keeps 80; February is 4356.02 + 80 + 101.44 = 4537.46.

    In March the new 109.61 step and the 40.86 table rise add to pay.
    Only 53.76 + 2.07 is absorbed: 4396.88 + 80 + 109.61 + 45.61 = 4632.10.
    Recognised service rises from 73 to 74, neither an old-clock step date.
    """
    guarantee = IndividualElement(
        "ex_intesa_2007", Decimal("101.44"), True, date(2026, 2, 1)
    )
    fact = SeniorityFact(
        73,
        date(2026, 2, 1),
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2022, 3, 15), "QD2"),
        earned=EarnedIncrements(1, Decimal(80)),
    )
    gross = [
        commercio_run(
            month=month,
            ccnl_id="bancari-abi",
            level_code="QD3",
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
            seniority=fact,
            individual_elements=(guarantee,),
        ).period_gross
        for month in (2, 3)
    ]
    assert gross == [Decimal("4537.46"), Decimal("4632.10")]


@pytest.mark.parametrize(
    ("nomination", "march"),
    [(date(2026, 1, 1), "4496.25"), (date(2022, 3, 15), "4552.10")],
    ids=["no-paid-step", "first-paid-step"],
)
def test_relative_absorption_follows_the_nomination_clock(
    nomination: date, march: str
) -> None:
    """February 4356.02 + 101.44. March absorbs 2.07 plus 53.76 iff paid.

    The first step, when paid, adds 109.61 including ex restructuring.
    """
    hire = date(2020, 1, 1)
    if nomination.year == 2026:
        hire = date(2010, 1, 1)
        fact_on, months = nomination, 190
    else:
        fact_on, months = hire, 0
    guarantee = IndividualElement(
        "ex_intesa_2007", Decimal("101.44"), True, date(2026, 2, 1)
    )
    feb, mar, apr = (
        commercio_run(
            month=month,
            ccnl_id="bancari-abi",
            level_code="QD3",
            employment_period=EmploymentPeriod(hire),
            seniority=SeniorityFact(
                months,
                fact_on,
                SenioritySource.PAYSLIP,
                promotion=SeniorityPromotion(nomination, "QD2"),
            ),
            individual_elements=(guarantee,),
        ).period_gross
        for month in (2, 3, 4)
    )
    assert feb == Decimal("4457.46")
    assert mar == apr == Decimal(march)
