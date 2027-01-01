"""Amounts due and net-pay postings for disciplinary fines."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.personal_withholding.fine.handlers import FINE_WITHHELD
from italian_payroll_engine.personal_withholding.fine.services import (
    fine_due,
    withhold_fine,
)
from italian_payroll_engine.run.types import PeriodId

_FEATURE = "disciplinary_fine"


def _decision(
    capability: str, reason: str, amount: Decimal | None
) -> CalculationDecision:
    return CalculationDecision(
        capability=capability,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule="r",
        rule_version="v",
        amount=amount,
    )


@pytest.mark.parametrize(
    ("decisions", "expected"),
    [
        (
            (
                _decision(_FEATURE, FINE_WITHHELD, Decimal("12.30")),
                _decision(_FEATURE, FINE_WITHHELD, Decimal("7.70")),
                _decision(_FEATURE, FINE_WITHHELD, None),
                _decision(_FEATURE, "other", Decimal(5)),
                _decision("board_price", FINE_WITHHELD, Decimal(9)),
            ),
            Decimal(20),
        ),
        ((), Decimal(0)),
    ],
)
def test_fine_due_sums_only_fines_and_returns_a_decimal(
    decisions: tuple[CalculationDecision, ...], expected: Decimal
) -> None:
    """Only fine decisions contribute; an empty sum is still money."""
    due = fine_due(decisions)

    assert isinstance(due, Decimal)
    assert due == expected


@pytest.mark.parametrize(
    ("net", "unpaid"),
    [(Decimal(0), Decimal("12.40")), (Decimal("7.40"), Decimal("5.00"))],
)
def test_fine_withholds_available_net_and_reports_the_shortfall(
    net: Decimal, unpaid: Decimal
) -> None:
    """A 12.40 fine leaves 5.00 unpaid from 7.40 of net, or all without net."""
    payment_date = date(2026, 1, 27)
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 1),
        payment_date=payment_date,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(10)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    cash = LedgerEntry(
        entry_id="cash",
        competence_period=ctx.cp,
        payment_date=payment_date,
        pay_item_id="salary",
        pay_item_kind="salary",
        account=AccountKind.CASH_EARNINGS,
        amount=net,
    )

    items, entries, issues = withhold_fine(
        ctx, (cash,) if net else (), Decimal("12.40")
    )

    if net:
        (item,) = items
        (entry,) = entries
        assert item.item_id == f"disciplinary_fine_{ctx.run_id}"
        assert item.amount == entry.amount == net
        assert entry.account is AccountKind.PERSONAL_WITHHOLDINGS
    else:
        assert (items, entries) == ((), ())
    (issue,) = issues
    assert issue.code == "disciplinary_fine_residual"
    assert issue.capability == _FEATURE
    assert issue.message == (
        f"the net pay does not cover {unpaid} of the fine: "
        "recover it outside the payroll"
    )
