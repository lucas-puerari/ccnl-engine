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

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    CompetencePeriod,
    EmployeeWithholdingItem,
)
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.services import _make_entry
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.personal_withholding.inputs import (
    INSTALLMENT_KINDS,
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.personal_withholding.limit.rules import ASSIGNMENT_LIMIT
from italian_payroll_engine.personal_withholding.models import WithheldToDate
from italian_payroll_engine.personal_withholding.services import (
    _applies,
    post_personal_withholdings,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.tax_credit.recovery.models import InstallmentRun

if TYPE_CHECKING:
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext

_STARTED = date(2026, 3, 1)
_PAID = date(2026, 3, 31)


def _context(
    *orders: PersonalWithholding,
    carried: tuple[WithheldToDate, ...] = (),
    final: bool = False,
) -> RunContext:
    """Build a March run with the stated orders and opening history.

    Returns:
        The regular or final run context, with no payslip calculated.
    """
    return build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 3),
            payment_date=_PAID,
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            employment_period=EmploymentPeriod(
                date(2026, 1, 1), _PAID if final else None
            ),
            run=PayrollRun(RunKind.TERMINATION, 3, 2026) if final else None,
            opening_state=PeriodState(
                cash=TaxCashState(
                    tax_year=2026,
                    obligations=EmploymentObligations(personal_withholdings=carried),
                )
            ),
            personal_withholdings=orders,
        ),
        bundled_repository(),
        bundled_policies(),
    )


def _earnings(ctx: RunContext, net: int) -> LedgerEntry:
    """Supply only cash earnings for a run with no other deductions.

    Returns:
        A cash earnings entry for the given net amount.
    """
    return _make_entry(
        "pay",
        "pay",
        "base_salary_earning",
        ctx.cp,
        _PAID,
        AccountKind.CASH_EARNINGS,
        Decimal(net),
    )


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
    assert creditor.inputs["installment"] == "none"
    (issue,) = result.issues
    assert issue.code == "employer_advance_residual"


@pytest.mark.parametrize(
    ("kind", "starts", "run", "applies"),
    [
        (PersonalWithholdingKind.SALARY_ASSIGNMENT, 27, RunKind.REGULAR, True),
        (PersonalWithholdingKind.SALARY_ASSIGNMENT, 27, RunKind.THIRTEENTH, False),
        (PersonalWithholdingKind.SALARY_ASSIGNMENT, 28, RunKind.REGULAR, False),
        (PersonalWithholdingKind.TAX_COLLECTION, 27, RunKind.THIRTEENTH, True),
        (PersonalWithholdingKind.TAX_COLLECTION, 27, RunKind.ADJUSTMENT, False),
    ],
)
def test_a_deduction_applies_from_its_start_to_the_runs_of_its_kind(
    kind: PersonalWithholdingKind, starts: int, run: RunKind, applies: bool
) -> None:
    """Paid on the 27th; an instalment is monthly, a garnishment every payment."""
    paid = date(2026, 3, 27)
    installment = Decimal(100) if kind in INSTALLMENT_KINDS else None
    withholding = PersonalWithholding(
        "order",
        kind,
        date(2026, 1, 1),
        date(2026, 3, starts),
        Decimal(1000),
        installment,
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(payment_date=paid),
            installment_run=InstallmentRun(),
            closes_employment=False,
            run_kind=run,
        ),
    )

    assert _applies(ctx, withholding) is applies


def test_assignment_posts_one_installment_and_carries_the_new_total() -> None:
    """Of €200 due, €50 was withheld before; take €30 within the €200 cap."""
    order = PersonalWithholding(
        "assignment",
        PersonalWithholdingKind.SALARY_ASSIGNMENT,
        _STARTED,
        _STARTED,
        Decimal(200),
        Decimal(30),
    )
    ctx = _context(order, carried=(WithheldToDate("assignment", Decimal(50)),))

    result = post_personal_withholdings(ctx, (_earnings(ctx, 1000),))

    (item,) = result.items
    (entry,) = result.entries
    assert isinstance(item, EmployeeWithholdingItem)
    assert (item.quantity, item.amount) == (Decimal(1), Decimal(30))
    assert entry.pay_item_id == item.item_id
    assert (entry.account, entry.amount) == (
        AccountKind.PERSONAL_WITHHOLDINGS,
        Decimal(30),
    )
    assert entry.policy_decision_id == "it/contribution/employee"
    assert result.withheld == (WithheldToDate("assignment", Decimal(80)),)


