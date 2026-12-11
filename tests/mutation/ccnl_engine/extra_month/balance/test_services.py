"""The windows chained payslips leave in the state.

Commercio level 4 from 1 January 2026, each month on the 28th: the regular
runs record the windows of the tredicesima (paid in December 2026) and of
the quattordicesima (paid on 1 July); the fourteenth run takes its window
out, and the month of a termination takes every window out.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from ccnl_engine import PayrollEngine, PayrollRun
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind
from ccnl_engine.inputs import EmploymentPeriod
from tests.knowledge.ccnl_engine.builders_configuration import commercio_l4, period

_ENGINE = PayrollEngine.bundled()
_13, _14 = ExtraMonthKind.THIRTEENTH, ExtraMonthKind.FOURTEENTH


def _chain(months: int, ended_on: date | None = None) -> PeriodState:
    employment = commercio_l4(
        None if ended_on is None else EmploymentPeriod(date(2026, 1, 1), ended_on)
    )
    state = PeriodState.zero()
    for month in range(1, months + 1):
        state = _ENGINE.calculate_period(
            replace(period(employment, month), opening_state=state)
        ).closing_state
    return state


def _keys(state: PeriodState) -> list[tuple[ExtraMonthKind, int, Decimal]]:
    return [
        (w.kind, w.payment_year, w.matured) for w in state.accrual.extra_month_windows
    ]


def test_regular_runs_record_the_open_windows() -> None:
    """After March: three twelfths of each window, in payment order."""
    assert _keys(_chain(3)) == [(_14, 2026, Decimal(3)), (_13, 2026, Decimal(3))]


def test_the_fourteenth_run_pays_its_window() -> None:
    """The June fourteenth closes its window; July opens the next one."""
    june = _chain(6)
    employment = commercio_l4()
    paid = _ENGINE.calculate_period(
        replace(
            period(employment, 6, payment_date=date(2026, 7, 1)),
            run=PayrollRun.fourteenth(2026, 6),
            opening_state=june,
        )
    ).closing_state
    july = _ENGINE.calculate_period(
        replace(period(employment, 7), opening_state=paid)
    ).closing_state

    assert _keys(paid) == [(_13, 2026, Decimal(6))]
    assert _keys(july) == [(_13, 2026, Decimal(7)), (_14, 2027, Decimal(1))]


def test_the_termination_month_leaves_no_window() -> None:
    """Ending on 20 March, the March payslip liquidates every window."""
    assert _keys(_chain(3, ended_on=date(2026, 3, 20))) == []
