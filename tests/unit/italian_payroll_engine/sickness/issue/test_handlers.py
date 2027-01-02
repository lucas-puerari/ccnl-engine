"""Sickness decision evidence and provisional notices."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.part_time.week.rules import READING
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.sickness.cumulation.results import CumulationReport
from italian_payroll_engine.sickness.day.annual.rules import JobState
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.issue import handlers
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms
from italian_payroll_engine.types import present

_START, _FIRST, _LAST = date(2026, 2, 27), date(2026, 3, 1), date(2026, 3, 2)
_EPISODE = SicknessEpisode("sample", _START, _LAST)
_PRIOR = SicknessEpisode("prior", date(2026, 2, 12), date(2026, 2, 14))
_PAY = EpisodePay(
    (
        SickDaySegment(
            _FIRST, _LAST, 4, SickDayKind.INDEMNIFIED, Decimal(".5"), Decimal(1)
        ),
    ),
    (Decimal(2),),
    inps=Decimal(100),
    integration=Decimal(90),
)


@pytest.fixture
def rules() -> SickPayRules:
    """Use monthly pay with indemnity coverage.

    Returns:
        The rules for a covered worker.
    """
    work = present(load_ccnl("metalmeccanico-federmeccanica").work_rules)
    return SickPayRules(load_sick_pay_rates(), True, present(work.sickness_rules))


@pytest.mark.parametrize(
    ("configured", "serious", "dates", "notified"),
    [
        (True, True, None, True),
        (True, True, (), True),
        (True, True, (_FIRST,), False),
        (True, False, None, False),
        (True, None, None, False),
        (False, True, None, False),
        (None, True, None, False),
    ],
)
def test_therapy_notice_only_requests_missing_certification_under_the_clause(
    rules: SickPayRules,
    configured: bool | None,
    serious: bool | None,
    dates: tuple[date, ...] | None,
    notified: bool,
) -> None:
    """The notice asks for certified dates without blocking payroll."""
    ccnl = rules.ccnl.model_copy(update={"post_inps_certified_days_only": configured})
    terms = SicknessTerms(
        rules=None if configured is None else replace(rules, ccnl=ccnl)
    )
    episode = replace(_EPISODE, serious_illness=serious, excluded_comporto_days=dates)
    notices = handlers.episode_window_notices(episode, _PAY, terms)
    if not notified:
        assert notices == ()
        return
    (notice,) = notices
    assert notice.code == "sickness_therapy_dates_unstated"
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.blocks is False
    assert notice.cause is IssueCause.CONDITION
    assert "SicknessEpisode.excluded_comporto_days" in notice.message


@pytest.mark.parametrize(
    ("relapse", "cover", "recognized", "cover_evidence", "recognition_evidence"),
    [
        (None, None, None, "none", "none"),
        ("prior", None, None, "none", "none"),
        (None, True, True, "true", "true"),
    ],
)
def test_decision_records_the_stated_episode_and_the_paid_part(
    rules: SickPayRules,
    relapse: str | None,
    cover: bool | None,
    recognized: bool | None,
    cover_evidence: str,
    recognition_evidence: str,
) -> None:
    """The episode starts in February; only 1-2 March and €190 are priced here."""
    episode = replace(_EPISODE, relapse_of=relapse, inps_recognized=recognized)
    quota = DailyQuota(
        DailyDivisorMethod.BY_26, Decimal(26), ordinary_days={_FIRST: (_FIRST,)}
    )
    source = present(rules.ccnl.provenance).location
    terms = SicknessTerms(
        quota=quota, source=source, rules=None if cover is None else rules
    )
    decision = handlers.episode_decision(episode, (_FIRST, _LAST), _PAY, terms, ())
    assert (decision.status, decision.reason_code) == (
        CalculationStatus.FINAL,
        "sickness_episode_paid",
    )
    assert (decision.source, decision.amount, decision.capability) == (
        source,
        Decimal(190),
        "sickness",
    )
    assert decision.inputs == {
        "episode_id": "sample",
        "started_on": "2026-02-27",
        "ended_on": "2026-03-02",
        "relapse_of": relapse or "none",
        "sick_from": "2026-03-01",
        "sick_until": "2026-03-02",
        "divisor_method": "by_26",
        "divisor": Decimal(26),
        "inps_cover": cover_evidence,
        "inps_recognized": recognition_evidence,
        "ordinary_deduction_reading": READING,
        "segments": (
            "2026-03-01..2026-03-02:indemnified:index=4:units=2:inps=0.5:worker=1"
        ),
        "absence": Decimal(0),
        "inps_indemnity": Decimal(100),
        "employer_integration": Decimal(90),
        "carenza_pay": Decimal(0),
        "inps_daily_base": "none",
    }


def test_decision_keeps_cumulation_counts_alongside_segment_and_pay_evidence(
    rules: SickPayRules,
) -> None:
    """Two prior days plus one waiting and one indemnified day make four."""
    first, last = date(2026, 3, 2), date(2026, 3, 3)
    prior = SicknessEpisode("prior", date(2026, 2, 23), date(2026, 2, 24))
    episode = SicknessEpisode("continued", first, last, relapse_of="prior")
    terms = SicknessTerms(rules=rules, history=SicknessHistory((prior,)))
    # Day three is paid by the employer. On day four INPS pays half of
    # the €50 daily base and the employer pays the other €25.
    waiting = SickDaySegment(
        first, first, 3, SickDayKind.CARENZA, Decimal(0), Decimal(1)
    )
    insured = SickDaySegment(
        last, last, 4, SickDayKind.INDEMNIFIED, Decimal("0.5"), Decimal(1)
    )
    report = CumulationReport(
        band=SicknessSeniorityBand(
            seniority_months_from=0, full_pay_days=122, comporto_days=183
        ),
        chain_days=4,
        window_days=4,
        reduced=False,
        seniority_reach=False,
        band_changes=False,
        history_reach=False,
        exemption_reach=False,
    )
    pay = EpisodePay(
        (waiting, insured),
        (Decimal(1), Decimal(1)),
        inps=Decimal(25),
        integration=Decimal(25),
        carenza=Decimal(50),
        inps_base=Decimal(50),
        report=report,
    )

    decision = handlers.episode_decision(episode, (first, last), pay, terms, ())

    assert decision.inputs["episode_id"] == "continued"
    assert decision.inputs["inps_daily_base"] == Decimal(50)
    assert decision.inputs["inps_indemnity"] == Decimal(25)
    assert decision.inputs["segments"] == (
        "2026-03-02..2026-03-02:carenza:index=3:units=1:inps=0:worker=1;"
        "2026-03-03..2026-03-03:indemnified:index=4:units=1:inps=0.5:worker=1"
    )
    assert decision.inputs["chain_days"] == Decimal(4)
    assert decision.inputs["window_days"] == Decimal(4)
    assert decision.inputs["band_seniority_months_from"] == Decimal(0)
    assert decision.inputs["band_full_pay_days"] == Decimal(122)
    assert decision.inputs["band_comporto_days"] == Decimal(183)


def test_decision_uses_worst_status_and_first_issue_code(rules: SickPayRules) -> None:
    """An incomplete treatment takes precedence over an earlier provisional issue."""
    issues = (
        CalculationIssue(
            "sickness_recognition_unknown",
            "INPS recognition is not stated.",
            CalculationStatus.PROVISIONAL,
            fact="inps_recognized",
            capability="sickness",
        ),
        CalculationIssue(
            "missing_fact",
            "The fund membership is not stated.",
            CalculationStatus.INCOMPLETE,
            fact="extra_legem_fund_member",
            capability="sickness",
        ),
    )

    decision = handlers.episode_decision(
        _EPISODE, (_FIRST, _LAST), _PAY, SicknessTerms(rules=rules), issues
    )

    assert decision.status is CalculationStatus.INCOMPLETE
    assert decision.reason_code == "sickness_recognition_unknown"


@pytest.mark.parametrize(
    ("direct", "advanced", "base", "expected"),
    [(True, 0, None, True), (False, 0, None, False), (False, 25, Decimal(50), False)],
)
def test_inps_base_is_needed_for_a_direct_payment_but_not_when_stated(
    rules: SickPayRules,
    direct: bool,
    advanced: int,
    base: Decimal | None,
    expected: bool,
) -> None:
    """A direct €25 indemnity need not go through the employer to need its base."""
    terms = SicknessTerms(rules=replace(rules, seasonal_direct=direct))
    pay = replace(_PAY, inps=Decimal(advanced), inps_base=base)
    issues = handlers.episode_issues(_EPISODE, pay, terms)
    codes = {i.code for i in issues}
    assert ("sickness_inps_base_unknown" in codes) is expected
    if expected:
        (issue,) = (i for i in issues if i.code == "sickness_inps_base_unknown")
        assert (issue.fact, issue.status, issue.capability) == (
            "inps_base",
            CalculationStatus.PROVISIONAL,
            "sickness",
        )


def test_episode_issues_keep_certificate_and_missing_term_fact(
    rules: SickPayRules, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A mixed payable and past-protection episode forwards both issue inputs."""
    over = replace(_PAY.segments[0], first=_LAST, kind=SickDayKind.BEYOND_COMPORTO)
    pay = replace(
        _PAY, segments=(_PAY.segments[0], over), units=(Decimal(1), Decimal(1))
    )
    terms = SicknessTerms(rules=rules)
    fixed = replace(terms, rules=replace(rules, fixed_term=True), fixed_term=True)
    mixed_pay = replace(
        pay,
        segments=(
            replace(_PAY.segments[0], last=_FIRST),
            replace(over, first_index=5, worker_rate=Decimal("0.5")),
        ),
    )
    actual = handlers.episode_issues(_EPISODE, mixed_pay, fixed)
    (prior_work,) = (
        i for i in actual if i.code == "sickness_fixed_term_prior_work_unknown"
    )
    assert (prior_work.fact, prior_work.status) == (
        "prior_worked_days",
        CalculationStatus.PROVISIONAL,
    )
    (past_limit,) = (i for i in actual if i.code == "sickness_beyond_comporto")
    assert past_limit.status is CalculationStatus.PROVISIONAL

    certificate = Mock(return_value=())
    monkeypatch.setattr(handlers, "_certificate_unstated", certificate)
    monkeypatch.setattr(
        handlers,
        "fixed_term_fact",
        Mock(return_value=("missing_term", "Fixture", "planned_months")),
    )
    issues = handlers.episode_issues(_EPISODE, pay, terms)
    certificate.assert_called_once_with(_EPISODE, terms)
    (issue,) = (i for i in issues if i.code == "missing_term")
    assert (issue.fact, issue.status, issue.capability) == (
        "planned_months",
        CalculationStatus.PROVISIONAL,
        "sickness",
    )


