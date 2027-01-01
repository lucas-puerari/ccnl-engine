"""The days without pay of a plan, with the hours of the worker in each run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentChange, WeeklyHours
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.year.competence.run.accrual.rules import plan_unpaid_days
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)

_COMMERCIO = load_ccnl("commercio-confcommercio")
_RUNS = [PayrollRun.regular(2026, month) for month in (2, 3, 4)]
_HALF_TIME = EmploymentChange(date(2026, 3, 1), weekly_hours=WeeklyHours(Decimal(20)))


def _absent(first: date, last: date, hours: int) -> AbsenceEvent:
    return AbsenceEvent(first, Decimal(hours), end_date=last, hourly_rate=Decimal(10))


#: A week of five days of eight hours, and one of five days of four.
_FEBRUARY = _absent(date(2026, 2, 9), date(2026, 2, 13), 40)
_APRIL = _absent(date(2026, 4, 13), date(2026, 4, 17), 20)


def _week(first: date) -> set[date]:
    return {first + timedelta(days=n) for n in range(5)}


def test_each_absence_is_read_on_the_hours_of_its_run() -> None:
    """Twenty hours are a whole week at half time, from March."""
    plan = year(
        commercio_l4(),
        periods={
            2: replace(RESIDENT_ALGHERO, events=(_FEBRUARY,)),
            4: replace(RESIDENT_ALGHERO, events=(_APRIL,)),
        },
        changes=(_HALF_TIME,),
    )

    unpaid, unknown = plan_unpaid_days(plan, _RUNS, _COMMERCIO)

    assert unpaid == _week(date(2026, 2, 9)) | _week(date(2026, 4, 13))
    assert unknown == frozenset()


def test_the_same_hours_at_full_time_are_half_a_week() -> None:
    """The days absent whole are not known: they are asked."""
    plan = year(
        commercio_l4(),
        periods={4: replace(RESIDENT_ALGHERO, events=(_APRIL,))},
    )

    unpaid, unknown = plan_unpaid_days(plan, _RUNS, _COMMERCIO)

    assert unpaid == frozenset()
    assert unknown == _week(date(2026, 4, 13))


def test_unknown_days_are_kept_across_runs() -> None:
    """Both partial weeks have unknown whole absent days."""
    february = _absent(date(2026, 2, 9), date(2026, 2, 13), 20)
    plan = year(
        commercio_l4(),
        periods={
            2: replace(RESIDENT_ALGHERO, events=(february,)),
            4: replace(RESIDENT_ALGHERO, events=(_APRIL,)),
        },
    )
    expected = _week(date(2026, 2, 9)) | _week(date(2026, 4, 13))

    unpaid, unknown = plan_unpaid_days(plan, _RUNS, _COMMERCIO)

    assert unpaid == frozenset()
    assert unknown == expected


def test_named_suspending_leave_is_not_unknown() -> None:
    """The contract supplies the suspension of drug rehabilitation leave."""
    leave = AbsenceEvent(
        date(2026, 6, 1),
        Decimal(8),
        end_date=date(2026, 6, 5),
        reason="drug_rehabilitation",
    )
    plan = year(commercio_l4(), periods={6: replace(RESIDENT_ALGHERO, events=(leave,))})

    unpaid, unknown = plan_unpaid_days(
        plan, [PayrollRun.regular(2026, 6)], load_ccnl("autoscuole-unasca")
    )

    assert unpaid == frozenset()
    assert unknown == frozenset()


def test_thirteenth_uses_terms_on_payment_date() -> None:
    """A thirteenth paid before an hours change sees the earlier full-time week."""
    run = PayrollRun.thirteenth(2026, 12)
    absence = _absent(date(2026, 12, 14), date(2026, 12, 18), 20)
    plan = replace(
        year(
            commercio_l4(),
            changes=(
                EmploymentChange(
                    date(2026, 12, 20), weekly_hours=WeeklyHours(Decimal(20))
                ),
            ),
            payment_dates={run.run_id: date(2026, 12, 18)},
        ),
        periods={run.run_id: replace(RESIDENT_ALGHERO, events=(absence,))},
    )
    expected = _week(date(2026, 12, 14))

    unpaid, unknown = plan_unpaid_days(plan, [run], _COMMERCIO)

    assert unpaid == frozenset()
    assert unknown == expected


def test_without_a_contract_the_suspension_is_asked() -> None:
    """No clause to read: the days of the absence are unknown."""
    plan = year(
        commercio_l4(),
        periods={4: replace(RESIDENT_ALGHERO, events=(_APRIL,))},
    )

    unpaid, unknown = plan_unpaid_days(plan, _RUNS, None)

    assert unpaid == frozenset()
    assert unknown == _week(date(2026, 4, 13))
