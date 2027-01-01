"""A maternity top-up due for the whole compulsory leave.

"Per il periodo di congedo di maternità" (Edilizia art. 81) sets no length: the
leave is five months and the day of the birth, longer when the birth is late
(D.Lgs. 151/2001 art. 16 c. 1 b).  The month is worth 3,000 and a day 100, of
which the INPS pays 80.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
    MaternityHoliday,
)
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.rules import MonthPay, maternity_pay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota

_LENGTHS = {
    "integration_days": None,
    "integration_months": None,
    "integration_whole_leave": False,
}
_WHOLE = {"integration_whole_leave": True}


def _rules(**changes: object) -> MaternityRules:
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.maternity is not None
    data = {
        "integration_rate": Decimal(1),
        "provenance": work.insured_absence.maternity.provenance,
    }
    return MaternityRules.model_validate(data | _LENGTHS | changes)


def _top_up(
    rules: MaternityRules,
    first: date,
    last: date,
    started_on: date = date(2026, 1, 10),
    base: int = 100,
) -> Decimal:
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal(0),
    )
    return maternity_pay(
        first,
        last,
        started_on,
        pay,
        load_insured_absence_rates().maternity,
        rules,
        Decimal(base),
        holidays=frozenset({date(2026, 6, 2)}),
    ).integration


@pytest.mark.parametrize(
    ("length", "expected"),
    [
        ({"integration_days": 150}, Decimal(160)),
        ({"integration_months": 5}, Decimal(180)),
        (_WHOLE, Decimal(400)),
    ],
    ids=["days", "months", "whole-leave"],
)
def test_a_birth_ten_days_late(length: dict[str, object], expected: Decimal) -> None:
    """Leave from 10 January to 20 June: 20 a day for 8, 9 or 20 days of June."""
    paid = _top_up(_rules(**length), date(2026, 6, 1), date(2026, 6, 20))
    assert paid == expected


def test_the_top_up_has_no_day_of_its_own_to_end() -> None:
    """The leave alone ends it, whatever its first day."""
    assert _rules(**_WHOLE).integration_end(date(2026, 1, 10)) == date.max


@pytest.mark.parametrize(
    ("length", "expected"),
    [({"integration_days": 150}, Decimal(20)), (_WHOLE, Decimal(200))],
    ids=["days", "whole-leave"],
)
def test_a_holiday_after_five_months(
    length: dict[str, object], expected: Decimal
) -> None:
    """Leave from 10 December to 10 June, 100% on 2 June.

    150 days end on 8 May: the holiday alone is topped up, 100 - 80 = 20.  In a
    whole leave the ten days take 20 each, the holiday among them, once.
    """
    source = _rules(**length).provenance
    holiday = MaternityHoliday(rate=Decimal(1), provenance=source)
    rules = _rules(**length, holiday=holiday)
    paid = _top_up(rules, date(2026, 6, 1), date(2026, 6, 10), date(2025, 12, 10))
    assert paid == expected


def test_five_months_then_thirty_days_at_half() -> None:
    """Logistica art. 64 c. 1 b, a daily base of 40: the INPS pays 32 a day.

    June: 9 days x (100 - 32) = 612 and 21 days x (50 - 32) = 378.
    July: the thirty days end on the 9th, 9 x 18 = 162.
    """
    rules = _rules(
        integration_months=5,
        next_integration_rate=Decimal("0.5"),
        next_integration_days=30,
    )
    june = _top_up(rules, date(2026, 6, 1), date(2026, 6, 30), base=40)
    july = _top_up(rules, date(2026, 7, 1), date(2026, 7, 30), base=40)
    assert (june, july) == (Decimal(990), Decimal(162))


@pytest.mark.parametrize(
    "length", [{"integration_days": 150}, {"integration_months": 5}]
)
def test_one_length_alone(length: dict[str, object]) -> None:
    """The whole leave beside a length of days or months is refused."""
    with pytest.raises(ValidationError, match="days, months or the whole leave"):
        _rules(**length, **_WHOLE)


def test_no_period_follows_the_whole_leave() -> None:
    """Nothing is left of the leave for a second share."""
    with pytest.raises(ValidationError, match="requires a first period"):
        _rules(**_WHOLE, next_integration_rate=Decimal("0.5"), next_integration_days=30)
