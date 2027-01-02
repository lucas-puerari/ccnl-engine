"""Structured notices for sickness supplements and missing wage facts."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.fund.rules import fund_rules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.issue.daily_share import rules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue

_START, _END = date(2026, 12, 31), date(2027, 1, 1)
_EPISODE = SicknessEpisode("sample", _START, _END)
_PAY = EpisodePay(
    (
        SickDaySegment(
            _START,
            _END,
            4,
            SickDayKind.INDEMNIFIED,
            Decimal(".5"),
            Decimal(1),
            daily_share=Decimal(".25"),
        ),
    ),
    (Decimal(2),),
)


@pytest.fixture
def terms() -> SicknessTerms:
    """Set a daily supplement with a fixed-term clause and a recent hire.

    Returns:
        The terms for an episode crossing a reference year.
    """
    work = present(load_ccnl("operai-agricoli-florovivaisti").work_rules)
    clause = present(work.subsector_rules["florovivaisti"].sickness_rules)
    worker = SicknessWorker(hired_on=date(2026, 12, 1))
    return SicknessTerms(
        rules=SickPayRules(load_sick_pay_rates(), True, clause, worker=worker)
    )


def _assert_provisional(issue: CalculationIssue, code: str, fact: str) -> None:
    assert (issue.code, issue.fact, issue.status, issue.capability, issue.cause) == (
        code,
        fact,
        CalculationStatus.PROVISIONAL,
        "sickness",
        IssueCause.FACT,
    )


@pytest.mark.parametrize(
    ("rule_state", "recognition", "wages", "code", "fact", "message"),
    [
        ("no_rules", None, {}, None, None, None),
        ("no_daily_share", None, {}, None, None, None),
        (
            "daily_share",
            None,
            {},
            "sickness_recognition_unknown",
            "inps_recognized",
            (
                "Employer daily supplement requires INPS recognition; "
                "no supplement is paid without this fact"
            ),
        ),
        (
            "daily_share",
            True,
            {2026: Decimal(80)},
            "sickness_reference_wage_unknown",
            "contractual_daily_wage_by_year",
            (
                "Employer daily supplement requires the contractual daily wage "
                "on the reference date; no supplement is paid without it"
            ),
        ),
        ("daily_share", True, {2026: Decimal(80), 2027: Decimal(84)}, None, None, None),
        ("daily_share", False, {}, None, None, None),
    ],
)
def test_daily_share_needs_recognition_and_both_reference_years(
    terms: SicknessTerms,
    rule_state: str,
    recognition: bool | None,
    wages: dict[int, Decimal],
    code: str | None,
    fact: str | None,
    message: str | None,
) -> None:
    """December and January need separate wages if INPS recognizes the illness."""
    if rule_state == "no_rules":
        terms = replace(terms, rules=None)
    elif rule_state == "no_daily_share":
        pay_rules = present(terms.rules)
        clause, _ = fund_rules(pay_rules.ccnl, member=True)
        terms = replace(terms, rules=replace(pay_rules, ccnl=present(clause)))
    episode = replace(
        _EPISODE, inps_recognized=recognition, contractual_daily_wage_by_year=wages
    )
    issues = rules.daily_share_issues(episode, _PAY, terms)
    if code is None:
        assert issues == ()
    else:
        (issue,) = issues
        _assert_provisional(issue, code, present(fact))
        assert issue.message == message


@pytest.mark.parametrize("state", ["with_clause", "no_clause", "no_rules"])
def test_continuity_notice_only_for_a_fixed_term_share_with_a_clause(
    terms: SicknessTerms, state: str
) -> None:
    """Thirty elapsed days are fewer than 30 worked on a six-day week."""
    terms = replace(terms, fixed_term=True)
    clause = present(terms.rules)
    if state == "no_rules":
        terms = replace(terms, rules=None)
    elif state == "no_clause":
        terms = replace(
            terms,
            rules=replace(
                clause,
                ccnl=clause.ccnl.model_copy(update={"fixed_term_daily_share": None}),
            ),
        )
    issues = rules._continuity(_PAY, terms)
    if state == "with_clause":
        (issue,) = issues
        assert (issue.code, issue.capability, issue.blocks) == (
            "continuous_work_assumed",
            "sickness",
            False,
        )
    else:
        assert issues == ()


def test_contractual_wage_notice_is_specific_to_missing_paid_years(
    terms: SicknessTerms,
) -> None:
    """A 2026 wage cannot price the January day; both wages clear the notice."""
    pay_rules = present(terms.rules)
    clause = pay_rules.ccnl.model_copy(update={"reference_wage_base": True})
    terms = replace(terms, rules=replace(pay_rules, ccnl=clause))
    first_year = replace(_EPISODE, contractual_daily_wage_by_year={2026: Decimal(80)})
    (issue,) = rules.reference_issues(first_year, _PAY, terms)
    _assert_provisional(
        issue, "sickness_reference_wage_unknown", "contractual_daily_wage_by_year"
    )
    assert issue.message == (
        "The CCNL sickness treatment is a share of the contractual "
        "daily wage of each year; no integration is paid without it"
    )
    both = replace(
        first_year,
        contractual_daily_wage_by_year={2026: Decimal(80), 2027: Decimal(84)},
    )
    assert rules.reference_issues(both, _PAY, terms) == ()


def test_reference_issues_report_unstated_fund_membership() -> None:
    """Art. 12(c): an unstated cassa membership blocks a covered sickness day."""
    work = present(load_ccnl("cooperative-consorzi-agricoli").work_rules)
    clause, unstated = fund_rules(
        work.sickness_rules_by_category[WorkerCategory.OPERAIO], member=None
    )
    terms = SicknessTerms(
        rules=SickPayRules(load_sick_pay_rates(), True, present(clause)),
        fund_unstated=unstated,
    )
    segment = SickDaySegment(
        _START, _START, 1, SickDayKind.CARENZA, Decimal(0), Decimal(0)
    )
    pay = EpisodePay((segment,), (Decimal(1),))

    (issue,) = rules.reference_issues(replace(_EPISODE, ended_on=_START), pay, terms)

    assert (issue.code, issue.fact) == ("missing_fact", "extra_legem_fund_member")
    assert (issue.status, issue.capability, issue.blocks) == (
        CalculationStatus.INCOMPLETE,
        "sickness",
        True,
    )


@pytest.mark.parametrize("has_rules", [False, True])
def test_indemnity_without_an_employer_share_needs_no_recognition_fact(
    has_rules: bool,
) -> None:
    """An indemnified day alone does not trigger a question about recognition."""
    clause = present(
        present(load_ccnl("panificazione-assipan").work_rules).sickness_rules
    )
    terms = SicknessTerms(
        rules=SickPayRules(load_sick_pay_rates(), True, clause) if has_rules else None
    )

    assert rules.share_recognition_issues(_EPISODE, _PAY, terms) == ()


@pytest.mark.parametrize("supplement", ["fund_additions", "employer_share"])
def test_additions_need_a_recognition_fact(supplement: str) -> None:
    """An indemnified day with an additions rule needs a stated yes or no.

    Pubblici esercizi art. 250(3) also requires recognition for the 28% share.
    """
    if supplement == "employer_share":
        work = present(load_ccnl("pubblici-esercizi-fipe-angem").work_rules)
        clause = present(work.subsector_rules["stabilimenti_balneari"].sickness_rules)
        terms = SicknessTerms(rules=SickPayRules(load_sick_pay_rates(), True, clause))
    else:
        clause = present(
            present(load_ccnl("panificazione-assipan").work_rules).sickness_rules
        )
        terms = SicknessTerms(
            rules=SickPayRules(
                load_sick_pay_rates(),
                True,
                clause,
                indemnity_additions=present(clause.no_fund_additions),
            )
        )
    (issue,) = rules.share_recognition_issues(_EPISODE, _PAY, terms)
    _assert_provisional(issue, "sickness_recognition_unknown", "inps_recognized")
    assert issue.message == (
        "The employer share is due only when INPS recognizes the "
        "indemnity; no share is paid without this fact"
    )
    assert (
        rules.share_recognition_issues(
            replace(_EPISODE, inps_recognized=False), _PAY, terms
        )
        == ()
    )
