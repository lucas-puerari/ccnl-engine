"""The gross, the pay item and the posting of standard work and bonus events.

July 2026: a bonus keeps its kind in the item and the ledger, a sick spell with
a waiting period pays the days after it, and an absence counts eight-hour days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Literal, cast

import pytest

from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    BonusEvent,
    NightShiftEvent,
    SickLeaveEvent,
)
from italian_payroll_engine.event.standard.handlers import (
    _make_standard_event_intent,
    _standard_event_gross,
    _standard_event_item,
    _work_time_item,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    AbsenceDeduction,
    BonusEarning,
    CompetencePeriod,
    SicknessItem,
)

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.policies import PolicyResolution

_PERIOD = CompetencePeriod(year=2026, month=7)
_PAID = date(2026, 7, 31)


@pytest.mark.parametrize(
    ("kind", "item_kind", "ledger_kind"),
    [
        ("commission", "commission_earning", "commission_earning"),
        ("family_allowance", "family_allowance_earning", "family_allowance_earning"),
        (
            "bilateral_income_support",
            "bilateral_income_support_earning",
            "bilateral_income_support_earning",
        ),
        ("productivity_bonus", "bonus_earning", "productivity_bonus_earning"),
        ("bonus", "bonus_earning", "bonus_earning"),
    ],
)
def test_a_bonus_is_an_earning_of_its_own_kind(
    kind: Literal[
        "commission",
        "family_allowance",
        "bilateral_income_support",
        "productivity_bonus",
        "bonus",
    ],
    item_kind: str,
    ledger_kind: str,
) -> None:
    """A commission and the two sums of a third party keep their kind in both.

    A productivity bonus is a bonus earning in the item, and its ledger entry
    names the productivity kind; a plain bonus is a bonus earning in both.
    """
    due = True if kind == "bilateral_income_support" else None
    event = BonusEvent(
        date(2026, 7, 1), Decimal(100), kind, support_contributions_due=due
    )

    item, pay_item_kind = _standard_event_item(
        event, Decimal(100), "bonus_1", _PERIOD, _PAID
    )

    assert isinstance(item, BonusEarning)
    assert item.kind == item_kind
    assert item.quantity == 1
    assert pay_item_kind == ledger_kind


@pytest.mark.parametrize(("waiting", "gross"), [(0, "100.00"), (1, "66.67")])
def test_a_waiting_period_takes_off_its_share_of_the_spell(
    waiting: int, gross: str
) -> None:
    """A 100 spell of three days: a waiting day is 100 / 3 = 33.33 off it.

    With no waiting day the spell is paid whole; with one, 100 - 33.33 = 66.67.
    """
    event = SickLeaveEvent(
        date(2026, 7, 1),
        Decimal(100),
        sick_days=3,
        waiting_period_days=waiting,
    )

    assert _standard_event_gross(event) == Decimal(gross)


@pytest.mark.parametrize(("waiting", "gross"), [(2, "33.33"), (3, "0.00")])
def test_the_waiting_days_are_rounded_once(waiting: int, gross: str) -> None:
    """Two thirds of 100 are 66.67; a spell of waiting days only pays nothing."""
    event = SickLeaveEvent(
        date(2026, 7, 1), Decimal(100), sick_days=3, waiting_period_days=waiting
    )

    assert _standard_event_gross(event) == Decimal(gross)


def test_sick_pay_retains_the_original_spell_days() -> None:
    """The paid portion is 120 less one third, but the item holds all three days."""
    event = SickLeaveEvent(
        date(2026, 7, 6), Decimal(120), sick_days=3, waiting_period_days=1
    )
    net_of_waiting = Decimal(120) - Decimal(120) / 3
    item, kind = _standard_event_item(event, net_of_waiting, "sick_1", _PERIOD, _PAID)
    assert kind == "sickness_item"
    assert isinstance(item, SicknessItem)
    assert item.sick_days == Decimal(3)
    assert item.amount == net_of_waiting
    assert item.quantity == Decimal(1)
    assert (item.item_id, item.competence_period, item.payment_date) == (
        "sick_1",
        _PERIOD,
        _PAID,
    )


def test_a_supplement_the_rate_has_not_resolved_is_refused() -> None:
    """A night shift with no supplement amount has no gross to post."""
    with pytest.raises(
        ValueError, match=r"^the supplement must be resolved before the gross$"
    ):
        _standard_event_gross(NightShiftEvent(date(2026, 7, 6), hours=Decimal(4)))


def test_absence_days_count_eight_hours_each() -> None:
    """Sixteen absent hours are two eight-hour days, deducted as 200.00."""
    event = AbsenceEvent(date(2026, 7, 6), Decimal(16))

    item, pay_item_kind = _work_time_item(
        event, Decimal(-200), "absence_1", _PERIOD, _PAID
    )

    assert pay_item_kind == "absence_deduction"
    assert isinstance(item, AbsenceDeduction)
    assert item.absence_days == Decimal(2)
    assert item.amount == Decimal(200)


def test_an_absence_posting_names_the_policy_that_resolved_it() -> None:
    """The deduction of 71.46 is posted against the policy id it came from."""
    resolution = cast("PolicyResolution", SimpleNamespace(policy_id="policy-7"))
    event = AbsenceEvent(date(2026, 7, 6), Decimal(8))

    intent = _make_standard_event_intent(
        event, Decimal("-71.46"), "absence_1", "absence_deduction", resolution
    )

    assert intent.account is AccountKind.EMPLOYEE_DEDUCTIONS
    assert intent.amount == Decimal("71.46")
    assert intent.policy_decision_id == "policy-7"
