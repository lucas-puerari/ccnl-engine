"""The extra-month windows a run leaves untouched or empties."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.balance.services import run_windows
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.run.models import PayrollRun, PayrollRunId, RunKind
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_13TH = ExtraMonthWindow(ExtraMonthKind.THIRTEENTH, 2026, date(2026, 5, 31), Decimal(5))
_14TH = ExtraMonthWindow(
    ExtraMonthKind.FOURTEENTH, 2026, date(2026, 5, 31), Decimal(11)
)


def _context(run: PayrollRun | None, ended: date | None = None) -> RunContext:
    accrual = SimpleNamespace(extra_month_windows=(_13TH, _14TH), competence_runs=())
    request = SimpleNamespace(
        run=run,
        opening_state=SimpleNamespace(accrual=accrual),
        employment_period=EmploymentPeriod(date(2025, 1, 1), ended),
    )
    ctx = SimpleNamespace(
        request=request,
        payment=None
        if run is None
        else SimpleNamespace(run_id=PayrollRunId(run.year, run.month, run.run_kind)),
        contract=SimpleNamespace(ccnl=load_ccnl("commercio-confcommercio")),
        accrual=None,
    )
    return cast("RunContext", ctx)


@pytest.mark.parametrize(
    "run",
    [None, PayrollRun(run_kind=RunKind.ADJUSTMENT, month=6, year=2026)],
    ids=["no_month", "adjustment"],
)
def test_a_run_with_no_month_of_its_own_keeps_the_opening_windows(
    run: PayrollRun | None,
) -> None:
    """``None`` keeps them."""
    assert run_windows(_context(run)) is None


def test_the_run_of_an_extra_month_takes_its_window_out() -> None:
    """The 13th paid: the 14th stays."""
    run = PayrollRun(run_kind=RunKind.THIRTEENTH, month=12, year=2026)

    assert run_windows(_context(run)) == (_14TH,)


@pytest.mark.parametrize(
    ("ended", "kinds"),
    [
        # On the last day of June: every rateo is liquidated by the run.
        (date(2026, 6, 30), []),
        # A day later June leaves the windows of both extra months.
        (date(2026, 7, 1), ["thirteenth", "fourteenth"]),
    ],
)
def test_the_month_the_employment_ends_leaves_no_window(
    ended: date, kinds: list[str]
) -> None:
    """An end after the month keeps them."""
    ctx = settlement_context(
        month=6,
        ccnl_id="commercio-confcommercio",
        period=EmploymentPeriod(date(2026, 1, 1), ended),
    )

    windows = run_windows(ctx)

    assert windows is not None
    assert sorted(w.kind.value for w in windows) == sorted(kinds)


def test_a_regular_run_does_not_carry_a_previously_paid_window() -> None:
    """After the July fourteenth, August tracks only December and next July."""
    state = PeriodState.zero()
    state = replace(
        state,
        accrual=replace(
            state.accrual,
            extra_month_windows=(_14TH,),
            competence_runs=(PayrollRunId(2026, 7, RunKind.FOURTEENTH),),
        ),
    )
    context = settlement_context(
        month=8,
        ccnl_id="commercio-confcommercio",
        employment_period=None,
        opening_state=state,
    )
    windows = run_windows(context)
    assert windows is not None
    assert [(w.kind, w.payment_year) for w in windows] == [
        (ExtraMonthKind.THIRTEENTH, 2026),
        (ExtraMonthKind.FOURTEENTH, 2027),
    ]
