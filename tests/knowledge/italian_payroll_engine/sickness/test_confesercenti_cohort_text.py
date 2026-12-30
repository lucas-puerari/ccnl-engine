"""Terziario Confesercenti: sickness by province and hire, and permits.

Text of 27 February 2026:

- Allegato 4 (p. 203), Trieste and Gorizia: the workers "in servizio alla data
  del 1° ottobre 1976" are topped up "fino a raggiungere il 100% della
  retribuzione"; in Trieste, with more than ten years of service that day, "50%
  della retribuzione dal 181° al 270° giorno di malattia";
- art. 180 (p. 130): "tre giorni di permesso ogni mese, indennizzati a carico
  dell'INPS".

Two readings of Allegato 4 are written in the file: the 100% is of the gross
pay, and the days are those of one illness.

Three days of permits at level IV with two scatti: 3 x 1,823.00 / 26 = 210.35 off
the pay and the same from INPS.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.agreement.cohort.rules import with_cohorts
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import DisabilityPermitEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.input.services import period_request
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

pytestmark = pytest.mark.census("terziario-confesercenti")

_CCNL = "terziario-confesercenti"
_DAYS = (4, 20, 21, 180, 181, 270, 271)


def _paid(hired: date, province: str, *, serious: bool = False) -> list[str]:
    """Return the rate of each of ``_DAYS`` of an illness from 1 January.

    Returns:
        The rate of the day, or ``past`` when the job is no longer kept.
    """
    employment = Employment(
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired, None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
    )
    request = period_request(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=employment,
            employer=EMPLOYER,
            facts=PeriodFacts(work_province=province),
        )
    )
    work = with_cohorts(load_ccnl(_CCNL), request, request.period_id).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    rules = SickPayRules(load_sick_pay_rates(), True, work.sickness_rules)
    start = date(2026, 1, 1)
    episode = SicknessEpisode(
        "long", start, date(2026, 12, 31), serious_illness=serious
    )
    treatment = rules.treatment(episode, SicknessHistory(()))
    days = [treatment(i, start + timedelta(days=i - 1)) for i in _DAYS]
    return ["past" if d.beyond_comporto else str(d.rate) for d in days]


@pytest.mark.parametrize(
    ("hired", "province", "serious", "rates"),
    [
        (date(1976, 10, 1), "IT-GO", False, ["1"] * 4 + ["past"] * 3),
        (date(1966, 9, 30), "IT-TS", False, ["1"] * 4 + ["0.5", "0.5", "past"]),
        (date(1966, 9, 30), "IT-TS", True, ["1"] * 5 + ["0.5", "past"]),
        (date(1976, 10, 2), "IT-TS", False, ["0.75", "0.75", "1", "1"] + ["past"] * 3),
        (date(1966, 9, 30), "IT-UD", False, ["0.75", "0.75", "1", "1"] + ["past"] * 3),
    ],
    ids=["gorizia", "trieste", "trieste-serious", "hired-later", "udine"],
)
def test_the_sickness_of_allegato_4(
    hired: date, province: str, rates: list[str], *, serious: bool
) -> None:
    """The whole pay for 180 days, and in Trieste half of it to day 270."""
    assert _paid(hired, province, serious=serious) == rates


def test_the_permits_of_art_180() -> None:
    """The employer advances the whole pay of the three days for INPS."""
    days = (date(2026, 3, 2), date(2026, 3, 3), date(2026, 3, 4))
    result = commercio_run(
        DisabilityPermitEvent(days),
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    (decision,) = (d for d in result.decisions if d.capability == "disability_permits")

    assert decision.inputs["deduction"] == Decimal("210.35")
    assert decision.inputs["indemnity"] == Decimal("210.35")
