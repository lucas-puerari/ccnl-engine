"""The questions an episode raises about its rule, INPS and the year."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.issue.handlers import _inputs, episode_issues
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present

_FIRST, _LAST = date(2026, 3, 9), date(2026, 3, 13)
_EPISODE = SicknessEpisode("sample", _FIRST, _LAST)
_PAY = EpisodePay(
    (
        SickDaySegment(
            _FIRST, _LAST, 4, SickDayKind.INDEMNIFIED, Decimal("0.5"), Decimal(1)
        ),
    ),
    (Decimal(5),),
)


def _terms(
    ccnl_id: str = "commercio-confcommercio",
    *,
    regime: str | None = None,
    inps_cover: bool | None = True,
) -> SicknessTerms:
    work = present(load_ccnl(ccnl_id).work_rules)
    rules = SickPayRules(
        load_sick_pay_rates().for_regime(regime),
        inps_cover,
        present(work.sickness_rules),
    )
    return SicknessTerms(rules=rules, cover_fact="category")


def test_a_ccnl_without_a_daily_quota_cannot_pay_the_episode() -> None:
    """The sickness rule is there, the absence rule is not."""
    (issue,) = episode_issues(_EPISODE, None, _terms())

    assert issue.code == "sickness_daily_quota_missing"
    assert "work_rules.absence_rules" in issue.message
    assert (issue.status, issue.blocks) == (CalculationStatus.INCOMPLETE, True)


@pytest.mark.parametrize("cover", [None, True])
def test_an_unknown_inps_cover_asks_the_category(cover: bool | None) -> None:
    """Indemnified days whose payer is not known."""
    issues = episode_issues(_EPISODE, _PAY, _terms(inps_cover=cover))

    asked = [
        (i.fact, i.blocks) for i in issues if i.code == "sickness_inps_cover_unknown"
    ]
    assert asked == ([] if cover else [("category", True)])
    if cover is None:
        (issue,) = (i for i in issues if i.code == "sickness_inps_cover_unknown")
        assert issue.status is CalculationStatus.PROVISIONAL


@pytest.mark.parametrize("stated", [None, 39])
def test_show_business_asks_the_daily_contributions(stated: int | None) -> None:
    """INPS pays with 40 daily contributions."""
    episode = replace(_EPISODE, daily_contributions=stated)

    issues = episode_issues(episode, _PAY, _terms(regime="spettacolo"))

    asked = [
        (i.fact, i.blocks)
        for i in issues
        if i.code == "sickness_daily_contributions_unknown"
    ]
    assert asked == ([("daily_contributions", True)] if stated is None else [])
    if stated is None:
        (issue,) = (
            i for i in issues if i.code == "sickness_daily_contributions_unknown"
        )
        assert issue.status is CalculationStatus.PROVISIONAL


@pytest.mark.parametrize("known_from", [None, date(2026, 3, 1)])
def test_a_comporto_over_the_year_asks_from_when_it_is_known(
    known_from: date | None,
) -> None:
    """A history that starts in March may miss days that move the comporto."""
    terms = _terms("acconciatura-estetica-confartigianato")
    rules = replace(present(terms.rules), worker=SicknessWorker(known_from=known_from))

    issues = episode_issues(_EPISODE, _PAY, replace(terms, rules=rules))

    asked = [(i.fact, i.blocks) for i in issues if i.code == "sickness_history_unknown"]
    assert asked == ([("sickness_known_from", True)] if known_from else [])


@pytest.mark.parametrize("recognition", [None, True, False])
def test_episode_asks_for_the_florovivaisti_supplement_facts(
    recognition: bool | None,
) -> None:
    """The daily supplement needs recognition first, then the reference wage."""
    work = present(load_ccnl("operai-agricoli-florovivaisti").work_rules)
    clause = present(work.subsector_rules["florovivaisti"].sickness_rules)
    terms = SicknessTerms(rules=SickPayRules(load_sick_pay_rates(), True, clause))
    episode = replace(_EPISODE, inps_recognized=recognition)
    expected = {
        None: [("sickness_recognition_unknown", "inps_recognized")],
        True: [("sickness_reference_wage_unknown", "contractual_daily_wage_by_year")],
        False: [],
    }

    issues = episode_issues(episode, _PAY, terms)

    assert [
        (i.code, i.fact)
        for i in issues
        if i.code in {"sickness_recognition_unknown", "sickness_reference_wage_unknown"}
    ] == expected[recognition]


def test_episode_asks_for_recognition_of_the_bakery_additions() -> None:
    """The employer's additions to an indemnified day depend on recognition."""
    terms = _terms("panificazione-assipan")
    rules = present(terms.rules)
    rules = replace(rules, indemnity_additions=present(rules.ccnl.no_fund_additions))

    issues = episode_issues(_EPISODE, _PAY, replace(terms, rules=rules))

    (issue,) = (i for i in issues if i.code == "sickness_recognition_unknown")
    assert (issue.fact, issue.status) == (
        "inps_recognized",
        CalculationStatus.PROVISIONAL,
    )


def test_episode_asks_for_the_wage_used_by_the_cooperative_integration() -> None:
    """The agricultural cooperative owes a share of the contractual daily wage."""
    work = present(load_ccnl("cooperative-consorzi-agricoli").work_rules)
    clause = work.sickness_rules_by_category[WorkerCategory.OPERAIO]
    rules = SickPayRules(load_sick_pay_rates().for_regime("agricoltura"), True, clause)

    issues = episode_issues(_EPISODE, _PAY, SicknessTerms(rules=rules))

    (issue,) = (i for i in issues if i.code == "sickness_reference_wage_unknown")
    assert (issue.fact, issue.status) == (
        "contractual_daily_wage_by_year",
        CalculationStatus.PROVISIONAL,
    )


def test_the_reference_month_of_the_daily_wage_is_recorded() -> None:
    """Operai agricoli florovivaisti: 1 February of each year."""
    work = present(load_ccnl("operai-agricoli-florovivaisti").work_rules)
    clause = present(work.subsector_rules["florovivaisti"].sickness_rules)
    rules = SickPayRules(load_sick_pay_rates(), True, clause)

    inputs = _inputs(_EPISODE, (_FIRST, _LAST), None, SicknessTerms(rules=rules))

    assert inputs["employer_share_wage_reference"] == "02-01 each calendar year"
