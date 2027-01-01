"""Direct checks of recall indemnity bands and payroll treatment."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.recall.handlers import (
    _indemnity,
)
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sickness.term.rules import DailyQuota

_D = Decimal
_FIRST, _LAST = date(2026, 3, 2), date(2026, 3, 4)
_RECALL = MilitaryRecallEvent(date(2026, 1, 4), _LAST)
_PAY = MonthPay(
    MonthlyPayChain(_D(3120), _D(0), ()),
    DailyQuota(DailyDivisorMethod.BY_26, _D(26)),
    2,
    _D(0),
)


@pytest.mark.parametrize(
    ("start", "used", "military", "amount", "missing"),
    [
        (date(2026, 1, 5), 0, None, 420, False),
        (date(2026, 1, 4), 0, None, 280, True),
        (date(2026, 1, 4), 0, _D(1820), 350, False),
        (date(2026, 1, 4), 0, _D(3640), 280, False),
        (date(2026, 1, 4), 0, _D(4000), 280, False),
        (date(2026, 1, 4), 2, _D(1820), 210, False),
    ],
)
def test_only_the_later_days_offset_military_pay(
    start: date,
    used: int,
    military: Decimal | None,
    amount: int,
    *,
    missing: bool,
) -> None:
    """120 per day grows to 140 with extra months, or 70 at half military offset."""
    event = replace(
        _RECALL, started_on=start, full_pay_months_used=used, military_pay=military
    )
    actual, issues = _indemnity(event, (_FIRST, _LAST), _PAY, 2)
    assert actual == _D(amount)
    if missing:
        (issue,) = issues
        assert (issue.code, issue.fact, issue.status, issue.cause, issue.blocks) == (
            "military_pay_unknown",
            "military_pay",
            CalculationStatus.INCOMPLETE,
            IssueCause.FACT,
            True,
        )
    else:
        assert not issues
