"""The last payslip computed alone liquidates what the year plan liquidates.

Commercio level 4 hired on 1 January 2026, who resigns on 30 April.  April,
computed on its own on the state the plan closed March with, pays the
tredicesima and the quattordicesima as the plan pays them: the ratei of
each hours at their own hours, read from the state for the months before,
and the days whose suspension is not stated flagged in both.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollEngine, PeriodInput, PeriodResult
from ccnl_engine.events import AbsenceEvent
from ccnl_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
    WeeklyHours,
)
from tests.knowledge.ccnl_engine.builders_configuration import (
    HIRED,
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_END = EmploymentPeriod(
    HIRED,
    date(2026, 4, 30),
    ended_by=TerminationCause.RESIGNATION,
    just_cause=False,
    naspi_case=NaspiCase.ORDINARY,
)


def _both(
    start: int | None, after: int | None, **plan: object
) -> tuple[PeriodResult, PeriodResult]:
    """Compute April in the plan and alone on the state of March.

    Returns:
        April of the plan and April computed alone.
    """
    employment = commercio_l4(_END)
    if start is not None:
        employment = replace(
            employment,
            weekly_hours=WeeklyHours(Decimal(start)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        )
    changes = (
        ()
        if after is None
        else (
            EmploymentChange(
                date(2026, 3, 1), weekly_hours=WeeklyHours(Decimal(after))
            ),
        )
    )
    plan_ = year(employment, changes=changes, **plan)  # type: ignore[arg-type]
    march, april = _ENGINE.calculate_competence_year(plan_).period_results[-2:]
    assert april.run is not None
    single = _ENGINE.calculate_period(
        PeriodInput(
            run=april.run,
            payment_date=april.payment_date,
            employment=plan_.employment_for(april.run, april.payment_date),
            employer=plan_.employer,
            facts=plan_.facts_for(april.run),
            current_year=plan_.current_year,
            prior_year=plan_.prior_year,
            opening_state=march.closing_state,
        )
    )
    return april, single


def _extra(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id: item.amount
        for item in result.pay_items
        if item.kind == "extra_month_earning"
    }


def test_a_change_of_hours_pays_each_rateo_at_its_hours_on_both_paths() -> None:
    """40 to 20 hours on 1 March: two ratei at 100%, two at 50%.

    Of the 8.6667 days of ferie left, the 4.3333 matured at full time are paid
    at full time (Commercio art. 94): 2.1667 x 1,783.75 / 26 = 148.65 more.
    """
    plan, single = _both(40, 20)

    assert (single.period_gross, single.period_net) == (
        Decimal("2314.66"),
        Decimal("1837.49"),
    )
    assert (plan.period_gross, plan.period_net) == (
        single.period_gross,
        single.period_net,
    )
    assert _extra(single) == _extra(plan)
    assert sorted(_extra(single).values()) == [Decimal("445.95")] * 2


@pytest.mark.parametrize(("start", "after"), [(None, None), (20, 40)])
def test_constant_or_rising_hours_liquidate_the_same_on_both_paths(
    start: int | None, after: int | None
) -> None:
    """Full time all along, and 20 then 40 hours."""
    plan, single = _both(start, after)

    assert _extra(single) == _extra(plan)
    assert (single.period_gross, single.period_net) == (
        plan.period_gross,
        plan.period_net,
    )


def test_an_absence_of_unstated_suspension_is_flagged_on_both_paths() -> None:
    """February absent, whether it suspends the ratei not stated."""
    absence = AbsenceEvent(
        date(2026, 2, 1),
        Decimal(140),
        hourly_rate=Decimal(10),
        end_date=date(2026, 2, 28),
        suspends_accrual=None,
    )
    february = replace(RESIDENT_ALGHERO, events=(absence,))
    plan, single = _both(None, None, periods={2: february})

    for result in (plan, single):
        assert "accrual_suspension_unknown" in {i.code for i in result.issues}
