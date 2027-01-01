"""The leave of a CCNL that adds months, and the pay before a leave INPS pays.

Acconciatura level 3, hired in January 2020: 1,472.00 of minimo and 23.25 of
increments, 1,495.25 a month, 173 hours; art. 61 bis pays 30% of the minimo for two
months.  Commercio art. 17 adds ninety days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.days.rules import (
    deducted_days,
    month_of_leave,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.violence import handlers
from italian_payroll_engine.absence.insured.violence.handlers import (
    _clause_pay,
)
from italian_payroll_engine.absence.insured.violence.rules import DayShare
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import GenderViolenceLeaveEvent, LeaveHours
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_ID = "acconciatura-estetica-confartigianato"


@pytest.mark.parametrize(("minimum", "expected"), [(False, "45"), (True, "50")])
def test_a_closing_deduction_only_adjusts_the_ordinary_employer_target(
    minimum: bool, expected: str
) -> None:
    """Half of a EUR 100 quota is EUR 50; half of the EUR 10 cap is EUR 5."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.insured_absence is not None
    rules = work.insured_absence.gender_violence
    assert rules is not None
    day, next_day = date(2026, 8, 3), date(2026, 8, 4)
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
    )
    assert _clause_pay(
        (
            DayShare(day, False, Decimal("0.5"), Decimal("0.5")),
            DayShare(next_day, True, Decimal("0.5"), Decimal(0)),
        ),
        GenderViolenceLeaveEvent((day,)),
        pay,
        rules.model_copy(update={"of_minimum": minimum}),
        HourlyTerms(),
        Decimal(173),
        adjustment=Decimal(-10),
    ) == Decimal(expected)


def test_measure_keeps_monthly_leave_distinct_from_statutory_days() -> None:
    """With no statutory days, a clause measured in months takes the month."""
    rules = present(
        present(present(load_ccnl(_ID).work_rules).insured_absence).gender_violence
    )
    day = DayShare(date(2026, 3, 5), False, Decimal(0), Decimal(1))
    assert handlers._measure((day,), None) is deducted_days
    assert handlers._measure((day,), rules) is month_of_leave


def test_employer_pay_adds_piecework_and_hourly_pay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """EUR 50 half-day pay, EUR 6 + 8 piecework and EUR 40 hours make EUR 104."""
    first, last = date(2026, 3, 5), date(2026, 3, 6)
    hours = (LeaveHours(last, Decimal(4)),)
    event = GenderViolenceLeaveEvent((first,), hours)
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
        piecework={first: Decimal(12), last: Decimal(8)},
    )
    shares = (
        DayShare(first, False, Decimal("0.5"), Decimal("0.5")),
        DayShare(last, True, Decimal(0), Decimal("0.5")),
    )
    valuation = Mock(wraps=deducted_days)
    hourly_pay = Mock(return_value=Decimal(40))
    monkeypatch.setattr(handlers, "hours_pay", hourly_pay)
    hourly = HourlyTerms()
    assert handlers._employer_pay(shares, event, pay, valuation, hourly) == Decimal(104)
    valuation.assert_not_called()
    hourly_pay.assert_called_once_with(
        hours,
        (last, last),
        hourly,
        "gender_violence_leave",
        handlers.VIOLENCE_HOURS_UNDERIVED,
    )
