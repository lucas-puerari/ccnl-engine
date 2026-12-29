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
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    ImportedRatei,
    OpeningBalances,
    stored_closing_state,
    stored_state_from_json,
    stored_state_to_json,
)
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )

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
    window = ImportedRatei(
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


@pytest.mark.parametrize(
    ("imported", "april", "paid"),
    [
        (Decimal(1), Decimal(2), Decimal("445.95")),
        (Decimal(2), Decimal(3), Decimal("594.58")),
        (Decimal(3), Decimal(4), Decimal("743.23")),
    ],
)
def test_an_imported_window_adds_only_the_months_after_it(
    imported: Decimal, april: Decimal, paid: Decimal
) -> None:
    """1, 2 or 3 ratei imported at 31 March, one already paid.

    April adds one rateo to the imported ones, and the fourteenth of 1 July
    pays them plus May and June less the one paid: 3, 4 or 5 ratei of
    148.65.  The state stored after April and read back pays the same.
    """
    window = ImportedRatei(
        kind=_14,
        payment_year=2026,
        through=date(2026, 3, 31),
        matured=imported,
        liquidated=Decimal(1),
    )
    state = _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            competence_runs=tuple(
                PayrollRunId(2026, m, RunKind.REGULAR) for m in (1, 2, 3)
            ),
            inps_bases=(InpsBaseYtd(2026, Decimal(6000), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
            extra_month_windows=(window,),
        )
    )
    employment = commercio_l4()
    after = _ENGINE.calculate_period(
        replace(period(employment, 4), opening_state=state)
    )
    (fourteenth,) = (
        w for w in after.closing_state.accrual.extra_month_windows if w.kind is _14
    )
    assert (fourteenth.matured, fourteenth.days_known) == (april, False)

    stored = stored_state_to_json(stored_closing_state(after))
    state = stored_state_from_json(stored).state
    for month in (5, 6):
        state = _ENGINE.calculate_period(
            replace(period(employment, month), opening_state=state)
        ).closing_state
    july = _ENGINE.calculate_period(
        replace(
            period(employment, 6, payment_date=date(2026, 7, 1)),
            run=PayrollRun.fourteenth(2026, 6),
            opening_state=state,
        )
    )
    assert july.period_gross == paid


def test_a_run_inside_the_imported_months_adds_nothing() -> None:
    """A March run on ratei imported to 31 March keeps their count."""
    window = ImportedRatei(
        kind=_14,
        payment_year=2026,
        through=date(2026, 3, 31),
        matured=Decimal(2),
        liquidated=Decimal(0),
    )
    state = _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(InpsBaseYtd(2026, Decimal(0), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
            extra_month_windows=(window,),
        )
    )
    march = _ENGINE.calculate_period(
        replace(period(commercio_l4(), 3), opening_state=state)
    ).closing_state

    (kept,) = (w for w in march.accrual.extra_month_windows if w.kind is _14)
    assert (kept.matured, kept.days_known) == (Decimal(2), False)


def _known_from(day: date) -> PeriodState:
    state = _chain(3)
    return replace(
        state,
        accrual=replace(
            state.accrual,
            extra_month_windows=(),
            extra_month_windows_known_from=day,
        ),
    )


def _june_issues(state: PeriodState) -> list[CalculationIssue]:
    result = _ENGINE.calculate_period(
        replace(
            period(commercio_l4(), 6, payment_date=date(2026, 7, 1)),
            run=PayrollRun.fourteenth(2026, 6),
            opening_state=state,
        )
    )
    return [i for i in result.issues if i.code == "extra_month_history_unknown"]


def test_the_unknown_history_issue_names_the_ratei_and_the_way_out() -> None:
    """Provisional, not blocking, on the base salary, with the import to do."""
    (issue,) = _june_issues(_known_from(date(2026, 4, 1)))
    assert issue.capability == "base_salary"
    assert issue.blocks is False
    assert issue.fact == "opening_state"
    assert issue.message == (
        "the ratei of fourteenth count as accruing the months before "
        "2026-04-01, whose absences the state does not record (an earlier "
        "schema or an import without its windows): import the window with "
        "OpeningBalances.extra_month_windows"
    )


def test_a_window_that_starts_on_the_known_day_has_no_issue() -> None:
    """Known from the hire on 1 January: the whole window is known."""
    assert _june_issues(_known_from(date(2026, 1, 1))) == []


def _rateo_decision(state: PeriodState) -> CalculationDecision:
    result = _ENGINE.calculate_period(
        replace(
            period(commercio_l4(), 6, payment_date=date(2026, 7, 1)),
            run=PayrollRun.fourteenth(2026, 6),
            opening_state=state,
        )
    )
    (decision,) = (d for d in result.decisions if d.inputs.get("kind") == "fourteenth")
    return decision


def test_the_rateo_decision_names_its_rule_and_source() -> None:
    """Six ratei known: final, on the base salary, from the CCNL clause."""
    decision = _rateo_decision(_chain(6))
    assert decision.capability == "base_salary"
    assert decision.status is CalculationStatus.FINAL
    assert decision.source is not None
    assert decision.rule_version not in {"", "None"}


def test_a_rateo_of_unknown_absences_is_provisional() -> None:
    """March of unknown effect on the window: the decision is provisional."""
    june = _chain(6)
    march = tuple(date(2026, 3, day) for day in range(1, 32))
    windows = tuple(
        replace(w, unknown_days=march) for w in june.accrual.extra_month_windows
    )
    unknown = replace(june, accrual=replace(june.accrual, extra_month_windows=windows))
    decision = _rateo_decision(unknown)
    assert decision.status is CalculationStatus.PROVISIONAL
