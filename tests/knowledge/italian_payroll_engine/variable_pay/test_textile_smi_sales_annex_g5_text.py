"""Annex B of the signed 2022 SMI text, PDF pp. 204-208.

The 2027 first-category national salary is EUR 2,156.91 (renewal p. 37).
The signed annex pays four EUR 9.81 or EUR 8.26 biennial increments;
three completed biennia therefore pay EUR 29.43 or EUR 24.78 monthly.
A daily agreed allowance of EUR 50 pays EUR 20 per day not sent travelling.
Twelve EUR 120 monthly commission liquidations add EUR 120 to the thirteenth.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import NoticeIndemnityEvent, TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.variable_pay.test_textile_smi_sales_reps_text import (  # noqa: E501
    _employment,
)

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(("level", "increment"), [("VP1", "29.43"), ("VP2", "24.78")])
def test_sales_biennial_increments(level: str, increment: str) -> None:
    """2022 p. 204: three biennia since January 2021 pay from February 2027."""
    base = replace(_employment(), level_code=level)
    senior = replace(
        base,
        seniority=SeniorityFact.since(
            date(2021, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )
    a = regular_period(employment=senior, year=2027, month=3)
    b = regular_period(employment=base, year=2027, month=3)
    assert a.period_gross - b.period_gross == Decimal(increment)


def test_days_not_sent_on_agreed_travel() -> None:
    """2022 pp. 204-205: three days x EUR 50 x 2/5 = EUR 60."""
    travel = TravelAllowanceEvent(
        date(2027, 3, 10),
        days=3,
        outside_municipality=False,
        meals_lodging="none",
        daily_amount=Decimal(50),
        not_travelled=True,
    )
    with_event = regular_period(
        employment=_employment(), year=2027, month=3, events=(travel,)
    )
    without = regular_period(employment=_employment(), year=2027, month=3)
    assert with_event.period_gross - without.period_gross == Decimal(60)


def test_commission_average_in_thirteenth() -> None:
    """2022 p. 206: 12 liquidations of EUR 120 add EUR 120 to the thirteenth."""

    def run(average: Decimal) -> Decimal:
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.thirteenth(2027, 12),
                payment_date=date(2027, 12, 20),
                employment=_employment(),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(
                    commission=CommissionFacts(twelve_month_average=average)
                ),
            )
        )
        return result.period_gross

    assert run(Decimal(120)) - run(Decimal(0)) == Decimal(120)


@pytest.mark.parametrize(
    ("level", "tenure", "months", "days"),
    [
        ("VP1", 48, 1, 15),
        ("VP2", 48, 1, 0),
        ("VP1", 84, 2, 0),
        ("VP2", 84, 1, 15),
        ("VP1", 132, 3, 0),
        ("VP2", 132, 2, 0),
    ],
)
def test_category_notice(level: str, tenure: int, months: int, days: int) -> None:
    """2022 pp. 207-208: six category/tenure notice durations in calendar months."""
    rules = load_ccnl("tessile-smi").work_rules
    assert rules is not None
    assert rules.notice is not None
    band = rules.notice.band(
        level,
        TerminationCause.DISMISSAL,
        tenure,
        roles=frozenset({"sales_rep"}),
        received_on=date(2027, 3, 31),
    )
    assert band is not None
    assert (band.months, band.days) == (months, days)


def test_first_category_notice_paid() -> None:
    """2022 p. 207: 1.5 months, EUR 2,156.91 x 13/12 x 1.5 = EUR 3,504.98."""
    ended = date(2027, 3, 31)
    worker = replace(
        _employment(),
        employment_period=EmploymentPeriod(
            date(2027, 1, 1),
            ended,
            TerminationCause.DISMISSAL,
            False,
        ),
        tfr_fund=no_tfr_fund(2027),
    )
    result = regular_period(
        employment=worker,
        year=2027,
        month=3,
        events=(NoticeIndemnityEvent(ended),),
    )
    assert [
        d.amount for d in result.decisions if d.reason_code == "notice_indemnity_due"
    ] == [Decimal("3504.98")]
