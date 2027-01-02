"""Signed ABI arts. 94(3) and 107, coordinated PDF pp. 227, 253-254."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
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
        seniority=SeniorityFact(months, date(2026, month, 1), SenioritySource.PAYSLIP),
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
    ("old_steps", "new_steps", "old_gross", "new_gross", "excess"),
    [
        (3, 1, "4714.10", "4944.87", "207.61"),
        (4, 2, "4763.64", "4994.41", "147.54"),
    ],
)
def test_art_107_nearest_total_on_both_sides_of_midpoint(
    old_steps: int, new_steps: int, old_gross: str, new_gross: str, excess: str
) -> None:
    """QD2 steps 49.54, QD3 steps 109.61; retain excess under c. 5.

    Three old: 148.62 closer to 109.61 than 219.22. Four old:
    198.16 closer to 219.22 than 109.61. An old personal 600 makes
    prior total exceed new table pay; employer states the remaining balance.
    """
    old_months = 48 + (old_steps - 1) * 36
    new_months = 48 + (new_steps - 1) * 36
    before = _pay(
        "QD2",
        3,
        months=old_months,
        elements=(IndividualElement("old_personal", Decimal(600)),),
    )
    personal = IndividualElement(
        "promotion_personal", Decimal(excess), steps_only=True, as_of=date(2026, 3, 1)
    )
    equalised = _pay("QD3", 3, months=new_months, elements=(personal,))
    annual_shortfall = Decimal(3000) - (equalised - before) * 13
    monthly = (annual_shortfall / 13).quantize(Decimal("0.01"))
    guarantee = IndividualElement(
        "ex_intesa_2007", monthly, absorbable=True, as_of=date(2026, 3, 1)
    )
    after = _pay("QD3", 3, months=new_months, elements=(personal, guarantee))
    assert before == equalised == Decimal(old_gross)
    assert monthly == Decimal("230.77")
    assert (after - before) * 13 == Decimal("3000.01")
    assert after == Decimal(new_gross)
    assert after - monthly - Decimal(excess) - Decimal("4396.88") == (
        Decimal(new_steps) * Decimal("109.61")
    )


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
