"""Signed base Arts. 12 and 52, PDF pp. 37 and 83.

At level I in January 2026 three normal hours at EUR 1,614.73 / 173
cap a fine at EUR 28.0011 before cent rounding. Eight hours of
non-shift night 22:00-06:00 add EUR 22.40 at the 30% group 3 rate.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent, DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_fine_at_three_hours_and_three_days_suspension() -> None:
    """Art. 52 c. 1, PDF p. 83: fine <= 3 hours; suspension <= 3 days."""
    rules = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert rules is not None
    assert len(rules.fine_caps) == 1
    assert rules.fine_caps[0].hours == Decimal(3)
    assert Decimal("1614.73") / 173 * rules.fine_caps[0].hours > Decimal(28)


def test_fine_above_three_hours_is_withheld_only_to_the_cap() -> None:
    """Art. 52 c. 1, PDF p. 83: three hours of 1,614.73 / 173 is 28.00."""
    result = regular_period(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        events=(DisciplinaryFineEvent(date(2026, 1, 15), Decimal(50)),),
    )
    assert [
        d.amount
        for d in result.decisions
        if d.reason_code == "disciplinary_fine_withheld"
    ] == [Decimal("28.00")]


def test_fine_below_the_three_hour_cap_is_not_raised_to_the_cap() -> None:
    """Art. 52 c. 1, PDF p. 83: a EUR 10 fine stays EUR 10.

    Three level-I hours cap the fine at 3 * 1614.73 / 173 = EUR 28.00;
    they do not prescribe a minimum fine.
    """
    result = regular_period(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        events=(DisciplinaryFineEvent(date(2026, 1, 15), Decimal(10)),),
    )
    assert [
        d.amount
        for d in result.decisions
        if d.reason_code == "disciplinary_fine_withheld"
    ] == [Decimal("10.00")]


def test_three_day_disciplinary_suspension_has_no_pay() -> None:
    """Arts. 20 and 52, pp. 46 and 83: three days cost 24/176 of January pay."""
    result = regular_period(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        events=(
            AbsenceEvent(
                date(2026, 1, 7),
                Decimal(24),
                end_date=date(2026, 1, 9),
                reason="disciplinary_suspension",
                no_pay_due=True,
                suspends_accrual=True,
            ),
        ),
    )
    assert [d.amount for d in result.decisions if d.capability == "absence"] == [
        -Decimal("220.19")
    ]


def test_non_shift_night_categories() -> None:
    """Art. 12 cc. 2, 4, PDF p. 37: group 3 30%; groups 1/2 50%."""
    rules = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = {b.code: b for b in rules.time_supplements.supplement_bands}
    assert bands["GP_NOTTURNO_OPERAI"].rate.value_at(date(2026, 1, 1)) == Decimal(
        "0.30"
    )
    assert bands["GP_NOTTURNO_IMPIEGATI"].rate.value_at(date(2026, 1, 1)) == Decimal(
        "0.50"
    )
    assert "22-06" in bands["GP_NOTTURNO_OPERAI"].description
    assert Decimal("1614.73") / 173 * 8 * Decimal("0.30") > Decimal("22.39")
