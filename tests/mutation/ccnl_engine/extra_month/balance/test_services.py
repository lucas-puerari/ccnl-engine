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
from ccnl_engine.contribution.base.models import InpsBaseYtd
from ccnl_engine.extra_month.balance.models import ExtraMonthWindow
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind
from ccnl_engine.inputs import EmploymentPeriod, OpeningBalances
from ccnl_engine.run.models import PayrollRunId, RunKind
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


def _june_fourteenth(state: PeriodState) -> frozenset[str]:
    employment = commercio_l4()
    result = _ENGINE.calculate_period(
        replace(
            period(employment, 6, payment_date=date(2026, 7, 1)),
            run=PayrollRun.fourteenth(2026, 6),
            opening_state=state,
        )
    )
    return frozenset(i.code for i in result.issues)


def test_a_window_older_than_the_known_history_is_provisional() -> None:
    """Known from April: the months to March count as accruing, said so."""
    state = _chain(3)
    unknown = replace(
        state,
        accrual=replace(
            state.accrual,
            extra_month_windows=(),
            extra_month_windows_known_from=date(2026, 4, 1),
        ),
    )
    assert "extra_month_history_unknown" in _june_fourteenth(unknown)
    assert "extra_month_history_unknown" not in _june_fourteenth(state)


def test_an_import_keeps_its_windows_as_matured_not_days() -> None:
    """Imported windows count by their months; without them, from the month after."""
    window = ExtraMonthWindow(
        kind=_14,
        payment_year=2026,
        through=date(2026, 3, 31),
        matured=Decimal(2),
        liquidated=Decimal(1),
    )
    runs = tuple(PayrollRunId(2026, m, RunKind.REGULAR) for m in (1, 2, 3))
    with_windows = _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            competence_runs=runs,
            inps_bases=(InpsBaseYtd(2026, Decimal(6000), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
            extra_month_windows=(window,),
        )
    )
    without = _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            competence_runs=runs,
            inps_bases=(InpsBaseYtd(2026, Decimal(6000), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
        )
    )

    (imported,) = with_windows.accrual.extra_month_windows
    assert (imported.days_known, imported.matured, imported.liquidated) == (
        False,
        Decimal(2),
        Decimal(1),
    )
    assert with_windows.accrual.extra_month_windows_known_from is None
    assert without.accrual.extra_month_windows == ()
    assert without.accrual.extra_month_windows_known_from == date(2026, 4, 1)


def test_a_window_without_weight_stays_without() -> None:
    """A window of an earlier schema has no weight: April does not invent one."""
    march = _chain(3)
    unweighted = replace(
        march,
        accrual=replace(
            march.accrual,
            extra_month_windows=tuple(
                replace(w, weighted=None) for w in march.accrual.extra_month_windows
            ),
        ),
    )
    april = _ENGINE.calculate_period(
        replace(period(commercio_l4(), 4), opening_state=unweighted)
    ).closing_state

    assert {w.weighted for w in april.accrual.extra_month_windows} == {None}
    assert {w.weighted for w in _chain(4).accrual.extra_month_windows} == {Decimal(4)}
