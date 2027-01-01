"""Direct tests of the net-only debt posting and its final residual."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.services import _make_entry
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.withholding.cap.debt.services import settle_net_pay_debt
from italian_payroll_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal


@pytest.mark.parametrize(
    ("opening", "net", "final", "closed_by", "residual", "adjustment", "code"),
    [
        ("0", "25", False, None, "0", "0", None),
        ("10", "0", False, None, "10", "0", None),
        ("10", "-5", False, None, "15", "5", "net_pay_debt_carried"),
        ("10", "-5", False, RunKind.REGULAR, "15", "5", "net_pay_debt_residual"),
        ("10", "-5", False, RunKind.THIRTEENTH, "15", "5", "net_pay_debt_carried"),
        ("10", "5", False, None, "5", "-5", None),
        ("10", "5.005", False, None, "4.995", "-5.005", None),
        ("10", "25", True, None, "0", "-10", None),
        ("10", "5", True, None, "5", "-5", "net_pay_debt_residual"),
    ],
)
def test_settle_net_pay_debt(
    opening: str,
    net: str,
    final: bool,
    closed_by: RunKind | None,
    residual: str,
    adjustment: str,
    code: str | None,
) -> None:
    """The signed net movement and the balance account for every amount once."""
    cp = CompetencePeriod(year=2026, month=3)
    paid = date(2026, 3, 27)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            opening=PeriodState(
                accrual=EmploymentAccrualState(
                    competence_runs=(
                        () if closed_by is None else (PayrollRunId(2026, 3, closed_by),)
                    )
                ),
                cash=TaxCashState(
                    obligations=EmploymentObligations(net_pay_debt=_D(opening))
                ),
            ),
            installment_run=SimpleNamespace(final=final),
            cp=cp,
            run_id="2026-03-regular",
            request=SimpleNamespace(
                payment_date=paid,
                employment_period=(
                    None
                    if closed_by is None
                    else EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 5))
                ),
            ),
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
    assert debt.carried == (_D(0) if code == "net_pay_debt_residual" else debt.residual)
    assert run_net(ledger + debt.entries) == _D(net) + _D(adjustment)
    assert debt.residual == _D(opening) + _D(adjustment)
    if _D(adjustment):
        (entry,) = debt.entries
        (decision,) = debt.decisions
        assert entry.pay_item_kind == "employee_withholding_item"
        assert decision.inputs == {
            "opening_debt": _D(opening),
            "net_before_debt": _D(net),
        }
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
    assert tuple(issue.code for issue in debt.issues) == ((code,) if code else ())
    if code:
        (issue,) = debt.issues
        assert issue.capability == "net_pay_debt"
        assert issue.status is CalculationStatus.PROVISIONAL
    if code == "net_pay_debt_carried":
        (notice,) = debt.issues
        assert notice.blocks is False
        assert notice.message.startswith(f"this pay leaves {_D(adjustment)} ")
