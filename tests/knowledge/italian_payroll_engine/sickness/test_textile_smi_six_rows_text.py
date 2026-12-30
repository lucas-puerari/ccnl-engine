"""SMI signed clauses: Art. 29 p. 43, Protocollo 5 pp. 183-184, Annex G pp. 217-218.

The renewal table p. 37 prints VP1 2,156.91 and VP2 2,033.07 from
January 2027; its January 2026 cells cannot be read with certainty.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    Weekday,
    WorkPattern,
)
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.owed.rules import kept_share

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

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


def test_vertical_part_time_scales_both_comporto_and_window() -> None:
    """Art. 40 B p. 61: half of 394 days = 197; half of 909 = 454.

    At half of full-time hours the first unpaid day is 198; an old illness
    455 days before the new one is outside the shortened lookback.
    """
    assert _WORK is not None
    rules = _WORK.sickness_rules
    assert rules is not None
    pattern = WorkPattern(months=frozenset(range(1, 7)))
    worker = SicknessWorker(work_pattern=pattern, week_days=5, hours_share=Decimal(1))
    assert not _treatment(rules, worker, 197)
    assert _treatment(rules, worker, 198)
    start = date(2026, 6, 1)
    old = SicknessEpisode(
        "old", start - timedelta(days=555), start - timedelta(days=455)
    )
    new = SicknessEpisode("new", start, start + timedelta(days=196))
    count = YearTreatment(rules, new, (old,), worker, lambda _: Decimal(1))
    assert count.window is not None
    assert count.window.window_days == 454
    assert not count.day(197, new.ended_on).beyond_comporto
    with pytest.raises(InvalidInputError, match="vertical hours"):
        _treatment(
            rules,
            SicknessWorker(work_pattern=pattern, week_days=5, hours_share=Decimal(0)),
            1,
        )
    with pytest.raises(InvalidInputError, match="vertical hours"):
        _treatment(
            rules,
            SicknessWorker(work_pattern=pattern, week_days=5, hours_share=Decimal(3)),
            1,
        )
    assert not _treatment(rules, SicknessWorker(), 198)
    assert not _treatment(
        rules, SicknessWorker(week_days=5, hours_share=Decimal("0.5")), 198
    )
    windows = (rules.comporto_windows[0].model_copy(update={"window_days": None}),)
    broken = rules.model_copy(update={"comporto_windows": windows})
    with pytest.raises(InvalidInputError, match="day-based window"):
        _treatment(broken, worker, 1)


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


def test_the_fixed_term_limit_holds_in_retail_and_for_every_role() -> None:
    """Art. 29 p. 43 has no exception: 6 months x 30 / 3 = 60 days everywhere.

    Protocollo 5 p. 183 derogates from art. 62 B only, the cotton rules of
    p. 171 change the first three days only.
    """
    assert _WORK is not None
    retail = _WORK.subsector_rules["retail_distribution"]
    assert retail.sickness_rules is not None
    every = (
        retail.sickness_rules,
        *retail.sickness_rules_by_category.values(),
        *_WORK.sickness_rules_by_category.values(),
        *_WORK.sickness_rules_by_role.values(),
    )
    worker = SicknessWorker(fixed_term=True, contract_months=6)
    for rules in every:
        assert not _treatment(rules, worker, 60)
        assert _treatment(rules, worker, 61)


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


def test_missed_medical_check_ends_employer_sick_pay() -> None:
    """Art. 62 A p. 78: the missed visit loses contractual pay from that day.

    On 1-3 June a level 4 clerk's three waiting days are at 100%; a check
    missed on 2 June leaves only 1/26 of EUR 1,938.95 = EUR 74.58.
    """
    first, last = date(2026, 6, 1), date(2026, 6, 3)
    ordinary = _month(SicknessEpisode("ill", first, last), WorkerCategory.IMPIEGATO)
    missed = _month(
        SicknessEpisode("ill", first, last, missed_check_on=date(2026, 6, 2)),
        WorkerCategory.IMPIEGATO,
    )
    assert missed[0] == ordinary[0] == Decimal(0)
    assert missed[1] == ordinary[1] == Decimal(0)
    assert missed[2] == Decimal("74.58")
    assert ordinary[2] == Decimal("223.73")
    later = date(2026, 6, 5)
    insured = _month(SicknessEpisode("ill", first, later), WorkerCategory.OPERAIO)
    checked = _month(
        SicknessEpisode("ill", first, later, missed_check_on=date(2026, 6, 2)),
        WorkerCategory.OPERAIO,
    )
    assert checked[0] == insured[0]  # the CCNL removes only employer sick pay
    assert sum(checked[1:]) < sum(insured[1:])
    assert _WORK is not None
    rules = _WORK.sickness_rules
    assert rules is not None
    owed = rules.owed
    assert owed is not None
    episode = SicknessEpisode("ill", first, last, missed_check_on=date(2026, 6, 2))
    assert kept_share(episode, owed, 1, first) == Decimal(1)
    assert kept_share(episode, owed, 2, date(2026, 6, 2)) == Decimal(0)
    hospital = SicknessEpisode(
        "ill",
        first,
        last,
        missed_check_on=date(2026, 6, 2),
        hospital_stays=((date(2026, 6, 3), last),),
    )
    assert kept_share(hospital, owed, 3, last) == Decimal(1)
    with pytest.raises(MissingRuleError):
        kept_share(episode, None, 2, date(2026, 6, 2))


def test_worker_reduced_hours_cig_caps_only_reduced_hours() -> None:
    """Annex G pp. 216-217: planned work stays whole, CIG hours capped.

    Level 4: two planned days have net value 2 x 1,938.95 / 26 x 90.51%
    = EUR 135.00; one day's stated CIG cover is EUR 30.00 net. On three
    waiting days INPS sickness pays zero; the employer owes the gross of
    EUR 165.00 net at 90.51%, EUR 182.30, not EUR 223.73.
    """
    first, last = date(2026, 6, 1), date(2026, 6, 3)
    full = _month(SicknessEpisode("ill", first, last), WorkerCategory.OPERAIO)
    reduced = _month(
        SicknessEpisode("ill", first, last, wage_guarantee_net=Decimal("165.00")),
        WorkerCategory.OPERAIO,
    )
    assert full[0] == reduced[0] == Decimal(0)
    assert sum(full[1:]) == Decimal("223.73")
    assert sum(reduced[1:]) == Decimal("182.30")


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
