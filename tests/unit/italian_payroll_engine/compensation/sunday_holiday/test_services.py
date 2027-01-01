"""The further daily quota of a holiday falling on a Sunday.

L. 260/1949 art. 5 pays it for 25 April, 1 May and 2 June; a CCNL clause
(Chimica art. 11) names the other holidays it pays.  25 April 2027, 4 October
2026 and 1 November 2026 fall on a Sunday.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.rules import divisor as _divisor
from italian_payroll_engine.compensation.sunday_holiday.services import (
    _QUOTA_NOTICE,
    SundayHoliday,
)
from italian_payroll_engine.event.total.handlers import _EventTotals


@pytest.mark.parametrize(
    ("taxed", "bases"),
    [
        ((True, True, True), (3, 3, 3)),
        ((True, False, True), (3, 0, 3)),
        ((False, True, False), (0, 3, 0)),
    ],
)
def test_the_quota_adds_to_the_bases_it_is_taxed_in(
    taxed: tuple[bool, bool, bool], bases: tuple[int, int, int]
) -> None:
    """The quota enters the INPS, TFR and IRPEF bases its treatment names."""
    totals = _EventTotals(
        inps_base=Decimal(10),
        tfr_base=Decimal(20),
        irpef_base=Decimal(30),
        fringe_value=Decimal(0),
        fringe_inps=Decimal(0),
        fringe_irpef=Decimal(0),
        substitute_base=Decimal(0),
        limitations=frozenset({"other"}),
    )
    added = SundayHoliday(
        amount=Decimal(3), taxed=taxed, issues=(_QUOTA_NOTICE,)
    ).added_to(totals)

    assert [added.inps_base, added.tfr_base, added.irpef_base] == [
        Decimal(10 + bases[0]),
        Decimal(20 + bases[1]),
        Decimal(30 + bases[2]),
    ]
    assert added.issues == (_QUOTA_NOTICE,)
    assert added.limitations == {"other"}


@pytest.mark.parametrize(("in_base", "tfr"), [(True, "26.75"), (False, "20")])
def test_the_part_out_of_the_tfr_of_two_quotas(*, in_base: bool, tfr: str) -> None:
    """3 + 4 less 0.10 and 0.15, in the TFR base alone, when the item is in it."""
    totals = _EventTotals(
        inps_base=Decimal(10),
        tfr_base=Decimal(20),
        irpef_base=Decimal(30),
        fringe_value=Decimal(0),
        fringe_inps=Decimal(0),
        fringe_irpef=Decimal(0),
        substitute_base=Decimal(0),
    )
    taxed = (True, in_base, True)
    one = SundayHoliday(amount=Decimal(3), taxed=taxed, outside_tfr=Decimal("0.10"))
    two = SundayHoliday(amount=Decimal(4), taxed=taxed, outside_tfr=Decimal("0.15"))
    added = one.plus(two).added_to(totals)

    assert (added.inps_base, added.irpef_base) == (Decimal(17), Decimal(37))
    assert added.tfr_base == Decimal(tfr)


@pytest.mark.parametrize(
    ("method", "divisor"),
    [
        (DailyDivisorMethod.BY_22, Decimal(22)),
        (DailyDivisorMethod.BY_25, Decimal(25)),
        (DailyDivisorMethod.BY_26, Decimal(26)),
        (DailyDivisorMethod.BY_30, Decimal(30)),
        (DailyDivisorMethod.BY_HOURLY, None),
    ],
)
def test_the_divisor_follows_the_absence_method(
    method: DailyDivisorMethod, divisor: Decimal | None
) -> None:
    """Without a clause divisor, the CCNL absence divisor applies."""
    rules = load_ccnl("anas").work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    absence = rules.absence_rules.model_copy(update={"daily_divisor_method": method})

    changed = rules.model_copy(update={"absence_rules": absence})
    assert _divisor(changed, None) == divisor


def test_the_divisor_defaults_to_26() -> None:
    """Without work rules or absence rules, the industria divisor of 26."""
    rules = load_ccnl("anas").work_rules
    assert rules is not None

    assert _divisor(None, None) == 26
    assert _divisor(rules.model_copy(update={"absence_rules": None}), None) == 26


def test_the_clause_divisor_prevails() -> None:
    """Chimica art. 16 point 2 divides by 25 despite its hourly absences."""
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    assert rules.absence_rules.daily_divisor_method is DailyDivisorMethod.BY_HOURLY

    assert _divisor(rules, rules.sunday_holidays) == 25
    clause = rules.sunday_holidays
    assert clause is not None
    without = rules.model_copy(
        update={"sunday_holidays": clause.model_copy(update={"divisor": None})}
    )
    assert _divisor(without, without.sunday_holidays) is None
