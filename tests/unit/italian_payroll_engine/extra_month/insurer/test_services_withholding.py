"""The insurer part of the ratei: recorded in the window, withheld when paid.

Autoscuole, two extra months: an insurer part of 127.22 in the run is 63.61
for each.  The worker was hired on 1 May 2026.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.insurer.services import (
    recorded_ratei,
    withheld_ratei,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import AbsenceDeduction
from italian_payroll_engine.run.models import PayrollRun, PayrollRunId, RunKind
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.extra_month.insurer.results import WithheldRatei
    from italian_payroll_engine.period.context.services import RunContext

_13TH = ExtraMonthKind.THIRTEENTH
_14TH = ExtraMonthKind.FOURTEENTH
_CLAUSE = "work_rules.sickness_rules.counted_indemnity"


def _window(
    kind: ExtraMonthKind, through: date, insurer: str | None = None
) -> ExtraMonthWindow:
    return ExtraMonthWindow(
        kind=kind,
        payment_year=2026,
        through=through,
        matured=Decimal(1),
        insurer_ratei=None if insurer is None else Decimal(insurer),
    )


def _context(
    month: int = 6,
    *,
    windows: tuple[ExtraMonthWindow, ...] = (),
    closed: tuple[PayrollRunId, ...] = (),
    run: RunKind = RunKind.REGULAR,
    settled: tuple[ExtraMonthKind, ...] = (),
    accrued: int = 1,
    ccnl_id: str = "autoscuole-unasca",
) -> RunContext:
    ctx = settlement_context(
        month=month,
        ccnl_id="autoscuole-unasca",
        period=EmploymentPeriod(date(2026, 5, 1), None),
    )
    accrual = EmploymentAccrualState(
        extra_month_windows=windows, competence_runs=closed
    )
    request = replace(
        ctx.request,
        run=PayrollRun(run_kind=run, month=month, year=2026),
        opening_state=PeriodState(accrual=accrual),
    )
    settlements = tuple(
        SimpleNamespace(
            accrued=accrued,
            kind=kind,
            window=SimpleNamespace(end=date(2026, 12, 31)),
        )
        for kind in settled
    )
    contract = replace(ctx.contract, ccnl=load_ccnl(ccnl_id))
    return replace(
        ctx,
        request=request,
        contract=contract,
        settlements=settlements,  # type: ignore[arg-type]
    )


def _withheld(ctx: RunContext, ratei: str = "127.22") -> WithheldRatei:
    totals = SimpleNamespace(insurer_ratei=Decimal(ratei))
    return withheld_ratei(ctx, cast("_EventTotals", totals))


@pytest.mark.parametrize(
    ("month", "stated", "through", "expected"),
    [
        # The window opens in the month of the run: nothing before it.
        (5, None, date(2026, 5, 31), Decimal("63.61")),
        # Known from the opening state, and the share of the month added.
        (6, "10", date(2026, 6, 30), Decimal("73.61")),
        # The window does not count the month: the part stays as before.
        (6, "10", date(2026, 5, 31), Decimal(10)),
        # Months before are not recorded: it stays unknown.
        (6, None, date(2026, 6, 30), None),
    ],
)
def test_each_window_keeps_the_part_before_and_the_share_of_its_month(
    month: int, stated: str | None, through: date, expected: Decimal | None
) -> None:
    """The share goes only to a window that counts the month of the run."""
    opening = () if stated is None else (_window(_13TH, date(2026, 5, 31), stated),)
    ctx = _context(month, windows=opening)

    recorded = recorded_ratei(ctx, (_window(_13TH, through),), Decimal("127.22"))

    assert recorded is not None
    assert [w.insurer_ratei for w in recorded] == [expected]


def test_a_run_that_keeps_the_windows_keeps_them() -> None:
    """``None`` leaves the opening state; without a run nothing is dated."""
    ctx = _context()
    windows = (_window(_13TH, date(2026, 6, 30)),)
    no_run = replace(ctx, request=replace(ctx.request, run=None))

    assert recorded_ratei(ctx, None, Decimal(10)) is None
    assert recorded_ratei(no_run, windows, Decimal(10)) == windows


def test_the_extra_month_run_withholds_the_part_of_its_window() -> None:
    """One deduction out of the INPS and IRPEF bases; the TFR keeps it."""
    windows = (
        _window(_14TH, date(2026, 5, 31), "99"),
        _window(_13TH, date(2026, 5, 31), "25.50"),
    )
    ctx = _context(12, windows=windows, run=RunKind.THIRTEENTH)

    found = _withheld(ctx)

    (item,) = found.items
    (entry,) = found.entries
    (decision,) = found.decisions
    amount = Decimal("25.50")
    assert isinstance(item, AbsenceDeduction)
    assert (item.item_id, item.amount, item.absence_days) == (
        f"insurer_ratei_{ctx.run_id}",
        amount,
        Decimal(0),
    )
    assert (entry.account, entry.amount, entry.source_item_id) == (
        AccountKind.EMPLOYEE_DEDUCTIONS,
        amount,
        item.item_id,
    )
    assert entry.policy_decision_id
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "insurer_ratei_withheld",
        -amount,
    )
    assert decision.rule == f"ccnl/autoscuole-unasca:{_CLAUSE}"
    assert (found.inps, found.tfr, found.irpef) == (amount, Decimal(0), amount)
    assert found.issues == ()


def test_an_unknown_part_is_named_and_not_withheld() -> None:
    """A provisional notice that does not block."""
    ctx = _context(12, run=RunKind.THIRTEENTH)

    found = _withheld(ctx)

    assert found.items == ()
    assert [(i.code, i.fact, i.blocks) for i in found.issues] == [
        ("insurer_ratei_unknown", "insurer_ratei", False)
    ]


@pytest.mark.parametrize(
    ("accrued", "items"), [(1, 1), (0, 0)], ids=["liquidated", "nothing_accrued"]
)
def test_a_liquidated_extra_month_takes_its_part_and_the_share_of_the_month(
    accrued: int, items: int
) -> None:
    """20 recorded and 63.61 of the month."""
    ctx = _context(
        windows=(_window(_13TH, date(2026, 5, 31), "20"),),
        settled=(_13TH,),
        accrued=accrued,
    )

    found = _withheld(ctx)

    assert [i.amount for i in found.items] == [Decimal("83.61")][:items]


@pytest.mark.parametrize(
    ("month", "amounts"),
    [
        # The 14th of June is paid: June's share is withheld by June's run.
        (6, [Decimal("63.61")]),
        # After its month the 14th paid this year takes no more of the month.
        (7, []),
    ],
)
def test_the_share_of_a_month_of_an_extra_month_already_paid(
    month: int, amounts: list[Decimal]
) -> None:
    """The run of the month withholds it itself."""
    closed = (PayrollRunId(2026, 6, RunKind.FOURTEENTH),)

    found = _withheld(_context(month, closed=closed))

    assert [i.amount for i in found.items] == amounts


def test_no_run_and_no_clause_withhold_nothing() -> None:
    """Neither item nor notice."""
    ctx = _context(12, run=RunKind.THIRTEENTH)
    without = replace(ctx, request=replace(ctx.request, run=None))
    silent = _context(
        12, run=RunKind.THIRTEENTH, ccnl_id="metalmeccanico-federmeccanica"
    )

    for found in (_withheld(without), _withheld(silent)):
        assert found.items == ()
        assert found.issues == ()
