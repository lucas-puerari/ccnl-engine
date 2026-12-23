"""UNASCA art. 23 ordinary sickness uses seniority-based pay bands.

Signed PDF pp. 23 and 25: up to five years, full monthly pay for three
months and half for five, summed over 24 months;
above five years full for five months and half for seven over 30 months.
INPS/INAIL benefits are subtracted, not added. The engine converts each
contractual month to 30 days. With illustrative €100 daily remuneration,
a fresh ten-day episode totals €1,000; after 90 counted days within the
window a further ten-day episode totals €500, including any INPS benefit.

The top-up, art. 23 D cc. 2-5, of a worker of level 4 hired on 4 November 2024
and sick for the whole of June 2026.  The month is 1509.81 (22 days of 68.63).
INPS pays on the month before: 1509.81 and the two twelfths of the 13th and
14th, 251.635, over 30: 58.7148.  The first three days are of the employer,
205.89.  INPS pays 17 days at 50% and 10 at 66.66%: 890.47, of which six
sevenths for the month, 763.26, and one seventh for the ratei, 127.21.  The
worker's INPS rate is 9.19% and a third of the 0.80% of the FIS, 9.4567%:
763.26 / 0.905433 = 842.98.  Owed: 1509.81 - 205.89 - 842.98 - 127.21 =
333.73.

With 300 of overtime in May the base is 1809.81 and 301.635 over 30, 70.3815:
INPS pays 1067.40, of which one seventh for the ratei, 152.49.  The part of the
month is 763.256 (c. 4 leaves that of the overtime to the worker), 842.97 over
0.905433: 1303.92 - 842.97 - 152.49 = 308.46.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from ccnl_engine.seniority.inputs import SeniorityFact, SenioritySource
from ccnl_engine.sickness.base.inputs import InpsSicknessBase
from ccnl_engine.sickness.cumulation.rules import CumulativeTreatment, SicknessWorker
from ccnl_engine.sickness.models import SicknessEpisode


@pytest.mark.census("autoscuole-unasca")
def test_level_one_first_episode_and_earlier_illness_in_window() -> None:
    """The first ninety 30-day-convention days are full, later days half."""
    ccnl = load_ccnl("autoscuole-unasca")
    assert any(level.code == "1" for level in ccnl.levels)
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    sick = rules.sickness_rules
    assert sick.cumulation is not None
    first = SicknessEpisode("first", date(2026, 4, 10), date(2026, 4, 19))
    earlier = SicknessEpisode("earlier", date(2026, 1, 1), date(2026, 3, 31))
    worker = SicknessWorker(
        seniority=SeniorityFact(12, date(2026, 4, 10), SenioritySource.PAYSLIP)
    )
    fresh = CumulativeTreatment(sick, sick.cumulation, first, (), worker)
    following = CumulativeTreatment(sick, sick.cumulation, first, (earlier,), worker)
    base = Decimal(100)
    assert sum(
        (fresh.day(i, date(2026, 4, 9 + i)).rate * base for i in range(1, 11)),
        Decimal(0),
    ) == Decimal(1000)
    assert sum(
        (following.day(i, date(2026, 4, 9 + i)).rate * base for i in range(1, 11)),
        Decimal(0),
    ) == Decimal(500)
    assert (following.band.full_pay_days, following.band.comporto_days) == (90, 240)
    assert following.band.window_months == 24
    senior = SicknessWorker(
        seniority=SeniorityFact(72, date(2026, 4, 10), SenioritySource.PAYSLIP)
    )
    longer = CumulativeTreatment(sick, sick.cumulation, first, (earlier,), senior)
    assert (longer.band.full_pay_days, longer.band.comporto_days) == (150, 360)
    assert longer.band.window_months == 30
    assert longer.day(1, first.started_on).rate * base == Decimal(100)


def _june_sickness(paid_in_may: str) -> dict[str, Decimal]:
    hired = date(2024, 11, 4)
    sickness = SicknessEpisode(
        "S1",
        date(2026, 6, 1),
        date(2026, 6, 30),
        inps_base=InpsSicknessBase(Decimal(paid_in_may), Decimal(0)),
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=(sickness,)),
        )
    )
    return {item.item_id.split("_")[-1]: item.amount for item in result.pay_items}


@pytest.mark.census("autoscuole-unasca")
def test_a_month_of_sickness() -> None:
    """The INPS part of the month is grossed up, that of the ratei is not."""
    items = _june_sickness("1509.81")
    assert items["abs"] == Decimal("1509.81")
    assert items["crnz"] == Decimal("205.89")
    assert items["inps"] == Decimal("890.47")
    assert items["intg"] == Decimal("333.73")


@pytest.mark.census("autoscuole-unasca")
def test_the_overtime_of_the_month_before_stays_with_the_worker() -> None:
    """INPS pays 176.93 more; the top-up falls by the ratei alone, 25.27."""
    items = _june_sickness("1809.81")
    assert items["inps"] == Decimal("1067.40")
    assert items["intg"] == Decimal("308.46")


@pytest.mark.census("autoscuole-unasca")
def test_the_days_of_tuberculosis_stay_out_of_the_counts() -> None:
    """Ninety days of tuberculosis leave the following illness at full pay."""
    rules = load_ccnl("autoscuole-unasca").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    sick = rules.sickness_rules
    assert sick.cumulation is not None
    started = date(2026, 1, 1)
    tuberculosis = SicknessEpisode(
        "T1",
        started,
        date(2026, 3, 31),
        excluded_comporto_days=tuple(started + timedelta(days=i) for i in range(90)),
    )
    illness = SicknessEpisode("S1", date(2026, 4, 10), date(2026, 4, 19))
    worker = SicknessWorker(
        seniority=SeniorityFact(12, date(2026, 4, 10), SenioritySource.PAYSLIP)
    )
    after = CumulativeTreatment(sick, sick.cumulation, illness, (tuberculosis,), worker)
    assert after.day(1, illness.started_on).rate == 1
