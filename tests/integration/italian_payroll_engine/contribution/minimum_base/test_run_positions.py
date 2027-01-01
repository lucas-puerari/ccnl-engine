"""Month positions in the INPS minimum of March and February 2026 runs.

D.L. 463/1983 art. 7 c. 1 and INPS circ. 6/2026 par. 1: a full
26-day month has a 1,511.38 minimum; insured days and days paid by the
piece have different rules. D.Lgs. 151/2001 art. 25 credits figurative
contributions for the days of a fully insured month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.events import (
    BonusEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.portieri_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_D = Decimal


def _inps(result: PeriodResult) -> dict[str, object]:
    """Return all the inputs of the employee INPS decision.

    Returns:
        The inputs of the decision, including its whole minimum assessment.
    """
    (decision,) = (d for d in result.decisions if d.capability == "inps_employee")
    return dict(decision.inputs)


def _commercio(*events: WorkEvent, run: PayrollRun | None = None) -> PeriodResult:
    """Return a March level VII run, below the 26-day statutory minimum.

    Returns:
        The complete period result of the run.
    """
    return commercio_run(
        *events, level_code="7", category=WorkerCategory.OPERAIO, run=run
    )


def test_first_day_of_month_is_not_a_figuratively_covered_day() -> None:
    """Leave starting 2 March leaves 1 March outside art. 35 D.Lgs. 151/2001.

    The month's bound remains 26 x 58.13 = 1,511.38; starting 1 March
    instead covers every day and makes the bound the actual zero employer pay.
    """
    taken = ParentalLeaveTaken(0, 0, 0)
    born = date(2026, 1, 15)
    partial = _commercio(
        ParentalLeaveEvent(date(2026, 3, 2), date(2026, 3, 31), born, taken)
    )
    full = _commercio(
        ParentalLeaveEvent(date(2026, 3, 1), date(2026, 3, 31), born, taken)
    )

    assert _inps(partial)["minimum_base_reason"] == "insurer_benefit_paid"
    assert _inps(partial)["minimum_base_bound"] == _D("1511.38")
    assert _inps(full)["minimum_base_reason"] == "indemnified_month"
    assert _inps(full)["minimum_base_bound"] == _D(0)


def test_injury_day_is_paid_but_its_following_days_are_insured() -> None:
    """INAIL circ. 25/2026: 1 March injury day is paid by the employer.

    An injury on 28 February instead covers every March day figuratively;
    on 1 March the highest monthly minimum remains 26 x 58.13 = 1,511.38.
    """
    previous = _commercio(WorkInjuryEvent(date(2026, 2, 28), date(2026, 3, 31)))
    first = _commercio(WorkInjuryEvent(date(2026, 3, 1), date(2026, 3, 31)))

    assert _inps(previous)["minimum_base_reason"] == "indemnified_month"
    assert _inps(previous)["minimum_base_bound"] == _inps(previous)["actual_base"]
    assert _inps(first)["minimum_base_reason"] == "insurer_benefit_paid"
    assert _inps(first)["minimum_base_bound"] == _D("1511.38")


def test_unrelated_event_preceding_a_full_leave_does_not_end_its_search() -> None:
    """Art. 35 D.Lgs. 151/2001 covers 1-31 March despite a 10 euro bonus."""
    taken = ParentalLeaveTaken(0, 0, 0)
    result = _commercio(
        BonusEvent(date(2026, 3, 15), _D(10)),
        ParentalLeaveEvent(
            date(2026, 3, 1), date(2026, 3, 31), date(2026, 1, 15), taken
        ),
    )
    assert _inps(result)["minimum_base_reason"] == "indemnified_month"


def test_home_work_minimum_uses_days_of_presence() -> None:
    """INPS circ. 6/2026 par. 3.3: 15 days x 58.13 = 871.95.

    Art. 54 of the communication craft CCNL adds 22% and 3% to 600.00
    tariff pay: the INPS base is 600 + 132 + 18 = 750, raised to 871.95,
    rounded to 872 for the contributions decision at the 9.19% worker rate.
    """
    result = artisan(
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(
            home_work=HomeWorkFacts(_D(600), measured_hours=_D(50)),
            presence_days=15,
        ),
    )
    assert _inps(result) == {
        "base": _D(872),
        "ytd_base": _D(0),
        "ivs_ceiling": "not_applied",
        "actual_base": _D(750),
        "minimum_base": _D("871.95"),
        "minimum_base_bound": _D("871.95"),
        "minimum_base_reason": "raised_to_minimum",
        "rate": _D("0.0919"),
    }


def test_calendar_hours_keep_the_24_day_february_bound() -> None:
    """UniEmens technical doc 4.33: 24 days x 58.13 = 1,395.12.

    Portieri B4 February has 160 paid hours of its calendar; the bound is
    the 24 days, rather than the ordinary 26 days (1,511.38).
    """
    result = month("B4", 2, facts=PeriodFacts())
    assert _inps(result)["minimum_base_bound"] == _D("1395.12")
    assert _inps(result)["minimum_base_reason"] == "raised_to_minimum"


def test_part_time_calendar_hours_set_the_minimum_in_march() -> None:
    """D.Lgs. 81/2015 art. 11: 88 hours x 8.72 = 767.36.

    In March, 22 weekdays at four hours each are paid, rather than the
    generic 20 x 26 / 6 = 86.67 hours of a 26-day month.
    """
    result = month(
        "B4",
        3,
        weekly_hours=WeeklyHours(_D(20)),
        full_time_weekly_hours=WeeklyHours(_D(40)),
    )
    assert _inps(result)["minimum_base_bound"] == _D("767.36")
    assert _inps(result)["minimum_base"] == _D("767.36")
    assert _inps(result)["minimum_base_reason"] == "raised_to_minimum"


def test_extra_month_accrual_is_compared_with_the_regular_month() -> None:
    """INPS circ. 6/2026 par. 1: the 14th has its own INPS base.

    The level IV monthly pay exceeds the 26 x 58.13 = 1,511.38 bound;
    two accrued sixths of it are below the bound but add to that month.
    """
    result = commercio_run(
        level_code="4",
        category=WorkerCategory.OPERAIO,
        month=6,
        run=PayrollRun.fourteenth(2026, 6),
        employment_period=EmploymentPeriod(date(2026, 3, 16)),
    )
    assert _inps(result)["minimum_base_reason"] == "above_minimum"
    assert _inps(result)["minimum_base_bound"] == _D("1511.38")


def test_sick_days_do_not_count_as_daily_presence() -> None:
    """INPS circ. 6/2026 par. 3.3: an insured leave prevents using 25 days.

    The agricultural Area2 pay for 100 hours is 1,026.73, less than
    25 x 51.70 = 1,292.50. With sickness the days cannot be raised by
    that presence count: the minimum stays undetermined for hourly pay.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="operai-agricoli-florovivaisti",
            level_code="Area2",
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=PeriodState.zero(),
            tfr_treasury_fund=False,
            category=WorkerCategory.OPERAIO,
            contract_type=FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE),
            weekly_hours=WeeklyHours(_D(39)),
            full_time_weekly_hours=WeeklyHours(_D(39)),
            ordinary_hours_worked=ContributableHours(_D(100)),
            presence_days=25,
            events=(sickness_episode("s", date(2026, 3, 9), date(2026, 3, 10)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert _inps(result)["minimum_base_reason"] == "paid_by_the_hour"
    assert _inps(result)["minimum_base_bound"] == _D("1344.20")
    assert _inps(result)["minimum_base"] == "none"


def test_adjustment_does_not_post_a_second_month_of_pay() -> None:
    """D.L. 463/1983 art. 7: an adjustment adds zero to March's pay.

    The regular pay of level VII is below 26 x 58.13 = 1,511.38; without
    another monthly pay the adjustment's minimum is undetermined.
    """
    result = _commercio(run=PayrollRun.adjustment(2026, 3))
    assert _inps(result)["minimum_base_reason"] == "pay_added_to_month"
    assert _inps(result)["minimum_base_bound"] == _D("1511.38")
