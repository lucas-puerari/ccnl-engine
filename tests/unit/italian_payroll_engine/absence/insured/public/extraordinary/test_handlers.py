"""Public extraordinary leave: last pay, statutory ceiling and TFS exclusion."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.absence.insured.public.extraordinary.handlers import (
    handle_public_extraordinary,
)
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.events import ExtraordinaryLeaveEvent
from italian_payroll_engine.pay_item.models import (
    AbsenceDeduction,
    AbsenceIntegrationItem,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.public.builders import (
    WEEK,
    context,
    run_handler,
)

_MONTHLY = Decimal("2298.21")
# Five elements, individually rounded after applying Sanità's 1/26 daily quota.
_DAY = sum(map(Decimal, ("79.87", "3.38", "0.80", "2.96", "1.39")), Decimal(0))
# Art. 42(5-ter): the ceiling includes CPDEL's 23.8% and 13 payments of last pay.
_LAST_PAY_CAP = Decimal("57836.96") / Decimal("1.238") / 13


@pytest.mark.parametrize("difference", [-100, 0, 100])
def test_last_pay_is_limited_by_the_ceiling_including_pension(difference: int) -> None:
    """Sunday counts in leave duration but the workday alone loses its quota."""
    leave = ExtraordinaryLeaveEvent(
        date(2026, 3, 1), WEEK[0], last_fixed_pay=_LAST_PAY_CAP + difference
    )
    effect = run_handler(handle_public_extraordinary, leave)
    paid_month = (_LAST_PAY_CAP + min(difference, 0)) * 13 / 12
    paid = (_DAY * paid_month / _MONTHLY).quantize(Decimal("0.01"), ROUND_HALF_UP)
    debit, credit = effect.items
    assert isinstance(debit, AbsenceDeduction)
    assert isinstance(credit, AbsenceIntegrationItem)
    assert debit.amount == _DAY
    assert debit.absence_days == 1
    assert credit.amount == paid
    assert credit.absence_days == 2
    assert effect.tfr_delta == -_DAY
    assert effect.figurative_pay == 0
    assert effect.cover is DayCover.EMPLOYER
    (decision,) = effect.decisions
    assert decision.amount == paid
    assert decision.rule == "ccnl/sanita-aran:work_rules.insured_absence"
    assert (
        decision.source
        == present(context().insured).rates.extraordinary_leave.provenance.location
    )
    assert not effect.issues


@pytest.mark.parametrize("missing", ["last pay", "ceiling"])
def test_unknown_terms_are_flagged_without_suppressing_payment(missing: str) -> None:
    """The notice identifies the fallback: today's pay, or no ceiling."""
    if missing == "last pay":
        effect = run_handler(
            handle_public_extraordinary, ExtraordinaryLeaveEvent(WEEK[0], WEEK[0])
        )
        # Today's daily pay with a 13th-month rateo.
        paid = _DAY * 13 / 12
        code, fact = "extraordinary_last_pay_unknown", "last_fixed_pay"
        message = "the pay of the run is taken meanwhile"
    else:
        rates = present(context().insured).rates
        no_ceiling = rates.extraordinary_leave.model_copy(update={"yearly_totals": ()})
        effect = run_handler(
            handle_public_extraordinary,
            ExtraordinaryLeaveEvent(WEEK[0], WEEK[0], last_fixed_pay=Decimal(5000)),
            rates=rates.model_copy(update={"extraordinary_leave": no_ceiling}),
        )
        paid = _DAY / _MONTHLY * 5000 * 13 / 12
        code, fact = "extraordinary_leave_ceiling_unknown", None
        message = "for 2026: the days are paid uncapped"
    assert [i.amount for i in effect.items] == [
        _DAY,
        paid.quantize(Decimal("0.01"), ROUND_HALF_UP),
    ]
    (issue,) = effect.issues
    assert (issue.code, issue.fact, issue.blocks) == (code, fact, True)
    assert issue.message.endswith(message)


def test_without_a_daily_quota_nothing_is_posted() -> None:
    """A known last pay cannot substitute for the current quota."""
    leave = ExtraordinaryLeaveEvent(WEEK[0], WEEK[0], last_fixed_pay=Decimal(2000))
    effect = run_handler(handle_public_extraordinary, leave, pay=None)
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "extraordinary_leave",
        True,
    )
