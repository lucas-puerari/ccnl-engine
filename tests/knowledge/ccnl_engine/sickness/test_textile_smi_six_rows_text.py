"""SMI signed clauses: Art. 29 p. 43, Protocollo 5 pp. 183-184, Annex G pp. 217-218.

The renewal table p. 37 prints VP1 2,156.91 and VP2 2,033.07 from
January 2027; its January 2026 cells cannot be read with certainty.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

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
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.events import SicknessEpisode
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    Weekday,
)
from ccnl_engine.sickness.cumulation.rules import SicknessWorker
from ccnl_engine.sickness.cumulation.year.rules import YearTreatment

if TYPE_CHECKING:
    from ccnl_engine.sickness.integration.models import SicknessRules

pytestmark = pytest.mark.census("tessile-smi")
_WORK = load_ccnl("tessile-smi").work_rules
assert _WORK is not None
_FIRST = date(2026, 1, 1)


def _treatment(rules: SicknessRules, worker: SicknessWorker, nth: int) -> bool:
    """Check whether a sick day is past the signed comporto.

    Returns:
        Whether the day is past the contractual limit.
    """
    episode = SicknessEpisode("long", _FIRST, _FIRST + timedelta(days=500))
    day = _FIRST + timedelta(days=nth - 1)
    return (
        YearTreatment(rules, episode, (), worker, lambda _: Decimal(1))
        .day(nth, day)
        .beyond_comporto
    )


def test_sickness_fixed_term_comporto() -> None:
    """Check Art. 29 p. 43: 6 months x 30 / 3 = 60 days.

    Two months gives 20, raised to the written 30-day minimum. The employer
    pays through day 60.
    """
    assert _WORK is not None
    rules = _WORK.sickness_rules
    assert rules is not None
    for months, last in [(6, 60), (2, 30)]:
        worker = SicknessWorker(fixed_term=True, contract_months=months)
        assert not _treatment(rules, worker, last)
        assert _treatment(rules, worker, last + 1)
    assert not _treatment(rules, SicknessWorker(), 61)
    early = SicknessEpisode("early", _FIRST, _FIRST + timedelta(days=39))
    start = _FIRST + timedelta(days=90)
    later = SicknessEpisode("later", start, start + timedelta(days=50))
    counted = YearTreatment(
        rules,
        later,
        (early,),
        SicknessWorker(fixed_term=True, contract_months=6),
        lambda _: Decimal(1),
    )
    assert not counted.day(20, start + timedelta(days=19)).beyond_comporto
    assert counted.day(21, start + timedelta(days=20)).beyond_comporto


def test_sickness_retail_comporto_6_months() -> None:
    """Protocollo 5 p. 184: six months = 183 calendar days (365/12 x 6).

    At five completed years the retail window ends after 183 sick days;
    outside the retail sector the general limit is 394 days in 909.
    """
    assert _WORK is not None
    retail = _WORK.subsector_rules["retail_distribution"].sickness_rules
    ordinary = _WORK.sickness_rules
    assert retail is not None
    assert ordinary is not None
    assert not _treatment(retail, SicknessWorker(), 183)
    assert _treatment(retail, SicknessWorker(), 184)
    assert not _treatment(ordinary, SicknessWorker(), 184)
    early = SicknessEpisode("early", _FIRST, _FIRST + timedelta(days=99))
    start = _FIRST + timedelta(days=200)
    later = SicknessEpisode("later", start, start + timedelta(days=100))
    counted = YearTreatment(
        retail, later, (early,), SicknessWorker(), lambda _: Decimal(1)
    )
    assert not counted.day(83, start + timedelta(days=82)).beyond_comporto
    assert counted.day(84, start + timedelta(days=83)).beyond_comporto
    seniority = SeniorityFact.since(_FIRST, SenioritySource.EMPLOYER_RECORDS)
    worker = SicknessWorker(seniority=seniority)
    anniversary = date(2031, 1, 1)
    cases = [(anniversary, True), (anniversary + timedelta(days=1), False)]
    for first, beyond in cases:
        episode = SicknessEpisode("retail", first, first + timedelta(days=200))
        case = YearTreatment(retail, episode, (), worker, lambda _: Decimal(1))
        assert case.day(184, first + timedelta(days=183)).beyond_comporto is beyond


def _month(
    episode: SicknessEpisode,
    category: WorkerCategory,
    month: int = 6,
    subsector: str | None = None,
) -> tuple[Decimal, Decimal, Decimal]:
    """Calculate an ordinary bundled payslip.

    Returns:
        INPS indemnity, employer integration and employer waiting pay.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 20),
            opening_state=PeriodState.zero(),
            employment=Employment(
                ccnl_id="tessile-smi",
                level_code="4",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_FIRST),
                seniority=SeniorityFact.since(_FIRST, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_rest_day=Weekday.SUNDAY,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            facts=PeriodFacts(
                regione="IT-25", comune_belfiore="A005", events=(episode,)
            ),
        )
    )
    return tuple(
        sum(
            (item.amount for item in result.pay_items if suffix in item.item_id),
            Decimal(0),
        )
        for suffix in ("_evt0_inps", "_evt0_intg", "_evt0_crnz")
    )  # type: ignore[return-value]


def test_retail_clerk_is_paid_by_the_selected_subsector() -> None:
    """Check the employer's retail facts select the six-month comporto.

    July follows 181 sick days of January to June, so after 2 July the
    retail clerk gets no more employer sick pay; an ordinary clerk still
    receives the contractual 50% after the first four months.
    """
    episode = SicknessEpisode("long", _FIRST, date(2026, 7, 31))
    retail = _month(episode, WorkerCategory.IMPIEGATO, 7, "retail_distribution")
    ordinary = _month(episode, WorkerCategory.IMPIEGATO, 7)
    assert retail[1] < ordinary[1]


def test_sickness_clerk_cig_reduced_hours() -> None:
    """Check Annex G p. 217: planned work keeps ordinary pay.

    Other hours are capped at net CIG coverage. Zero coverage is zero
    company top-up; on an indemnity-free clerk's 1-3 June 90.51 net corresponds
    to 100.00 gross at 9.49% worker contributions.
    """
    start, end = date(2026, 6, 1), date(2026, 6, 3)
    zero = SicknessEpisode("cig", start, end, wage_guarantee_net=Decimal(0))
    partial = SicknessEpisode("cig", start, end, wage_guarantee_net=Decimal("90.51"))
    assert sum(_month(zero, WorkerCategory.IMPIEGATO)[1:]) == Decimal(0)
    assert sum(_month(partial, WorkerCategory.IMPIEGATO)[1:]) == Decimal("100.00")


def test_sickness_hospitalised_worker_cig() -> None:
    """Check Annex G p. 218: a worker without dependants in hospital.

    INPS pays 2/5 of its usual sickness benefit, not 0; the employer makes
    up that difference, but no more than the net CIG coverage.
    """
    first, last = date(2026, 6, 1), date(2026, 6, 10)
    ordinary = SicknessEpisode("ill", first, last, has_dependants=False)
    hospital = SicknessEpisode(
        "ill",
        first,
        last,
        hospital_stays=((first, last),),
        has_dependants=False,
        wage_guarantee_net=Decimal(1800),
    )
    with_stay = _month(hospital, WorkerCategory.OPERAIO)
    without_stay = _month(ordinary, WorkerCategory.OPERAIO)
    assert with_stay[0] < without_stay[0]
    assert with_stay[1] > without_stay[1]