def test_assignment_decision_explains_the_installment() -> None:
    """Art. 5 DPR 180/1950: one fifth of €500 is €100; only €30 is due this run."""
    order = PersonalWithholding(
        "assignment",
        PersonalWithholdingKind.SALARY_ASSIGNMENT,
        _STARTED,
        _STARTED,
        Decimal(200),
        Decimal(30),
    )
    ctx = _context(order)

    (decision,) = post_personal_withholdings(ctx, (_earnings(ctx, 500),)).decisions

    assert decision.status is CalculationStatus.FINAL
    assert decision.source == ASSIGNMENT_LIMIT.source
    assert decision.inputs == {
        "withholding_id": "assignment",
        "kind": "salary_assignment",
        "notified_on": "2026-03-01",
        "net_base": Decimal(500),
        "legal_limit": Decimal(100),
        "installment": Decimal(30),
        "residual_before": Decimal(200),
        "residual_after": Decimal(170),
    }


def test_later_advance_can_only_take_the_pay_the_first_leaves() -> None:
    """The earlier €70 instalment leaves €20 of the €90 run, not €50."""
    first = PersonalWithholding(
        "first",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        _STARTED,
        _STARTED,
        Decimal(200),
        Decimal(70),
    )
    later = PersonalWithholding(
        "later",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 2),
        date(2026, 3, 2),
        Decimal(200),
        Decimal(50),
    )
    ctx = _context(later, first)

    result = post_personal_withholdings(ctx, (_earnings(ctx, 90),))

    assert [entry.amount for entry in result.entries] == [Decimal(70), Decimal(20)]


@pytest.mark.parametrize("installment", [None, Decimal(30)])
def test_same_kind_garnishments_report_a_missing_assigned_amount(
    installment: Decimal | None,
) -> None:
    """Art. 553 c.p.c.: the ordinanza must specify what each creditor takes."""
    first = PersonalWithholding(
        "first",
        PersonalWithholdingKind.ORDINARY,
        _STARTED,
        _STARTED,
        Decimal(200),
        Decimal(40),
    )
    later = PersonalWithholding(
        "later",
        PersonalWithholdingKind.ORDINARY,
        date(2026, 3, 2),
        date(2026, 3, 2),
        Decimal(200),
        installment,
    )
    ctx = _context(first, later)

    result = post_personal_withholdings(ctx, (_earnings(ctx, 500),))

    if installment is None:
        (issue,) = result.issues
        assert (issue.code, issue.status, issue.fact) == (
            "personal_withholding_unassigned",
            CalculationStatus.INCOMPLETE,
            "installment",
        )
    else:
        assert result.issues == ()


def test_a_run_without_orders_keeps_the_withholding_history() -> None:
    """The absence of the order means no new withholding, not a reset."""
    history = (WithheldToDate("assignment", Decimal(50)),)
    ctx = _context(carried=history)

    result = post_personal_withholdings(ctx, (_earnings(ctx, 500),))

    assert result.withheld == history
    assert result.items == ()
    assert result.entries == ()
    assert result.decisions == ()


def test_final_run_reports_the_unpaid_creditor_balance_and_net_tfr() -> None:
    """Of €400 due, €50 was withheld earlier and €100 now (a fifth of €500)."""
    order = PersonalWithholding(
        "creditor",
        PersonalWithholdingKind.ORDINARY,
        _STARTED,
        _STARTED,
        Decimal(400),
    )
    ctx = _context(
        order, carried=(WithheldToDate("creditor", Decimal(50)),), final=True
    )
    entries = (
        _earnings(ctx, 500),
        _make_entry(
            "tfr",
            "tfr",
            "tfr_settlement_item",
            ctx.cp,
            _PAID,
            AccountKind.TFR_SETTLEMENT,
            Decimal(200),
        ),
        _make_entry(
            "tfr_tax",
            "tfr",
            "tfr_settlement_item",
            ctx.cp,
            _PAID,
            AccountKind.SEPARATE_TAX,
            Decimal(50),
        ),
    )

    result = post_personal_withholdings(ctx, entries)

    (issue,) = result.issues
    assert issue.code == "personal_withholding_residual"
    # The issue exposes these figures only in its message: €250 due and €150 net TFR.
    residual = issue.message.split(" of the ordinary creditor", 1)[0].split()[-1]
    tfr_net = issue.message.split(" of TFR net of its tax", 1)[0].split()[-1]
    assert (Decimal(residual), Decimal(tfr_net)) == (Decimal(250), Decimal(150))
    assert result.withheld == ()
