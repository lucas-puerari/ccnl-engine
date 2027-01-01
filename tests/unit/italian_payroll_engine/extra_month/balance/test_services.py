"""Extra-month windows: accrual, weighting, and payment across runs."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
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
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_ENGINE = PayrollEngine.bundled()
_13, _14 = ExtraMonthKind.THIRTEENTH, ExtraMonthKind.FOURTEENTH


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


_COMMERCIO = load_ccnl("commercio-confcommercio")
_METAL = load_ccnl("metalmeccanico-federmeccanica")
_LAVANDERIE = load_ccnl("lavanderie-industriali-assosistema")
_ANASTE = load_ccnl("istituzioni-servizi-socio-assistenziali-anaste")
_ELETTRICO = load_ccnl("elettrico-elettricita-futura")
_TURISMO = load_ccnl("turismo-federalberghi")
_ZERO, _HALF = Decimal(0), Decimal("0.5")
_TREDICESIMA = ExtraMonthSchedule(_13, "tredicesima", 12)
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


def _context(request: PeriodCalculationRequest, ccnl: CCNL = _COMMERCIO) -> RunContext:
    """Build a real run context, with optional test-specific agreement clauses.

    Returns:
        The run context without calculating a payslip.
    """
    context = build_context(request, bundled_repository(), bundled_policies())
    return replace(context, contract=replace(context.contract, ccnl=ccnl))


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


@pytest.mark.parametrize(
    ("hours", "full", "expected"),
    [(20, 40, _HALF), (None, 40, Decimal(1)), (20, None, Decimal(1))],
    ids=["part_time", "unspecified_hours", "unspecified_full_time"],
)
def test_a_month_accrues_at_its_hours_or_full_time_by_default(
    hours: int | None, full: int | None, expected: Decimal
) -> None:
    """20 of 40 hours is half time; without either number there is no scaling."""
    request = _request(
        weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=None if full is None else WeeklyHours(Decimal(full)),
    )
    assert balance._month_ratio(_context(request)) == expected


@pytest.mark.parametrize(
    ("employment", "expected"),
    [
        (EmploymentPeriod(date(2020, 1, 1), date(2026, 3, 20)), Decimal("0.75")),
        (None, Decimal(26) / 31),
    ],
    ids=["ends_mid_month", "no_dates"],
)
def test_a_split_month_counts_only_the_employed_days(
    employment: EmploymentPeriod | None, expected: Decimal
) -> None:
    """Ten half-time days plus ten or twenty-one full-time days, over 20 or 31."""
    request = _request(
        employment_period=employment,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        month_segments=(
            MonthSegment(date(2026, 3, 1), "4", WeeklyHours(Decimal(20))),
            MonthSegment(date(2026, 3, 11), "4", WeeklyHours(Decimal(40))),
        ),
    )
    assert balance._month_ratio(_context(request)) == expected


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
    ("matured", "leave", "expected"),
    [
        (Decimal(3), Decimal(1), Decimal("1.5")),
        (Decimal(2), Decimal(1), Decimal(1)),
        (Decimal(3), Decimal("0.2"), Decimal("1.1")),
    ],
)
def test_a_window_adds_the_new_ratei_at_the_ratio_of_the_month(
    matured: Decimal, leave: Decimal, expected: Decimal
) -> None:
    """One more rateo adds 0.5 at half time, or 0.1 with the 20% leave share."""
    before = _window(weighted=Decimal(1))
    context = _context(_request(**_half_time()))
    assert balance._weighted(before, matured, context, (leave, None)) == expected


def test_a_recount_caps_the_weight_after_reserving_unweighted_ratei() -> None:
    """If a recount leaves one rateo and its weight is unknown, the weight is zero."""
    before = _window(weighted=Decimal(1), unweighted=Decimal(1))
    assert (
        balance._weighted(before, Decimal(1), _context(_request()), (Decimal(1), None))
        == 0
    )


def _leave_factor(
    leave: tuple[date, date],
    non_accruing: frozenset[date] = _NONE,
    ccnl: CCNL = _ANASTE,
    run_month: int = 5,
    **changes: Any,  # noqa: ANN401
) -> Decimal:
    request = _request(
        ccnl, "4", run_month, events=(MaternityLeaveEvent(*leave),), **changes
    )
    return balance._leave_factor(
        _context(request, ccnl),
        (_TREDICESIMA, 2026),
        date(2026, 5, 31),
        non_accruing,
    )


_MAY = (date(2026, 5, 1), date(2026, 5, 31))


@pytest.mark.parametrize(
    ("leave", "suspended", "employment"),
    [
        (_MAY, _NONE, _EMPLOYED),
        (
            (date(2026, 5, 1), date(2026, 5, 15)),
            absence_days(date(2026, 5, 16), _MAY[1]),
            None,
        ),
    ],
    ids=["whole_month", "exactly_fifteen_days_without_hire_date"],
)
def test_a_month_the_maternity_leave_alone_accrues_is_paid_at_the_share(
    leave: tuple[date, date],
    suspended: frozenset[date],
    employment: EmploymentPeriod | None,
) -> None:
    """ANASTE art. 45 c. 23: 20%, also when May 1 is needed to reach 15 days."""
    assert _leave_factor(leave, suspended, employment_period=employment) == Decimal(
        "0.2"
    )


@pytest.mark.parametrize("hire", [date(2026, 5, 20), date(2026, 6, 1)])
def test_a_hire_too_late_to_accrue_in_may_has_no_rateo_to_reduce(hire: date) -> None:
    """Twelve or zero employed days in May leave no rateo to reduce."""
    leave = (hire, date(2026, 6, 15))
    assert (
        _leave_factor(
            leave, run_month=hire.month, employment_period=EmploymentPeriod(hire)
        )
        == 1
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


def _one_day_rule(ccnl: CCNL, category: WorkerCategory | None = None) -> CCNL:
    """Return ``ccnl`` with a rateo for a single day of the month.

    Returns:
        A copy of the contract with a one-day threshold.
    """
    parameters = ccnl.parameters
    assert parameters.accrual_rule is not None
    rule = parameters.accrual_rule.model_copy(update={"min_days": 1})
    clause = (
        {"accrual_rule": rule}
        if category is None
        else {"accrual_rule_by_category": {category: rule}}
    )
    update = {"parameters": parameters.model_copy(update=clause)}
    return ccnl.model_copy(update=update)


@pytest.mark.parametrize("category", [None, WorkerCategory.OPERAIO])
def test_a_hire_on_the_last_day_takes_the_share_under_the_ccnl_rule(
    category: WorkerCategory | None,
) -> None:
    """A one-day clause, general or category-specific, gives 20% on 31 May."""
    last = date(2026, 5, 31)
    factor = _leave_factor(
        (last, last),
        ccnl=_one_day_rule(_ANASTE, category),
        category=category,
        employment_period=EmploymentPeriod(last),
    )
    assert factor == Decimal("0.2")


def _month(
    previous: ExtraMonthWindow | None = None,
    ccnl: CCNL = _COMMERCIO,
    level: str = "4",
    category: WorkerCategory | None = None,
    extra: ExtraMonthSchedule = _TREDICESIMA,
    **changes: Any,  # noqa: ANN401
) -> ExtraMonthWindow:
    request = _request(ccnl, level, category=category, **changes)
    windows = {} if previous is None else {(extra.kind, 2026): previous}
    return balance.month_window(
        _context(request, ccnl),
        extra,
        date(2026, 3, 31),
        windows,
    )


def _absent(day: date) -> AbsenceEvent:
    return AbsenceEvent(event_date=day, hours=Decimal(2), hourly_rate=Decimal(10))


def test_a_window_keeps_the_unknown_days_of_state_run_and_plan() -> None:
    """Metalmeccanico: 5 January recorded, 3 March plan, 10 March run."""
    window = _month(
        _window(unknown_days=(date(2026, 1, 5),)),
        _METAL,
        "C3",
        events=(_absent(date(2026, 3, 10)),),
        plan_accrual_days=_plan(unknown=frozenset({date(2026, 3, 3)})),
    )
    assert window.unknown_days == (
        date(2026, 1, 5),
        date(2026, 3, 3),
        date(2026, 3, 10),
    )


def test_two_hours_absent_are_not_unknown_under_a_clause_on_unpaid_days() -> None:
    """Commercio deducts unpaid days whole: two hours take no day off."""
    window = _month(events=(_absent(date(2026, 3, 10)),))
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


def test_a_new_window_uses_the_category_rule_for_its_plan_weight() -> None:
    """Lavanderie operai: 14 days in January at half time and February at full."""
    started = date(2026, 1, 18)
    window = _month(
        ccnl=_LAVANDERIE,
        level="B1",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(started),
        plan_accrual_days=_plan((started, _HALF), (date(2026, 2, 1), Decimal(1))),
        work_pattern=WorkPattern(months=frozenset({1, 2})),
    )
    assert window.weighted == Decimal("1.5")


def test_a_new_window_takes_the_plan_hours_over_those_of_the_run() -> None:
    """January to March are full time in the plan; half time starts in April."""
    window = _month(
        plan_accrual_days=_plan(
            (date(2026, 1, 1), Decimal(1)), (date(2026, 4, 1), _HALF)
        ),
        **_half_time(),
    )
    assert window.weighted == 3


@pytest.mark.parametrize(
    ("plan", "employment"),
    [
        (_plan(), None),
        (_plan(*_HOURS), None),
        (_plan(), _EMPLOYED),
        (_plan(*_HOURS), EmploymentPeriod(date(2026, 3, 25))),
    ],
    ids=["neither", "no_dates", "no_hours", "no_rateo"],
)
def test_a_plan_without_enough_information_or_ratei_has_no_opening_ratio(
    plan: PlanAccrualDays, employment: EmploymentPeriod | None
) -> None:
    """Missing dates, missing hours or seven days of service yield no ratio."""
    context = _context(_request(plan_accrual_days=plan, employment_period=employment))
    assert (
        balance._first_ratio(context, (_TREDICESIMA, 2026), date(2026, 3, 31)) is None
    )


def test_a_new_window_weighs_the_rateo_that_only_maternity_preserves() -> None:
    """March: two suspended days, 14 other days and 15 on leave give a 20% rateo."""
    window = _month(
        ccnl=_ANASTE,
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
        events=(MaternityLeaveEvent(date(2026, 3, 17), date(2026, 3, 31)),),
        plan_accrual_days=_plan(
            non_accruing=frozenset({date(2026, 3, 1), date(2026, 3, 2)})
        ),
    )
    assert window.weighted == Decimal("0.2")


def test_a_window_combines_state_run_and_plan_suspended_days_inclusively() -> None:
    """A January holiday in state, one unpaid Monday and the last day in the plan."""
    start, unpaid, end = date(2026, 1, 1), date(2026, 3, 30), date(2026, 3, 31)
    window = _month(
        _window(non_accruing_days=(start,)),
        events=(replace(_absent(unpaid), hours=Decimal(8)),),
        plan_accrual_days=_plan(non_accruing=frozenset({end})),
        full_time_week_days=5,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    assert window.non_accruing_days == (start, unpaid, end)
    assert window.days_known is True


def test_kind_specific_suspensions_are_carried_forward_and_deducted() -> None:
    """Turismo: February suspends the 14th only; March suspends both extras."""
    february = absence_days(date(2026, 2, 1), date(2026, 2, 28))
    march = absence_days(date(2026, 3, 1), date(2026, 3, 31))
    window = _month(
        _window(Decimal(1), kind=_14, kind_non_accruing_days=tuple(sorted(february))),
        ccnl=_TURISMO,
        extra=ExtraMonthSchedule(_14, "quattordicesima", 6, 7),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        plan_accrual_days=_plan(non_accruing=march),
    )
    assert window.kind_non_accruing_days == tuple(sorted(february))
    assert window.matured == 1  # Only January.


def test_a_window_includes_a_hire_on_the_last_day_under_a_one_day_clause() -> None:
    """Only 31 March counts, but the stated threshold is one day."""
    window = _month(
        ccnl=_one_day_rule(_COMMERCIO),
        employment_period=EmploymentPeriod(date(2026, 3, 31)),
    )
    assert window.matured == 1


def test_a_window_without_a_hire_date_counts_from_the_nominal_start() -> None:
    """A calendar-year window counts January, February and March."""
    assert _month(employment_period=None).matured == 3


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


@pytest.mark.parametrize(("through_day", "expected"), [(16, 3), (17, 2), (31, 2)])
def test_an_imported_window_counts_from_the_day_after_the_import(
    through_day: int, expected: int
) -> None:
    """15 remaining days add one rateo; 14 or zero days leave the imported two."""
    imported = _window(through=date(2026, 3, through_day), days_known=False)
    result = _month(imported)
    assert result.matured == expected
    assert result.days_known is False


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
        individual_elements=(
            IndividualElement("supplement", Decimal(100), tfr_relevant=False),
        ),
        **_half_time(),
    )
    accrual = ExtraMonthAccrual(_14, _ADVANCE.accrual_window(2026), 6, scale=_HALF)
    context = _context(replace(request, extra_month_accrual=accrual), _ELETTRICO)
    (allowance,) = (a for a, _ in context.chain.allowances if a.individual)
    chain = replace(
        context.chain,
        base=Decimal(1900),
        seniority=_ZERO,
        allowances=((allowance, Decimal(100)),),
    )
    return balance._after_payment(replace(context, chain=chain), windows)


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


@pytest.mark.parametrize(
    ("ccnl", "level"),
    [(_COMMERCIO, "4"), (_METAL, "C3")],
    ids=["no_advance_clause", "no_contractual_fourteenth"],
)
def test_a_fourteenth_without_a_contractual_advance_closes_its_window(
    ccnl: CCNL, level: str
) -> None:
    """A stated fourteenth can be paid early without triggering the CCNL true-up."""
    request = _request(
        ccnl,
        level,
        6,
        run=PayrollRun.fourteenth(2026, 6),
        plan_accrual_days=_plan(extras=(_ADVANCE,)),
        extra_month_accrual=ExtraMonthAccrual(_14, _ADVANCE.accrual_window(2026), 6),
    )
    assert balance._after_payment(_context(request, ccnl), (_window(kind=_14),)) == ()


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
