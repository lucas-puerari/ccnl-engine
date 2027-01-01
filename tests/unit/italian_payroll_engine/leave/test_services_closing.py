"""The run that ends the employment pays all the leave left."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave import services
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.leave.settlement.test_services import _terms

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.period.context.services import RunContext

_RULES = present(present(load_ccnl("bancari-abi").work_rules).leave_rules)


def test_the_ferie_left_are_settled_at_the_end(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Three days of 2,600 over 26: 300.00, and nothing is left on the account."""
    rules = _RULES.model_copy(
        update={
            "termination": LeaveTermination(
                ferie_divisor=Decimal(26), permits_hourly=True
            )
        }
    )
    opening = LeaveAccount((
        LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(36), Decimal(0)),
    ))
    pay = replace(_terms(rules, Decimal(160)), monthly_pay=Decimal(2600))
    monkeypatch.setattr(services, "_taken", lambda *_: (opening, None))
    monkeypatch.setattr(services, "_settlement_terms", lambda *_: pay)
    ctx = cast("RunContext", SimpleNamespace(closes_employment=True))

    result = services._paid(
        ctx,
        opening,
        LeaveTerms(rules, "rule", "version"),
        Decimal(0),
        lambda _: Decimal(0),
    )

    settlement = present(result.settlement)
    assert [i.amount for i in settlement.items] == [Decimal("300.00")]
    assert result.account.unsettled() == ()
