"""Direct checks of conditions that can change contractual sickness pay."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.issue.condition import rules
from italian_payroll_engine.sickness.issue.probation.rules import Probation
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.owed.models import OwedSickPay
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from tests.mutation.italian_payroll_engine.sickness.day.condition import (
    test_condition as cases,
)

_FIRST, _LAST = date(2026, 3, 10), date(2026, 3, 12)
_EARLIER = SicknessEpisode("earlier", date(2026, 2, 1), date(2026, 2, 2))
_HOSPITAL = (
    "sickness_hospital_stays_unknown",
    "hospital_stays",
    CalculationStatus.PROVISIONAL,
    IssueCause.FACT,
    True,
)
_SERVICE = (
    "sickness_service_unknown",
    None,
    CalculationStatus.PROVISIONAL,
    IssueCause.CONDITION,
    True,
)
_PROBATION = (
    "sickness_probation_unknown",
    "probation_until",
    CalculationStatus.PROVISIONAL,
    IssueCause.FACT,
    True,
)
_EXTENSION = (
    "sickness_probation_extension_unknown",
    None,
    CalculationStatus.FINAL,
    IssueCause.CONDITION,
    False,
)
_WAGE = (
    "sickness_wage_guarantee_not_stated",
    None,
    CalculationStatus.FINAL,
    IssueCause.CONDITION,
    False,
)


def _fixtures(mode: str) -> tuple[SicknessTerms, SicknessEpisode]:
    """Set up the policy and facts that exercise one issue combination.

    Returns:
        The terms and episode for the named case.
    """
    after_date = mode in {"covered_by_probation", "crosses_probation"}
    until = (
        _LAST
        if mode in {"covered_by_probation", "scope_off"}
        else date(2026, 3, 11)
        if after_date
        else None
    )
    sick = cases._rules(
        None if mode == "no_entitlement" else cases._THREE_MONTHS,
        probation=until,
        hired=date(2020, 1, 1) if after_date else None,
    )
    owed = (
        None
        if mode == "no_owed"
        else OwedSickPay(
            wage_guarantee_share=None if mode == "no_entitlement" else Decimal(".75")
        )
    )
    ccnl = sick.ccnl.model_copy(
        update={
            "owed": owed,
            "after_probation": mode != "scope_off",
            "hospital_employer_share": None if mode == "no_rate" else Decimal(".6"),
        }
    )
    sick = replace(sick, ccnl=ccnl)
    terms = SicknessTerms(
        rules=None if mode == "no_rules" else sick, history=SicknessHistory((_EARLIER,))
    )
    episode = SicknessEpisode(
        "test",
        _FIRST,
        _LAST,
        hospital_stays=() if mode == "known_stays" else None,
        in_wage_guarantee=False
        if after_date or mode in {"scope_off", "no_rate"}
        else None,
    )
    return terms, episode


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("all", (_HOSPITAL, _SERVICE, _PROBATION, _WAGE)),
        ("insurer_only", (_HOSPITAL, _PROBATION, _WAGE)),
        ("known_stays", (_WAGE,)),
        ("covered_by_probation", ()),
        ("crosses_probation", (_HOSPITAL,)),
        ("scope_off", (_HOSPITAL, _SERVICE)),
        ("no_rules", ()),
        ("no_days", ()),
        ("fixed_limit", ()),
        ("comporto", ()),
        ("no_entitlement", (_HOSPITAL, _PROBATION)),
        ("no_rate", (_SERVICE, _PROBATION)),
        ("no_owed", (_HOSPITAL, _SERVICE, _PROBATION)),
    ],
)
def test_only_facts_material_to_open_days_are_asked(
    mode: str,
    expected: tuple[tuple[str, str | None, CalculationStatus, IssueCause, bool], ...],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Unknown and known-empty hospital facts differ even if pay rates coincide."""
    terms, episode = _fixtures(mode)
    kind = {
        "fixed_limit": SickDayKind.FIXED_TERM_LIMIT,
        "comporto": SickDayKind.BEYOND_COMPORTO,
    }.get(mode, SickDayKind.INDEMNIFIED)
    segment = SickDaySegment(
        _FIRST,
        _LAST,
        1,
        kind,
        Decimal(".5"),
        Decimal(".5") if mode in {"insurer_only", "known_stays"} else Decimal(".8"),
    )
    probation = Mock(return_value=Probation.POSSIBLE)
    monkeypatch.setattr(rules, "probation_at", probation)
    issues = rules.condition_issues(
        episode, terms, () if mode == "no_days" else (segment,)
    )
    assert (
        tuple(
            (issue.code, issue.fact, issue.status, issue.cause, issue.blocks)
            for issue in issues
        )
        == expected
    )
    assert all(issue.capability == "sickness" for issue in issues)
    if _PROBATION in expected:
        assert terms.rules is not None
        probation.assert_called_once_with(terms.rules.worker, _FIRST, (_EARLIER,))
    else:
        probation.assert_not_called()


@pytest.mark.parametrize(
    ("state", "expected"),
    [(Probation.OVER, ()), (Probation.IF_EXTENDED, (_EXTENSION,))],
)
def test_a_possible_extension_is_not_a_blocking_fact(
    state: Probation,
    expected: tuple[tuple[str, str | None, CalculationStatus, IssueCause, bool], ...],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Do not ask as a blocker once the ordinary maximum has passed."""
    sick = cases._rules()
    terms = SicknessTerms(rules=sick)
    event = SicknessEpisode("test", _FIRST, _LAST, hospital_stays=())
    segment = SickDaySegment(
        _FIRST, _LAST, 1, SickDayKind.INDEMNIFIED, Decimal(".5"), Decimal(".8")
    )
    monkeypatch.setattr(rules, "probation_at", Mock(return_value=state))
    issues = rules.condition_issues(event, terms, (segment,))
    assert all(issue.capability == "sickness" for issue in issues)
    assert (
        tuple(
            (issue.code, issue.fact, issue.status, issue.cause, issue.blocks)
            for issue in issues
        )
        == expected
    )
