"""UNASCA art. 23 ordinary sickness uses seniority-based pay bands.

Signed PDF pp. 23 and 25: up to five years, full monthly pay for three
months and half for five, summed over 24 months;
above five years full for five months and half for seven over 30 months.
INPS/INAIL benefits are subtracted, not added.  The months of one illness are of
the calendar: from 1 July three months are 92 days, from 1 February 89.  With
another illness in the window each is 365/12 days: 91 and 243, 152 and 365.
With illustrative EUR 100 of daily remuneration, a fresh ten-day episode totals
EUR 1,000; after 90 counted days within the window a further ten-day episode
totals EUR 550, one day whole and nine at half, including any INPS benefit.

The top-up, art. 23 D cc. 2-5, of a worker of level 4 hired on 4 November 2024
and sick for the whole of June 2026.  The month is 1509.81 (22 days of 68.63).
INPS pays on the month before: 1509.81 and the two twelfths of the 13th and
14th, 251.635, over 30: 58.7148.  The first three days are of the employer,
205.89.  INPS pays 17 days at 50% and 10 at 66.66%: 890.47, of which six
sevenths for the month, 763.26, and one seventh for the ratei, 127.21.  The
worker's INPS rate is 9.19% and a third of the 0.80% of the FIS, 9.4567%:
763.26 / 0.905433 = 842.98.  Owed: 1509.81 - 205.89 - 842.98 =
460.94; the ratei are withheld with the 13th and 14th.

With 300 of overtime in May the base is 1809.81 and 301.635 over 30, 70.3815:
INPS pays 1067.40, of which one seventh for the ratei, 152.49.  The part of the
month is 763.256 (c. 4 leaves that of the overtime to the worker), 842.97 over
0.905433: 1303.92 - 842.97 = 460.95, 460.94 with the
days at 50% and at 66.66% each to the cent.

Art. 41 c. 14 (p. 44): the comporto of a fixed-term worker is "un terzo della
durata del contratto a termine con un minimo di 60 giorni" and the pay of the
company "cessa alla scadenza del periodo di comporto": 60 days for a contract of
six months, 70 for seven, 120 for twelve, 30 of them at half.  The cap stays in
days: from 1 July a year of contract has 92 days in full and 28 at half.

Level 4, one illness from 10 April to 30 June 2026: 8 June is day 60.  INPS pays
the 30 days of June at 66.66%, 1174.17.  For six months of contract the company
tops up the six working days to the 8th: 68.6277 x 6 = 411.77, less the INPS of
eight days, 313.11: six sevenths, 268.38 / 0.905433 = 296.41.  Paid: 115.36,
and nothing from the 9th.  For a year of contract the whole June is owed:
1509.81 - 1006.44 / 0.905433 = 398.25.
"""

from calendar import monthrange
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
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.cumulation.handlers import FIXED_TERM
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode


@pytest.mark.census("autoscuole-unasca")
def test_level_one_first_episode_and_earlier_illness_in_window() -> None:
    """The first 91 days of illnesses that add up are full, later days half."""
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
    ) == Decimal(550)
    assert (following.band.full_pay_days, following.band.comporto_days) == (91, 243)
    assert following.band.window_months == 24
    senior = SicknessWorker(
        seniority=SeniorityFact(72, date(2026, 4, 10), SenioritySource.PAYSLIP)
    )
    longer = CumulativeTreatment(sick, sick.cumulation, first, (earlier,), senior)
    assert (longer.band.full_pay_days, longer.band.comporto_days) == (152, 365)
    assert longer.band.window_months == 30
    assert longer.day(1, first.started_on).rate * base == Decimal(100)