def test_episode_issues_include_unstated_hospital_dependants(
    rules: SickPayRules,
) -> None:
    """An INPS-paid hospital day needs dependants to determine its rate."""
    episode = replace(_EPISODE, hospital_stays=((_FIRST, _LAST),))
    pay = replace(_PAY, inps_base=Decimal(50))

    issues = handlers.episode_issues(episode, pay, SicknessTerms(rules=rules))

    (issue,) = (i for i in issues if i.code == "sickness_dependants_unknown")
    assert (issue.fact, issue.status, issue.blocks) == (
        "has_dependants",
        CalculationStatus.PROVISIONAL,
        False,
    )


def test_episode_restart_notice_cites_the_inps_annual_limit_rule(
    rules: SickPayRules,
) -> None:
    """An exhausted prior year and a suspended job leave the restart unpaid."""
    first, restart = date(2025, 5, 1), date(2026, 1, 1)
    episode = SicknessEpisode("continued", first, restart)
    segment = SickDaySegment(
        restart,
        restart,
        246,
        SickDayKind.BEYOND_COMPORTO,
        Decimal(0),
        Decimal(0),
        restart=JobState.SUSPENDED,
    )
    pay = EpisodePay((segment,), (Decimal(1),))

    issues = handlers.episode_issues(episode, pay, SicknessTerms(rules=rules))

    (issue,) = (i for i in issues if i.code == "sickness_inps_new_year_suspended")
    assert issue.source is not None
    assert issue.source.source_document.document_id == "inps-circolare-145-1993"


