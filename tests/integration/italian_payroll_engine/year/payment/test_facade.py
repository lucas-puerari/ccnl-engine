"""The payments of a year plan and its next run, from the engine's facade.

Commercio level 4, 2026: the quattordicesima is paid on 1 July and the
tredicesima on 24 December, not on the plan's payment day.  The next
period computed from a state is the run the whole year computes there.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import localcontext
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
    CurrentYearTaxFacts,
    PaymentId,
    WorkCalendar,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ENGINE = PayrollEngine.bundled()


def _ids(payments: tuple[PaymentId, ...]) -> list[str]:
    return [f"{p.run_id}@{p.payment_date}" for p in payments]


def test_the_extra_months_are_paid_on_their_contractual_days() -> None:
    """1 July and 24 December, in payment order, as the year computes them."""
    plan = year(commercio_l4())
    payments = _ENGINE.plan_payments(plan)

    assert "2026-06-fourteenth@2026-07-01" in _ids(payments)
    assert _ids(payments)[-2:] == [
        "2026-12-thirteenth@2026-12-24",
        "2026-12-regular@2026-12-28",
    ]
    computed = _ENGINE.calculate_competence_year(plan).period_results
    assert [r.payment_date for r in computed] == [p.payment_date for p in payments]


def test_a_date_the_plan_names_and_an_alternative_calendar() -> None:
    """March paid on 5 April, the 14th on the day of the July salary or in July.

    Commercio accrues it to 30 June: only its day moves.  Alimentari PMI names
    no accrual period, and the override moves the run.
    """
    dates = {
        "2026-03-regular": date(2026, 4, 5),
        "2026-06-fourteenth": date(2026, 7, 28),
    }
    dated = _ids(_ENGINE.plan_payments(year(commercio_l4(), payment_dates=dates)))
    assert {"2026-03-regular@2026-04-05", "2026-06-fourteenth@2026-07-28"} <= set(dated)
    override = CalendarOverride(
        calendar=WorkCalendar.from_additional_months(
            2026, 14, fourteenth_payment_month=7
        ),
        reason=CalendarOverrideReason.PAYMENT_MONTH,
        note="quattordicesima paid with the July salary",
    )
    worker = replace(commercio_l4(), ccnl_id="alimentari-pmi-unionalimentari")
    moved = replace(year(worker), calendar_override=override)
    ids = _ids(_ENGINE.plan_payments(moved))
    assert any(i.startswith("2026-07-fourteenth@") for i in ids)
    assert not any(i.startswith("2026-06-fourteenth@") for i in ids)


@pytest.mark.parametrize(
    "dates",
    [{}, {"2026-12-regular": date(2027, 1, 13)}],
    ids=["paid-in-the-year", "december-paid-in-january"],
)
def test_the_next_period_is_the_run_the_year_computes(dates: dict[str, date]) -> None:
    """Run after run from each closing state: the same payments and states.

    December paid on 13 January opens the tax year 2027 within the plan.
    """
    plan = year(commercio_l4(), payment_dates=dates)
    whole = _ENGINE.calculate_competence_year(plan).period_results
    state = None
    for expected in whole:
        result = _ENGINE.calculate_next_period(plan, state)
        assert result.run == expected.run
        assert result.payment_date == expected.payment_date
        assert (result.period_gross, result.period_net) == (
            expected.period_gross,
            expected.period_net,
        )
        assert result.closing_state == expected.closing_state
        state = result.closing_state

    with pytest.raises(InvalidInputError, match="closed every run"):
        _ENGINE.calculate_next_period(plan, state)


def test_the_plan_opening_state_is_the_default() -> None:
    """``None`` opens on the plan's state; a state of another type is refused."""
    plan = year(commercio_l4())
    may = _ENGINE.calculate_competence_year(plan).period_results[4].closing_state
    resumed = replace(plan, opening_state=may)
    assert _ENGINE.calculate_next_period(resumed).run == (
        _ENGINE.calculate_next_period(plan, may).run
    )
    with pytest.raises(InvalidInputError, match="state"):
        _ENGINE.calculate_next_period(plan, "may")  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError, match="plan"):
        _ENGINE.plan_payments("2026")  # type: ignore[arg-type]


