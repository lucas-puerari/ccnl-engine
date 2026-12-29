"""Commercio art. 193 (testo unico 2026, PDF p. 211), the ratei of a long injury.

"Per il periodo successivo al 180° giorno resta esclusa la maturazione della
retribuzione e di tutti gli istituti contrattuali e di legge."  The maintainer
criterion of 2026-12-06 (the law prevails, the worker-favourable reading)
excludes the contractual institutes only: the 13th and 14th ratei stop on
the 181st day, the statutory ferie and the TFR keep accruing.

Level 4 from 2020, injured on 1 January 2026: day 180 is 29 June, so June
still counts (29 days) and July to December do not: the 13th is 6/12,
1,292.46 x 6 / 12 = 646.23.  An injury ending on 29 June loses nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import CompetenceYearPlan, Employment, PeriodFacts
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("commercio-confcommercio")

_HIRED = date(2020, 1, 1)


def _thirteenth(ended_on: date) -> Decimal:
    employment = Employment(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        tfr_treasury_fund=False,
        employment_period=EmploymentPeriod(started_on=_HIRED),
    )
    injury = (WorkInjuryEvent(date(2026, 1, 1), ended_on),)
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=employment,
            employer=EMPLOYER,
            current_year=employment_only(),
            periods={
                month: PeriodFacts(events=injury)
                for month in range(1, ended_on.month + 1)
            },
        )
    )
    (amount,) = [
        i.amount
        for r in year.period_results
        if r.run is not None and str(r.run.run_id) == "2026-12-thirteenth"
        for i in r.pay_items
        if i.item_id.startswith("base_salary_")
    ]
    return amount


@pytest.mark.parametrize(
    ("ended_on", "paid"),
    [(date(2026, 6, 29), "1292.46"), (date(2026, 12, 31), "646.23")],
    ids=["ends-on-day-180", "whole-year"],
)
def test_no_rateo_after_the_180th_day(ended_on: date, paid: str) -> None:
    """The 13th loses the months past the 180th day of the injury."""
    assert _thirteenth(ended_on) == Decimal(paid)
