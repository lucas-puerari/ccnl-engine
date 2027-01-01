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
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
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


@pytest.mark.parametrize("relapse", [None, "prior"])
def test_decision_records_the_stated_episode_and_the_paid_part(
    rules: SickPayRules, relapse: str | None
) -> None:
    """The episode starts in February; only 1-2 March and €190 are priced here."""
    episode = replace(_EPISODE, relapse_of=relapse)
    quota = DailyQuota(
        DailyDivisorMethod.BY_26, Decimal(26), ordinary_days={_FIRST: (_FIRST,)}
    )
    source = present(rules.ccnl.provenance).location
    terms = SicknessTerms(quota=quota, source=source)
    decision = handlers.episode_decision(episode, (_FIRST, _LAST), _PAY, terms, ())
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
        "inps_cover": "none",
        "inps_recognized": "none",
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