def test_the_next_period_crosses_into_the_next_year() -> None:
    """January 2027 from December 2026's state, as the 2027 year computes it."""
    first = year(commercio_l4())
    second = replace(
        first,
        year=2027,
        current_year=CurrentYearTaxFacts.employment_only(2027, HIRED),
    )
    state = _ENGINE.calculate_competence_year(first).next_opening_state
    january = _ENGINE.calculate_next_period(second, state)
    expected = _ENGINE.calculate_competence_year(
        replace(second, opening_state=state)
    ).period_results[0]
    assert january.run == expected.run
    assert january.payment_date == date(2027, 1, 28)
    assert (january.period_net, january.closing_state) == (
        expected.period_net,
        expected.closing_state,
    )


def test_the_calendar_refuses_what_the_calculation_refuses() -> None:
    """January paid on 7 March closes January after February: both refuse it."""
    plan = replace(year(commercio_l4()), payment_dates={1: date(2026, 3, 7)})

    with pytest.raises(InvalidInputError, match="competence order") as calendar:
        _ENGINE.plan_payments(plan)
    with pytest.raises(InvalidInputError, match="competence order") as calculation:
        _ENGINE.calculate_competence_year(plan)
    assert calendar.value.field == calculation.value.field


def test_the_remaining_payments_follow_the_state() -> None:
    """The calendar keeps every run; the remaining ones shrink as runs close."""
    plan = year(commercio_l4())
    calendar = _ENGINE.plan_payments(plan)
    computed = _ENGINE.calculate_competence_year(plan).period_results
    may, last = computed[4].closing_state, computed[-1].closing_state

    assert _ENGINE.remaining_payments(plan) == calendar
    assert _ENGINE.remaining_payments(plan, may) == calendar[5:]
    assert _ENGINE.remaining_payments(plan, last) == ()
    assert _ENGINE.plan_payments(replace(plan, opening_state=last)) == calendar


def test_the_calendar_is_in_calculation_order() -> None:
    """Runs paid on the same day keep the order the year computes them in."""
    plan = year(commercio_l4())
    computed = [
        str(r.run.run_id)
        for r in _ENGINE.calculate_competence_year(plan).period_results
        if r.run is not None
    ]

    assert [str(p.run_id) for p in _ENGINE.plan_payments(plan)] == computed


_PLAN = year(commercio_l4())


def _run(result: PeriodResult) -> str:
    assert result.run is not None
    return str(result.run.run_id)


def test_the_next_period_is_the_first_run_of_the_year() -> None:
    """The result carries the engine's mode and bundle as the year does."""
    engine = PayrollEngine.bundled(mode=EngineMode.OPERATIONAL)
    whole = engine.calculate_competence_year(_PLAN).period_results[0]

    first = engine.calculate_next_period(_PLAN)

    assert _run(first) == "2026-01-regular"
    assert first == whole


def test_only_the_next_run_is_computed() -> None:
    """A February event the year refuses does not stop the January run."""
    plan = _PLAN.with_events(2, NoticeIndemnityEvent(date(2026, 2, 14)))
    with pytest.raises(InvalidInputError):
        _ENGINE.calculate_competence_year(plan)

    assert _run(_ENGINE.calculate_next_period(plan)) == "2026-01-regular"


def test_the_state_given_or_else_the_plan_state_opens_the_run() -> None:
    """After January comes February, whichever of the two states says so."""
    january = _ENGINE.calculate_next_period(_PLAN).closing_state

    given = _ENGINE.calculate_next_period(_PLAN, january)
    planned = _ENGINE.calculate_next_period(replace(_PLAN, opening_state=january))

    assert _run(given) == _run(planned) == "2026-02-regular"


def test_the_next_period_does_not_depend_on_the_callers_decimals() -> None:
    """A caller working with three digits reads the same run."""
    expected = _ENGINE.calculate_next_period(_PLAN)

    with localcontext(prec=3):
        result = _ENGINE.calculate_next_period(_PLAN)

    assert result == expected


def test_remaining_payments_leave_out_the_runs_the_state_closed() -> None:
    """Without a state every run is left; after January, February is first."""
    january = _ENGINE.calculate_next_period(_PLAN).closing_state

    every = _ENGINE.remaining_payments(_PLAN)
    left = _ENGINE.remaining_payments(_PLAN, january)

    assert str(every[0].run_id) == "2026-01-regular"
    assert left == every[1:]


def test_a_state_that_closed_every_run_has_no_next_period() -> None:
    """The refusal names the state and the year of the plan."""
    closed = _ENGINE.calculate_competence_year(_PLAN).period_results[-1]

    with pytest.raises(InvalidInputError) as refused:
        _ENGINE.calculate_next_period(_PLAN, closed.closing_state)

    assert str(refused.value) == "the state has closed every run of the plan of 2026"
    assert refused.value.field == "state"
    assert refused.value.feature == "competence_year"
