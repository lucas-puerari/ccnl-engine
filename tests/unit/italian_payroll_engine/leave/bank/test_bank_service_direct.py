"""Direct rejection of an unlisted banked-overtime tier."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.bank.services import accrue_banked
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.types import OvertimeKind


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


@pytest.mark.parametrize(
    ("own_hour", "multiplier", "premium"),
    [(True, "1.07", "8.40"), (True, None, "18.00"), (False, "1.07", "18.00")],
    ids=["stated", "by-kind", "other-bank"],
)
def test_a_stated_multiplier_prices_the_hours_of_an_overtime_hour_bank(
    own_hour: bool, multiplier: str | None, premium: str
) -> None:
    """Ten hours are 120 twelfths: 8.40 at 7%, 18 at the 15% of their kind."""
    rules = present(present(load_ccnl("poste-italiane-k700").work_rules).leave_rules)
    bank = present(rules.banked_overtime).model_copy(update={"overtime_hour": own_hour})
    event = OvertimeEvent(
        date(2026, 8, 12),
        Decimal(10),
        multiplier=None if multiplier is None else Decimal(multiplier),
        banked=True,
    )
    account = accrue_banked(
        LeaveAccount(), rules.model_copy(update={"banked_overtime": bank}), (event,)
    )

    (balance,) = account.balances
    assert balance.premium_twelfths == Decimal(premium)
