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
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance import services as balance
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.days.rules import PlanAccrualDays, absence_days
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    ImportedRatei,
    OpeningBalances,
    stored_closing_state,
    stored_state_from_json,
    stored_state_to_json,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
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


_COMMERCIO = load_ccnl("commercio-confcommercio")
_METAL = load_ccnl("metalmeccanico-federmeccanica")
_LAVANDERIE = load_ccnl("lavanderie-industriali-assosistema")
_ANASTE = load_ccnl("istituzioni-servizi-socio-assistenziali-anaste")
_ELETTRICO = load_ccnl("elettrico-elettricita-futura")
_ZERO, _HALF = Decimal(0), Decimal("0.5")
_TREDICESIMA = ExtraMonthSchedule(_13, "tredicesima", 12)
_QUATTORDICESIMA = ExtraMonthSchedule(_14, "quattordicesima", 6, 7)
_EMPLOYED = EmploymentPeriod(date(2020, 1, 1))
_NONE = frozenset[date]()


def _request(
    ccnl: CCNL = _COMMERCIO,
    level: str = "4",
    month: int = 3,
    **changes: Any,  # noqa: ANN401
) -> PeriodCalculationRequest:
    values: dict[str, Any] = {
        "employer": EmployerProfile(headcount=Headcount(50)),
        "period_id": PeriodId(year=2026, month=month),
        "payment_date": date(2026, month, 28),
        "ccnl_id": ccnl.meta.ccnl_id,
        "level_code": level,
        "run": PayrollRun.regular(2026, month),
        "employment_period": _EMPLOYED,
    }
    return PeriodCalculationRequest(**(values | changes))


def _context(
    request: PeriodCalculationRequest,
    ccnl: CCNL = _COMMERCIO,
    category: WorkerCategory | None = None,
    **extra: Any,  # noqa: ANN401
) -> Any:  # noqa: ANN401
    """Return the attributes of a run context the window rules read.

    Returns:
        A stand-in for the run context.
    """
    contract = SimpleNamespace(
        ccnl=ccnl, tctx=SimpleNamespace(competence=request.payment_date)
    )
    return cast(
        "Any",
        SimpleNamespace(
            request=request, contract=contract, worker_category=category, **extra
        ),
    )


def _half_time() -> dict[str, Any]:
    return {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }


def _plan(
    *hours: tuple[date, Decimal],
    non_accruing: frozenset[date] = _NONE,
    unknown: frozenset[date] = _NONE,
    extras: tuple[ExtraMonthSchedule, ...] = (),
) -> PlanAccrualDays:
    return PlanAccrualDays(non_accruing, unknown, extras, hours)


_HOURS = (
    (date(2026, 1, 1), _HALF),
    (date(2026, 2, 1), Decimal(1)),
    (date(2026, 4, 1), Decimal("0.25")),
)


def _first(
    end: date = date(2026, 3, 31),
    employment: EmploymentPeriod = _EMPLOYED,
    non_accruing: frozenset[date] = _NONE,
    **changes: Any,  # noqa: ANN401
) -> Decimal | None:
    request = _request(
        employment_period=employment,
        plan_accrual_days=_plan(*_HOURS, non_accruing=non_accruing),
        **changes,
    )
    return balance._first_ratio(_context(request), (_TREDICESIMA, 2026), end)


def test_a_new_window_weighs_the_months_up_to_the_run_at_the_plan_hours() -> None:
    """January half time, February and March full: 2.5 over 3 ratei."""
    assert _first() == Decimal("2.5") / 3


def test_a_new_window_stops_at_the_end_of_the_employment() -> None:
    """Ended 31 March, asked to June: April's quarter time does not weigh."""
    ended = EmploymentPeriod(date(2020, 1, 1), date(2026, 3, 31))
    assert _first(date(2026, 6, 30), ended) == Decimal("2.5") / 3


def test_a_month_a_vertical_part_time_does_not_work_weighs_nothing() -> None:
    """February not worked: January at 0.5 and March at 1, over 2 ratei."""
    pattern = WorkPattern(months=frozenset(range(1, 13)) - {2})
    assert _first(work_pattern=pattern) == Decimal("0.75")


def test_the_days_the_plan_suspends_weigh_nothing_in_a_new_window() -> None:
    """February suspended by the plan: 0.5 and 1 over 2 ratei."""
    february = absence_days(date(2026, 2, 1), date(2026, 2, 28))
    assert _first(non_accruing=february) == Decimal("0.75")


def test_a_part_time_month_accrues_at_its_hours() -> None:
    """20 of 40 hours."""
    assert balance._month_ratio(_context(_request(**_half_time()))) == _HALF