def test_episode_issues_include_a_continuous_comporto_notice(
    rules: SickPayRules,
) -> None:
    """A four-day unbroken absence passes a three-day continuous limit."""
    clause = rules.ccnl.model_copy(update={"continuous_comporto_days": 3})
    terms = SicknessTerms(rules=replace(rules, ccnl=clause))

    issues = handlers.episode_issues(_EPISODE, _PAY, terms)

    (issue,) = (i for i in issues if i.code == "sickness_continuous_comporto_passed")
    assert (issue.status, issue.blocks) == (CalculationStatus.PROVISIONAL, False)


@pytest.mark.parametrize(
    ("prior", "year", "expected"),
    [(180, 2026, True), (180, 2025, False), (None, 2026, False)],
)
def test_aggregate_episode_assumption_is_non_blocking(
    rules: SickPayRules, prior: int | None, year: int, expected: bool
) -> None:
    """An undated annual total only affects the calendar year it describes."""
    ccnl = rules.ccnl.model_copy(
        update={"post_inps_max_episodes": 2, "comporto_per_illness": True}
    )
    past = SicknessEpisode(
        "imported", date(year, 1, 1), date(year, 1, 1), prior_inps_days_in_year=prior
    )
    terms = SicknessTerms(
        history=SicknessHistory((past,)), rules=replace(rules, ccnl=ccnl)
    )
    found = handlers.episode_window_notices(_EPISODE, _PAY, terms)
    assert [(i.code, i.blocks) for i in found] == (
        [("sickness_annual_episodes_assumed", False)] if expected else []
    )


@pytest.mark.parametrize("per_illness", [True, False])
def test_window_notice_respects_an_intentional_per_illness_reading(
    rules: SickPayRules, per_illness: bool
) -> None:
    """A rule that counts each illness needs no notice about earlier episodes."""
    ccnl = rules.ccnl.model_copy(
        update={
            "comporto_windows": (),
            "comporto_calendar_year": False,
            "comporto_by_equity": False,
            "comporto_per_illness": per_illness,
        }
    )
    terms = SicknessTerms(
        history=SicknessHistory((_PRIOR,)), rules=replace(rules, ccnl=ccnl)
    )
    notices = handlers.episode_window_notices(_EPISODE, _PAY, terms)
    assert [i.code for i in notices] == (
        [] if per_illness else ["sickness_earlier_episodes_not_counted"]
    )
