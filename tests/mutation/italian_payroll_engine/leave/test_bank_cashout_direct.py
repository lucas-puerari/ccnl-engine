"""Direct empty-balance immediate bank cashout."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.services import _role_bank_cashout

if TYPE_CHECKING:
    from italian_payroll_engine.leave.handlers import LeaveTerms
    from italian_payroll_engine.period.context.services import RunContext


def test_eligible_role_without_hours_has_nothing_due() -> None:
    """A qualifying role cannot trigger settlement of an empty bank."""
    work = load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    bank = work.leave_rules.banked_overtime
    assert bank is not None
    rules = work.leave_rules.model_copy(
        update={
            "banked_overtime": bank.model_copy(update={"cashout_role": "cashier"}),
        }
    )
    terms = cast("LeaveTerms", SimpleNamespace(rules=rules))
    ctx = cast(
        "RunContext",
        SimpleNamespace(request=SimpleNamespace(roles=frozenset({"cashier"}))),
    )
    assert _role_bank_cashout(ctx, LeaveAccount(), terms) is None
