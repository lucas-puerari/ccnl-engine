"""Direct rejection of an unlisted banked-overtime tier."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.bank.services import accrue_banked
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from italian_payroll_engine.working_time.inputs import OvertimeEvent


def test_unlisted_tier_identifies_event_kind() -> None:
    """The bank cannot silently credit a kind it does not hold."""
    work = load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    rules = work.leave_rules
    assert rules.banked_overtime is not None
    bank = rules.banked_overtime.model_copy(
        update={
            "kind_premiums": {OvertimeKind.WEEKDAY: Decimal("0.25")},
        }
    )
    with pytest.raises(InvalidInputError) as caught:
        accrue_banked(
            LeaveAccount(),
            rules.model_copy(update={"banked_overtime": bank}),
            (
                OvertimeEvent(
                    date(2026, 3, 10), Decimal(1), kind=OvertimeKind.NIGHT, banked=True
                ),
            ),
        )
    assert str(caught.value) == "the bank has no overtime tier for night"
    assert caught.value.field == "OvertimeEvent.kind"
    assert caught.value.feature == "leave"
