"""The rateo an extra-month run computed on its own counts.

Commercio level 4, the tredicesima of December 2026 counted by the run from
its employment period and the window its opening state records: the
months hired, the days the state records as accruing nothing or of unknown
effect, the ratei already paid, and the hours each rateo matured at.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError, OutOfScopeError
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import run_accrual, run_fraction
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_COMMERCIO = load_ccnl("commercio-confcommercio")
_DECEMBER = date(2026, 12, 1)
_AUGUST = tuple(date(2026, 8, 1) + timedelta(days=d) for d in range(31))


def _request(
    *,
    hired: date = date(2026, 1, 1),
    window: ExtraMonthWindow | None = None,
    hours: tuple[int | None, int | None] = (None, None),
    ccnl_id: str = "commercio-confcommercio",
    level: str = "4",
    run: PayrollRun | None = None,
) -> PeriodCalculationRequest:
    state = PeriodState.zero()
    if window is not None:
        state = replace(
            state, accrual=replace(state.accrual, extra_month_windows=(window,))
        )
    weekly, full = hours
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 15),
        ccnl_id=ccnl_id,
        level_code=level,
        seniority=new_hire(),
        contract_type=Permanent(),
        run=run or PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(hired, None),
        opening_state=state,
        weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=None if full is None else WeeklyHours(Decimal(full)),
    )


def _window(**fields: object) -> ExtraMonthWindow:
    values: dict[str, object] = {
        "kind": ExtraMonthKind.THIRTEENTH,
        "payment_year": 2026,
        "through": date(2026, 11, 30),
        "matured": Decimal(11),
    }
    values.update(fields)
    return ExtraMonthWindow(**values)  # type: ignore[arg-type]


def test_an_extra_month_the_ccnl_lacks_is_refused_with_its_reason() -> None:
    """Federmeccanica has no quattordicesima: the error says how to pay one."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    request = _request(
        ccnl_id="metalmeccanico-federmeccanica",
        level="C3",
        run=PayrollRun.fourteenth(2026, 6),
    )
    with pytest.raises(InvalidInputError) as raised:
        run_accrual(request, ccnl, date(2026, 6, 1))
    assert str(raised.value).startswith(
        "the CCNL metalmeccanico-federmeccanica grants no fourteenth in 2026: "
        "an extra month of an individual or company agreement is paid by a "
        "plan with a CalendarOverride (more_favourable_treatment) or with "
        "the extra_month_accrual of the request"
    )
    assert (raised.value.field, raised.value.feature) == ("run", "extra_month")


def test_the_months_count_from_the_hire() -> None:
    """Hired on 1 July: six ratei of twelve."""
    accrual = run_accrual(_request(hired=date(2026, 7, 1)), _COMMERCIO, _DECEMBER)
    assert accrual is not None
    assert (accrual.accrued, accrual.window.end.year) == (Decimal(6), 2026)


def test_the_days_the_state_records_accrue_nothing() -> None:
    """August recorded as accruing nothing: eleven ratei."""
    window = _window(non_accruing_days=_AUGUST)
    accrual = run_accrual(_request(window=window), _COMMERCIO, _DECEMBER)
    assert accrual is not None
    assert accrual.accrued == 11
    assert not accrual.undetermined


def test_the_days_that_accrue_nothing_of_this_extra_month_alone() -> None:
    """August outside the tredicesima alone: eleven ratei of it."""
    window = _window(kind_non_accruing_days=_AUGUST)
    accrual = run_accrual(_request(window=window), _COMMERCIO, _DECEMBER)
    assert accrual is not None
    assert accrual.accrued == 11


def test_the_days_of_the_other_extra_month_take_nothing_off() -> None:
    """August outside the quattordicesima alone: twelve ratei of the tredicesima."""
    window = _window(kind=ExtraMonthKind.FOURTEENTH, kind_non_accruing_days=_AUGUST)
    accrual = run_accrual(_request(window=window), _COMMERCIO, _DECEMBER)
    assert accrual is not None
    assert accrual.accrued == 12


def test_the_months_the_worker_does_not_work_accrue_nothing() -> None:
    """A yearly part time from January to September: nine ratei."""
    pattern = WorkPattern(months=frozenset(range(1, 10)))
    request = replace(_request(), work_pattern=pattern)
    accrual = run_accrual(request, _COMMERCIO, _DECEMBER)
    assert accrual is not None
    assert accrual.accrued == 9


def test_a_quattordicesima_of_july_is_refused_on_the_run() -> None:
    """Commercio counts it from 1 July to 30 June: the error names the June run."""
    request = _request(run=PayrollRun.fourteenth(2026, 7))
    with pytest.raises(InvalidInputError) as raised:
        run_accrual(request, _COMMERCIO, date(2026, 7, 1))
    assert "its run is PayrollRun.fourteenth(2026, 6)" in str(raised.value)
    assert (raised.value.field, raised.value.feature) == ("run", "extra_month")


def test_the_days_of_unknown_effect_leave_the_rateo_undetermined() -> None:
    """August of unknown suspension: twelve ratei, said to be undetermined."""
    window = _window(unknown_days=_AUGUST)
    accrual = run_accrual(_request(window=window), _COMMERCIO, _DECEMBER)
    assert accrual is not None
    assert accrual.accrued == 12
    assert accrual.undetermined


def test_the_ratei_already_paid_are_taken_out() -> None:
    """Two ratei liquidated before: ten left of twelve."""
    window = _window(liquidated=Decimal(2))
    accrual = run_accrual(_request(window=window), _COMMERCIO, _DECEMBER)
    assert accrual is not None
    assert accrual.accrued == 10


@pytest.mark.parametrize(
    ("hours", "scale"),
    [
        # 9 hours-weighted ratei of 12, paid at half time: 9 / 6.
        ((20, 40), Decimal("1.5")),
        # No full-time hours stated: the run's ratio is one.
        ((20, None), Decimal("0.75")),
        ((None, 40), Decimal("0.75")),
    ],
)
def test_each_rateo_is_paid_at_the_hours_it_matured(
    hours: tuple[int | None, int | None], scale: Decimal
) -> None:
    """The weight the state records over the ratei times the run's ratio."""
    window = _window(matured=Decimal(12), weighted=Decimal(9))
    accrual = run_accrual(_request(window=window, hours=hours), _COMMERCIO, _DECEMBER)
    assert accrual is not None
    assert accrual.scale == scale


def test_a_home_worker_has_no_separate_thirteenth() -> None:
    """The home-work pay already includes the thirteenth; no second payment."""
    ccnl = load_ccnl("comunicazione-artigianato-confartigianato")
    request = replace(
        _request(ccnl_id=ccnl.meta.ccnl_id, level=ccnl.levels[0].code),
        roles=frozenset({"lavorante_a_domicilio"}),
    )
    with pytest.raises(OutOfScopeError) as error:
        run_accrual(request, ccnl, _DECEMBER)
    assert (error.value.reason, error.value.feature, error.value.ruleset) == (
        "extra_month_in_percentage",
        "base_salary",
        ccnl.meta.ccnl_id,
    )


def test_a_run_that_pays_no_extra_month_pays_its_whole_month() -> None:
    """A regular run: no rateo, a fraction of one."""
    request = _request(run=PayrollRun.regular(2026, 12))
    assert run_accrual(request, _COMMERCIO, _DECEMBER) is None
    assert run_fraction(None) == 1