def test_a_split_month_counts_only_the_employed_days() -> None:
    """Ended 20 March: ten days at 20 hours, ten at 40 give 0.75."""
    request = _request(
        employment_period=EmploymentPeriod(date(2020, 1, 1), date(2026, 3, 20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        month_segments=(
            MonthSegment(date(2026, 3, 1), "4", WeeklyHours(Decimal(20))),
            MonthSegment(date(2026, 3, 11), "4", WeeklyHours(Decimal(40))),
        ),
    )
    assert balance._month_ratio(_context(request)) == Decimal("0.75")


def _window(matured: Decimal = Decimal(2), **changes: Any) -> ExtraMonthWindow:  # noqa: ANN401
    values: dict[str, Any] = {
        "kind": _13,
        "payment_year": 2026,
        "through": date(2026, 2, 28),
        "matured": matured,
    }
    return ExtraMonthWindow(**(values | changes))


def test_a_new_window_weighs_at_the_plan_ratio_times_the_leave_share() -> None:
    """3 ratei at a plan ratio of 0.5 and a leave share of 0.2: 0.3."""
    weighted = balance._weighted(
        None, Decimal(3), _context(_request()), (Decimal("0.2"), _HALF)
    )
    assert weighted == Decimal("0.3")


@pytest.mark.parametrize(
    ("matured", "expected"), [(Decimal(3), Decimal("1.5")), (Decimal(2), Decimal(1))]
)
def test_a_window_adds_the_new_ratei_at_the_ratio_of_the_month(
    matured: Decimal, expected: Decimal
) -> None:
    """Weight 1 of 2 ratei, half time: one more adds 0.5, none adds nothing."""
    before = _window(weighted=Decimal(1))
    context = _context(_request(**_half_time()))
    assert balance._weighted(before, matured, context, (Decimal(1), None)) == expected


def _leave_factor(
    leave: tuple[date, date],
    non_accruing: frozenset[date] = _NONE,
    ccnl: CCNL = _ANASTE,
    **changes: Any,  # noqa: ANN401
) -> Decimal:
    request = _request(ccnl, "4", 5, events=(MaternityLeaveEvent(*leave),), **changes)
    return balance._leave_factor(
        _context(request, ccnl),
        (_TREDICESIMA, 2026),
        date(2026, 5, 31),
        non_accruing,
    )


_MAY = (date(2026, 5, 1), date(2026, 5, 31))


def test_a_month_the_maternity_leave_alone_accrues_is_paid_at_the_share() -> None:
    """ANASTE art. 45 c. 23: May all on leave is worth 20% of a rateo."""
    assert _leave_factor(_MAY) == Decimal("0.2")


def test_a_hire_too_late_in_the_month_has_no_rateo_to_reduce() -> None:
    """Hired 20 May: 12 days, under the 15 of a rateo, so the factor is 1."""
    assert (
        _leave_factor(_MAY, employment_period=EmploymentPeriod(date(2026, 5, 20))) == 1
    )


def test_absences_that_suspend_the_month_leave_no_share_to_apply() -> None:
    """1-20 May suspended, 21-31 on leave: 11 days, no rateo, factor 1."""
    suspended = absence_days(date(2026, 5, 1), date(2026, 5, 20))
    leave = (date(2026, 5, 21), date(2026, 5, 31))
    assert _leave_factor(leave, suspended) == 1


def test_a_month_a_vertical_part_time_does_not_work_has_no_leave_share() -> None:
    """May not worked: no rateo, whatever the leave."""
    pattern = WorkPattern(months=frozenset(range(1, 13)) - {5})
    assert _leave_factor(_MAY, work_pattern=pattern) == 1


def _one_day_rule(ccnl: CCNL) -> CCNL:
    """Return ``ccnl`` with a rateo for a single day of the month.

    Returns:
        A copy of the contract with a one-day threshold.
    """
    parameters = ccnl.parameters
    assert parameters.accrual_rule is not None
    rule = parameters.accrual_rule.model_copy(update={"min_days": 1})
    update = {"parameters": parameters.model_copy(update={"accrual_rule": rule})}
    return ccnl.model_copy(update=update)


def test_a_hire_on_the_last_day_takes_the_share_under_the_ccnl_rule() -> None:
    """A clause counting one day: hired and on leave on 31 May pays 20%."""
    last = date(2026, 5, 31)
    factor = _leave_factor(
        (last, last),
        ccnl=_one_day_rule(_ANASTE),
        employment_period=EmploymentPeriod(last),
    )
    assert factor == Decimal("0.2")


def _month(
    previous: ExtraMonthWindow | None = None,
    ccnl: CCNL = _COMMERCIO,
    level: str = "4",
    category: WorkerCategory | None = None,
    **changes: Any,  # noqa: ANN401
) -> ExtraMonthWindow:
    request = _request(ccnl, level, **changes)
    windows = {} if previous is None else {(_13, 2026): previous}
    return balance.month_window(
        _context(request, ccnl, category),
        _TREDICESIMA,
        date(2026, 3, 31),
        windows,
    )


def _absent(day: date) -> AbsenceEvent:
    return AbsenceEvent(event_date=day, hours=Decimal(2), hourly_rate=Decimal(10))


def test_a_window_keeps_the_unknown_days_of_state_run_and_plan() -> None:
    """Metalmeccanico: 5 January recorded, 10 February run, 3 March plan."""
    window = _month(
        _window(unknown_days=(date(2026, 1, 5),)),
        _METAL,
        "C3",
        events=(_absent(date(2026, 2, 10)),),
        plan_accrual_days=_plan(unknown=frozenset({date(2026, 3, 3)})),
    )
    assert window.unknown_days == (
        date(2026, 1, 5),
        date(2026, 2, 10),
        date(2026, 3, 3),
    )


def test_two_hours_absent_are_not_unknown_under_a_clause_on_unpaid_days() -> None:
    """Commercio deducts unpaid days whole: two hours take no day off."""
    window = _month(events=(_absent(date(2026, 2, 10)),))
    assert window.unknown_days == ()


def test_the_months_not_worked_mature_no_rateo() -> None:
    """February off in a vertical part time: January and March."""
    pattern = WorkPattern(months=frozenset(range(1, 13)) - {2})
    assert _month(work_pattern=pattern).matured == 2


def test_the_clause_of_the_category_counts_the_ratei() -> None:
    """Lavanderie operai count 14 days: hired 18 March, 14 days, one rateo."""
    window = _month(
        ccnl=_LAVANDERIE,
        level="B1",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 3, 18)),
    )
    assert window.matured == 1


