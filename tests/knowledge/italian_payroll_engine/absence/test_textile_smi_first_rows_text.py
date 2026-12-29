"""SMI signed texts: art. 55 (renewal p. 16), arts. 46, 73, 92 (2022 pp. 67, 85, 96-97).

Level 3 in March 2026: ERN 1,853.17 (renewal p. 37), 22 working
weekdays, 176 hours. One unpaid day costs 1,853.17 / 22 = 84.24;
two hours of the ERN over 173 cap a disciplinary fine at 21.42.
Four weeks of ferie on a five-day week are 20 days, 20/12 per month;
a year of service earns 20 days. The first biennial increment of level 3
is 7.75, starting the first day of the month after completing the biennium.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PeriodResult
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent, DisciplinaryFineEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _march(*events: AbsenceEvent | DisciplinaryFineEvent) -> PeriodResult:
    return regular_period(
        ccnl_id="tessile-smi", level_code="3", year=2026, month=3, events=events
    )


def test_forty_hours_in_five_days_are_the_normal_week() -> None:
    """Art. 33: forty hours; a day lost in March is one of 22 days."""
    rules = load_ccnl("tessile-smi").work_rules
    assert rules is not None
    supplements = rules.time_supplements
    assert supplements is not None
    week = supplements.normal_week
    assert week is not None
    assert week.hours_at("3", date(2026, 3, 2)) == Decimal(40)
    assert _march().period_gross == Decimal("1853.17")


def test_a_sick_child_takes_an_unpaid_day() -> None:
    """Art. 55: ten days per year for a sick child between three and eight."""
    day = date(2026, 3, 2)
    event = AbsenceEvent(day, Decimal(8), end_date=day, working_days=1, no_pay_due=True)
    result = _march(event)
    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal("84.24")
    ]


def test_an_unpaid_hour_uses_the_working_hours_of_the_month() -> None:
    """Art. 45: the unpaid hour is ERN / 176 in the March schedule."""
    day = date(2026, 3, 10)
    event = AbsenceEvent(day, Decimal(2), end_date=day, no_pay_due=True)
    result = _march(event)
    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal("21.06")
    ]


def test_two_hours_of_ern_cap_the_fine() -> None:
    """Art. 73: the cap is not two hours of any additional company pay."""
    event = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(100))
    assert _march().period_net - _march(event).period_net == Decimal("21.42")


def test_four_weeks_of_ferie_accrue_in_twelfths() -> None:
    """Arts. 92 and 93: 20 days of the five-day working week per year."""
    balances = _march().closing_state.accrual.leave.balances
    (ferie,) = (b for b in balances if b.bucket is LeaveBucket.FERIE)
    assert ferie.accrued_twelfths == Decimal(20)
    assert ferie.accrued_twelfths / 12 == Decimal(20) / 12


@pytest.mark.parametrize(
    ("months", "extra"),
    [(23, "0"), (24, "7.75"), (48, "15.50"), (96, "31.00"), (120, "31.00")],
    ids=["before", "first", "second", "fourth", "capped"],
)
def test_four_biennial_steps_start_after_the_anniversary(
    months: int, extra: str
) -> None:
    """Art. 46: four steps of 7.75, maximum 31, from the next month."""
    employment = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact(
            months=months,
            as_of=date(2026, 3, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
            apprenticeship_months=0,
        ),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment, year=2026, month=3)
    assert result.period_gross == Decimal("1853.17") + Decimal(extra)