def _month_sickness(paid_in_previous: str, month: int = 6) -> dict[str, Decimal]:
    """Run a sickness covering the entire month.

    Returns:
        The amounts by item suffix.
    """
    hired = date(2024, 11, 4)
    sickness = SicknessEpisode(
        "S1",
        date(2026, month, 1),
        date(2026, month, monthrange(2026, month)[1]),
        inps_base=InpsSicknessBase(Decimal(paid_in_previous), Decimal(0)),
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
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


def test_a_short_month_of_sickness_by_22() -> None:
    """February has 20 weekdays: €1,509.81 x 20/22 is €1,372.55, now €1,509.81."""
    assert _month_sickness("1509.81", month=2)["abs"] == Decimal("1509.81")


@pytest.mark.census("autoscuole-unasca")
def test_a_month_of_sickness() -> None:
    """The INPS part of the month, grossed up, is set against the pay."""
    items = _month_sickness("1509.81")
    assert items["abs"] == Decimal("1509.81")
    assert items["crnz"] == Decimal("205.89")
    assert items["inps"] == Decimal("890.47")
    assert items["intg"] == Decimal("460.94")


@pytest.mark.census("autoscuole-unasca")
def test_the_overtime_of_the_month_before_stays_with_the_worker() -> None:
    """INPS pays 176.93 more and the top-up is the same."""
    items = _month_sickness("1809.81")
    assert items["inps"] == Decimal("1067.40")
    assert items["intg"] == Decimal("460.94")


@pytest.mark.census("autoscuole-unasca")
def test_the_days_of_tuberculosis_stay_out_of_the_counts() -> None:
    """Ninety days of tuberculosis leave the following illness at full pay.

    Its months stay of the calendar: from 10 April to 9 July, 91 days, and to 9
    December, 244.
    """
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
    assert (after.band.full_pay_days, after.band.comporto_days) == (91, 244)


#: The rates of the days of one illness from ``first``, 0 past the comporto.
def _term_rates(
    months: int | None, days: tuple[int, ...], first: date = date(2026, 1, 1)
) -> list[Decimal]:
    rules = load_ccnl("autoscuole-unasca").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    sick = rules.sickness_rules
    assert sick.cumulation is not None
    episode = SicknessEpisode("one", first, first + timedelta(days=days[-1] - 1))
    worker = SicknessWorker(
        seniority=SeniorityFact(12, first, SenioritySource.PAYSLIP),
        fixed_term=months is not None,
        contract_months=months,
    )
    treatment = CumulativeTreatment(sick, sick.cumulation, episode, (), worker)
    found = [treatment.day(i, first + timedelta(days=i - 1)) for i in days]
    return [Decimal(0) if d.beyond_comporto else d.rate for d in found]


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("months", "days", "rates"),
    [
        (3, (60, 61), ("1", "0")),
        (7, (70, 71), ("1", "0")),
        (12, (90, 91, 120, 121), ("1", "0.5", "0.5", "0")),
    ],
    ids=["the-minimum", "seven-months", "a-year"],
)
def test_the_pay_of_a_fixed_term_ends_with_its_comporto(
    months: int, days: tuple[int, ...], rates: tuple[str, ...]
) -> None:
    """A third of the contract, at least 60 days."""
    assert _term_rates(months, days) == [Decimal(r) for r in rates]


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("months", "first", "days", "rates"),
    [
        (None, date(2026, 7, 1), (92, 93, 243, 244), ("1", "0.5", "0.5", "0")),
        (None, date(2026, 2, 1), (89, 90, 242, 243), ("1", "0.5", "0.5", "0")),
        (12, date(2026, 7, 1), (92, 93, 120, 121), ("1", "0.5", "0.5", "0")),
        (8, date(2026, 7, 1), (80, 81), ("1", "0")),
    ],
    ids=["from-july", "from-february", "a-year-of-contract", "eight-months"],
)
def test_the_months_of_one_illness_are_of_the_calendar(
    months: int | None, first: date, days: tuple[int, ...], rates: tuple[str, ...]
) -> None:
    """Three and eight months: to 30 September and 28 February 2027 from 1 July.

    From 1 February to 30 April and 30 September.  The third of a fixed-term
    contract still ends the pay, 80 days for eight months.
    """
    assert _term_rates(months, days, first) == [Decimal(r) for r in rates]


_TWELVE_DAYS = SicknessEpisode("S1", date(2026, 6, 1), date(2026, 6, 12))


def _fixed_term_june(
    months: int | None, illness: SicknessEpisode = _TWELVE_DAYS
) -> PeriodResult:
    hired = date(2026, 1, 7)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm(renewals=0, planned_months=months),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=(illness,)),
        )
    )


@pytest.mark.census("autoscuole-unasca")
def test_a_fixed_term_needs_its_planned_length() -> None:
    """Without it a sickness is refused; with it nothing is left unmodelled."""
    with pytest.raises(MissingRequiredFactError, match="planned_months"):
        _fixed_term_june(None)
    codes = {i.code for i in _fixed_term_june(9).issues}
    assert FIXED_TERM not in codes


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(("months", "top_up"), [(6, "115.36"), (12, "398.25")], ids=str)
def test_the_top_up_stops_at_day_sixty(months: int, top_up: str) -> None:
    """INPS goes on; the company pays the days up to the comporto alone."""
    illness = SicknessEpisode(
        "S1",
        date(2026, 4, 10),
        date(2026, 6, 30),
        inps_base=InpsSicknessBase(Decimal("1509.81"), Decimal(0)),
    )
    items = _fixed_term_june(months, illness).pay_items
    paid = {i.item_id.split("_")[-1]: i.amount for i in items}
    assert paid["intg"] == Decimal(top_up)
