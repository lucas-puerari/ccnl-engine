"""Confesercenti terziario: absences, late arrivals and injuries (2026 text).

Signed text of 27 February 2026.  Art. 239 (p. 159): "tante quote giornaliere
della retribuzione di fatto di cui all'art. 212 quante sono le giornate di
assenza", a 26th each (art. 214, p. 149).  Art. 240 (p. 159): a late arrival
loses "le spettanze corrispondenti al ritardo", a 168th an hour (art. 215).
Level IV with two scatti: 1,257.46 + 524.22 + 2 x 20.66 = 1,823.00 a month,
70.12 a day, 701.15 for ten days, 10.85 an hour.

Art. 193 (p. 138), injured on Monday 2 March 2026.  The day of the injury is
paid whole; 3 to 5 March, the carenza, at 60%: 3 x 1,823 / 26 = 210.35 come
off and 126.21 are paid.  From 6 to 14 March, days 5 to 13, INAIL pays 60% of
1,823 / 168 x 40 / 6 x 14 / 12 for the 13th and 14th, without rounding
its daily pay: 9 days give 455.75. The employer's target for the 8 working
days is 0.9 x 560.92 = 504.828; 455.75 / (1 - 0.0975667) exceeds it, so
there is no top-up. Worker's INPS rate: 9.19%, 0.30% of the CIGS and a
third of the 0.80% of the FIS.

"Per il periodo successivo al 180° giorno resta esclusa la maturazione della
retribuzione e di tutti gli istituti contrattuali e di legge": injured on
1 January, day 180 is 29 June.  30 June adds no top-up, and of the 13th only
January to June accrue: 1,257.46 + 35 of November 2026 = 1,292.46, 6/12 of
it 646.23.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import CompetenceYearPlan, Employment, PeriodFacts
from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

_CCNL = "terziario-confesercenti"
_HIRED = date(2020, 1, 1)
_NEW_YEAR = date(2026, 1, 1)


def _march(event: AbsenceEvent | WorkInjuryEvent, suffix: str = "") -> list[Decimal]:
    result = commercio_run(event, ccnl_id=_CCNL, level_code="IV")
    return amounts(result, f"2026-03-regular_evt0{suffix}")


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(("days", "amount"), [(1, "70.12"), (10, "701.15")])
def test_an_absence_deducts_daily_quotas(days: int, amount: str) -> None:
    """Art. 239, and the longest suspension of art. 242."""
    event = AbsenceEvent(
        date(2026, 3, 9),
        Decimal(8 * days),
        end_date=date(2026, 3, 8 + days + days // 6),  # Sunday 15 is not one
        working_days=days,
        no_pay_due=False,
        suspends_accrual=False,
    )

    assert _march(event) == [Decimal(amount)]


@pytest.mark.census("terziario-confesercenti")
def test_a_late_arrival_deducts_the_hourly_quota() -> None:
    """Art. 240: one hour late."""
    event = AbsenceEvent(
        date(2026, 3, 10), Decimal(1), no_pay_due=False, suspends_accrual=False
    )

    assert _march(event) == [Decimal("10.85")]


@pytest.mark.census("terziario-confesercenti")
def test_the_carenza_of_an_injury() -> None:
    """Three days at 60%."""
    injury = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 5))

    assert _march(injury, "_abs") == [Decimal("210.35")]
    assert _march(injury, "_crnz") == [Decimal("126.21")]


@pytest.mark.census("terziario-confesercenti")
def test_the_top_up_of_an_injury() -> None:
    """Days 5 to 13: INAIL alone exceeds 90% of the net pay."""
    injury = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 14))

    assert _march(injury, "_intg") == []


@pytest.mark.census("terziario-confesercenti")
def test_no_top_up_past_the_180th_day() -> None:
    """30 June, day 181, neither adds nor takes away."""

    def june(ended_on: date) -> list[Decimal]:
        injury = WorkInjuryEvent(_NEW_YEAR, ended_on)
        result = commercio_run(injury, month=6, ccnl_id=_CCNL, level_code="IV")
        return amounts(result, "2026-06-regular_evt0_intg")

    assert june(date(2026, 8, 31)) == june(date(2026, 6, 29)) != []


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("ended_on", "paid"),
    [(date(2026, 6, 29), "1292.46"), (date(2026, 12, 31), "646.23")],
    ids=["ends-on-day-180", "whole-year"],
)
def test_no_rateo_past_the_180th_day(ended_on: date, paid: str) -> None:
    """The minimo of the 13th, twelve twelfths or six."""
    injury = (WorkInjuryEvent(_NEW_YEAR, ended_on),)
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="IV",
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                contract_type=Permanent(),
                tfr_treasury_fund=False,
                employment_period=EmploymentPeriod(started_on=_HIRED),
            ),
            employer=EMPLOYER,
            current_year=employment_only(),
            periods={
                month: PeriodFacts(events=injury)
                for month in range(1, ended_on.month + 1)
            },
        )
    )

    assert [
        i.amount
        for r in year.period_results
        if r.run is not None and str(r.run.run_id) == "2026-12-thirteenth"
        for i in r.pay_items
        if i.item_id.startswith("base_salary_")
    ] == [Decimal(paid)]
