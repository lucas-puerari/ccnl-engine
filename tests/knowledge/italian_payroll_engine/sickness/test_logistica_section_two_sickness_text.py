"""Logistica, section two (ex magazzini generali), art. 77 cc. 7-8 (pp. 95-96).

"Il lavoratore non in prova, ha diritto all'intera retribuzione di fatto
netta [...] per i primi 6 mesi e metà di essa per i successivi 6 mesi."
"Il trattamento economico sopra stabilito cesserà qualora [...] durante 30
mesi consecutivi i 12 mesi"; the job is kept 15 months within 30.

Several sicknesses count months of 30 days: days 1-180 at the whole net pay,
181-360 at half, then none while the job is kept to day 450.  One alone counts
months of the calendar: from 2 March 2026 six are 184 days, fifteen 457.

Art. 71 c. 5 (p. 93): a holiday in a sickness paid at a reduced rate is topped
up to "l'intera retribuzione di fatto".  Level 4, sick since 1 January 2026:
December is in the half-pay months and INPS has stopped.  Monday 7 December is
the sixth day of pay of the month, Tuesday 8, a holiday, adds a whole 26th of
1,850.23 and Wednesday 9 half of one; each element is rounded apart, so the
26ths to the 7th, 8th and 9th are 426.97, 498.14 and 569.31.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode as Episode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("logistica-trasporto-confetra")

_NEW = SicknessEpisode("new", date(2026, 3, 2), date(2026, 3, 11))


def _first_day(earlier_days: int) -> tuple[Decimal, bool]:
    rules = load_ccnl("logistica-trasporto-confetra").work_rules
    assert rules is not None
    sick = rules.legacy_section_sickness_rules
    assert sick is not None
    assert sick.cumulation is not None
    assert (sick.net_basis, sick.full_pay_integration_rate) == (True, Decimal(1))
    earlier = (
        ()
        if not earlier_days
        else (
            SicknessEpisode(
                "earlier",
                date(2025, 1, 1),
                date(2025, 1, 1) + timedelta(days=earlier_days - 1),
            ),
        )
    )
    worker = SicknessWorker(
        seniority=SeniorityFact(30, _NEW.started_on, SenioritySource.PAYSLIP)
    )
    treatment = CumulativeTreatment(sick, sick.cumulation, _NEW, earlier, worker)
    limits = (180, 450) if earlier_days else (184, 457)
    assert (treatment.band.full_pay_days, treatment.band.comporto_days) == limits
    day = treatment.day(1, _NEW.started_on)
    return day.rate, day.beyond_comporto


@pytest.mark.parametrize(
    ("earlier", "rate"),
    [(0, Decimal(1)), (180, Decimal("0.5")), (360, Decimal(0))],
    ids=["first-six-months", "next-six-months-half", "after-twelve-months"],
)
def test_six_months_whole_six_at_half_then_none(earlier: int, rate: Decimal) -> None:
    """The net pay in full, then half, then none, the job still kept."""
    assert _first_day(earlier) == (rate, False)


def _december(ended_on: date) -> Decimal:
    hired = date(2025, 6, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 12),
            payment_date=date(2026, 12, 27),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                level_code="4",
                category=WorkerCategory.OPERAIO,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(50), legacy_section_applicable=True
            ),
            facts=PeriodFacts(events=(Episode("long", date(2026, 1, 1), ended_on),)),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_intg")), Decimal(0)
    )


def test_a_holiday_in_half_pay_is_topped_up_to_the_whole_day() -> None:
    """7 December pays 213.49; the 8th adds 71.17, the 9th 35.59."""
    seventh, eighth, ninth = (_december(date(2026, 12, day)) for day in (7, 8, 9))

    assert seventh == Decimal("213.49")
    assert eighth - seventh == Decimal("71.17")
    assert ninth - eighth == Decimal("35.59")