def test_a_new_window_takes_the_plan_hours_over_those_of_the_run() -> None:
    """Full time January to March by the plan, half time run: weight 3."""
    window = _month(
        plan_accrual_days=_plan((date(2026, 1, 1), Decimal(1))), **_half_time()
    )
    assert window.weighted == 3


def test_a_window_keeps_what_was_liquidated_and_advanced() -> None:
    """The paid ratei, their weight and the advance stay in the window."""
    advance = (Decimal(1), Decimal(100), Decimal(90))
    window = _month(
        _window(
            liquidated=Decimal(1),
            liquidated_weighted=_HALF,
            weighted=Decimal(2),
            advance=advance,
        )
    )
    assert window.liquidated == 1
    assert window.liquidated_weighted == _HALF
    assert window.advance == advance


def test_an_imported_window_counts_from_the_day_after_the_import() -> None:
    """Imported to 16 March: 17-31 March are 15 days, one more rateo."""
    imported = _window(through=date(2026, 3, 16), days_known=False)
    assert _month(imported).matured == 3


def test_a_window_with_an_advance_stays_until_the_year_end() -> None:
    """A March run keeps the advanced fourteenth to reconcile it later."""
    advance = (Decimal(6), Decimal(100), Decimal(90))
    window = _window(Decimal(6), kind=_14, advance=advance)
    state = PeriodState.zero()
    state = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    windows = balance.run_windows(_context(_request(opening_state=state)))
    assert windows is not None
    assert advance in [w.advance for w in windows]


_ADVANCE = ExtraMonthSchedule(_14, "quattordicesima", 6, 1)


def _after(
    windows: tuple[ExtraMonthWindow, ...],
    extras: tuple[ExtraMonthSchedule, ...] = (_TREDICESIMA, _ADVANCE),
) -> tuple[ExtraMonthWindow, ...]:
    """Pay the elettrico advance of June, half time, 6 ratei at scale 0.5.

    Returns:
        The windows left.
    """
    request = _request(
        _ELETTRICO,
        "B1",
        6,
        run=PayrollRun.fourteenth(2026, 6),
        plan_accrual_days=_plan(extras=extras),
        **_half_time(),
    )
    accrual = ExtraMonthAccrual(_14, _ADVANCE.accrual_window(2026), 6, scale=_HALF)
    context = _context(
        request,
        _ELETTRICO,
        payment=SimpleNamespace(run_id=PayrollRunId(2026, 6, RunKind.FOURTEENTH)),
        accrual=accrual,
        monthly_gross=Decimal(2000),
        tfr_pay=Decimal(1900),
    )
    return balance._after_payment(context, windows)


def test_an_advance_without_a_window_opens_one_with_the_amounts_paid() -> None:
    """6 ratei at scale 0.5 and half time: 1.5 weighted twelfths paid."""
    (window,) = _after(())
    assert (window.matured, window.weighted) == (Decimal(0), Decimal(0))
    assert window.advance == (Decimal("1.5"), Decimal(2000), Decimal(1900))


def test_an_advance_keeps_the_other_windows_in_payment_order() -> None:
    """The quattordicesima of the year sorts before its tredicesima."""
    windows = _after((_window(),))
    assert [w.kind for w in windows] == [_14, _13]


def test_a_calendar_without_the_fourteenth_leaves_the_windows() -> None:
    """Nothing to record when the plan grants no quattordicesima."""
    assert _after((_window(),), (_TREDICESIMA,)) == (_window(),)


def test_a_late_hire_moves_the_advance_out_of_june() -> None:
    """Elettrico: hired 15 July, the fourteenth is paid with the year."""
    request = _request(
        _ELETTRICO,
        "B1",
        7,
        employment_period=EmploymentPeriod(date(2026, 7, 15)),
    )
    extras = balance.calendar_extras(_context(request, _ELETTRICO), 2026)
    assert [e.payment_month for e in extras if e.kind is _14] == [12]
