"""Direct tests of the net-only debt posting and its final residual."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.services import _make_entry
from italian_payroll_engine.withholding.cap.debt.services import settle_net_pay_debt
from italian_payroll_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal


@pytest.mark.parametrize(
    ("opening", "net", "final", "residual", "adjustment"),
    [
        ("0", "25", False, "0", "0"),
        ("10", "0", False, "10", "0"),
        ("10", "-5", False, "15", "5"),
        ("10", "5", False, "5", "-5"),
        ("10", "5.005", False, "4.995", "-5.005"),
        ("10", "25", True, "0", "-10"),
        ("10", "5", True, "5", "-5"),
    ],
)
def test_settle_net_pay_debt(
    opening: str, net: str, final: bool, residual: str, adjustment: str
) -> None:
    """The signed net movement and the balance account for every amount once."""
    cp = CompetencePeriod(year=2026, month=3)
    paid = date(2026, 3, 27)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            opening=PeriodState(
                cash=TaxCashState(
                    obligations=EmploymentObligations(net_pay_debt=_D(opening))
                )
            ),
            installment_run=SimpleNamespace(final=final),
            cp=cp,
            run_id="2026-03-regular",
            request=SimpleNamespace(payment_date=paid),
        ),
    )
    account = (
        AccountKind.CASH_EARNINGS
        if _D(net) >= 0
        else AccountKind.EMPLOYEE_CONTRIBUTIONS
    )
    ledger = (_make_entry("base", "base", "base", cp, paid, account, abs(_D(net))),)
    debt = settle_net_pay_debt(ctx, ledger)
    assert debt.residual == _D(residual)
    assert debt.carried == (_D(0) if final else debt.residual)
    assert run_net(ledger + debt.entries) == _D(net) + _D(adjustment)
    assert debt.residual == _D(opening) + _D(adjustment)
    if _D(adjustment):
        (entry,) = debt.entries
        (decision,) = debt.decisions
        assert entry.remittance_code is None
        assert entry.account is (
            AccountKind.NET_PAY_SHORTFALL
            if _D(adjustment) > 0
            else AccountKind.NET_PAY_DEBT_RECOVERY
        )
        assert decision.reason_code == entry.account.value
        assert decision.amount == entry.amount == abs(_D(adjustment))
    else:
        assert debt.entries == ()
        assert debt.decisions == ()
    assert tuple(issue.code for issue in debt.issues) == (
        ("net_pay_debt_residual",) if final and _D(residual) else ()
    )
