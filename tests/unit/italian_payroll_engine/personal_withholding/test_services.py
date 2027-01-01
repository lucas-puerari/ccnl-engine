"""Garnishments and salary assignments on the payslips of a Metalmeccanico C3.

The engine withholds them last, from the net pay, carries what it withheld
in the closing state across runs and tax years, and reports at the end of
the employment what is still due.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.services import _make_entry
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.personal_withholding.services import (
    post_personal_withholdings,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.tax_credit.recovery.models import InstallmentRun

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("net", "taken", "reason"), [(1000, 100, "withheld"), (0, 0, "nothing_withheld")]
)
def test_last_month_prioritizes_creditor_and_closes_only_the_advance(
    net: int, taken: int, reason: str
) -> None:
    """The creditor takes one tenth; only the employer can collect from the €150 TFR."""
    paid = date(2027, 1, 13)
    started = date(2026, 12, 1)
    competence = CompetencePeriod(year=2026, month=12)
    tax = PersonalWithholding(
        "collector",
        PersonalWithholdingKind.TAX_COLLECTION,
        started,
        started,
        Decimal(400),
    )
    advance = PersonalWithholding(
        "advance",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        started,
        started,
        Decimal(1200),
        Decimal(50),
        whole_at_end=True,
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                payment_date=paid, personal_withholdings=(tax, advance)
            ),
            opening=PeriodState.zero(),
            installment_run=InstallmentRun(),
            closes_employment=True,
            run_kind=RunKind.TERMINATION,
            run_id="closing",
            cp=competence,
            resolver=bundled_policies(),
            policy_context=PolicyContext(2027, paid),
        ),
    )
    entries = (
        _make_entry(
            "pay",
            "pay",
            "base_salary_earning",
            competence,
            paid,
            AccountKind.CASH_EARNINGS,
            Decimal(net),
        ),
        _make_entry(
            "tfr",
            "tfr",
            "tfr_settlement_item",
            competence,
            paid,
            AccountKind.TFR_SETTLEMENT,
            Decimal(150),
        ),
    )
    result = post_personal_withholdings(ctx, entries)
    creditor, employer = result.decisions
    assert (
        creditor.amount,
        creditor.reason_code,
        creditor.rule,
        creditor.rule_version,
    ) == (
        Decimal(taken),
        reason,
        "dlgs33-2025-art171",
        "2027",
    )
    assert employer.amount == Decimal(1050 if net else 150)
    (issue,) = result.issues
    assert issue.code == "employer_advance_residual"
