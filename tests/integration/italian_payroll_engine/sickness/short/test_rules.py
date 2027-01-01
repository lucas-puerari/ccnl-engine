"""Igiene ambientale art. 43 G: deductions on the short sickness events.

35 EUR from the 6th short event of the year (the 5th past 13 days of the
earlier ones), 45 EUR from the 9th, the days counted twice towards the
comporto from the 12th; never from the INPS indemnity; part time in
proportion.  The employer applies them with an option; without a choice
they are not applied and a short event has a notice.
"""

from __future__ import annotations

from datetime import date

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.support import regular_period


def test_a_run_notices_a_short_event_and_stays_payable() -> None:
    """No choice stated: not applied, a notice that does not block."""
    hired = date(2026, 1, 1)
    employment = Employment(
        ccnl_id="igiene-ambientale-utilitalia",
        level_code="C1",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired, None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
    )
    episode = SicknessEpisode(
        "e", date(2026, 3, 10), date(2026, 3, 12), inps_recognized=True
    )
    employer = EmployerProfile(headcount=Headcount(30), inps_sector=TaxSector.INDUSTRIA)
    result = regular_period(
        employment=employment, month=3, events=(episode,), employer=employer
    )
    codes = {i.code for i in result.notices}
    assert "short_sickness_deductions_unstated" in codes
