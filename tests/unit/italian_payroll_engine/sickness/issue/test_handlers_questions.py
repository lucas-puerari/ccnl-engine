"""The questions an episode raises about its rule, INPS and the year."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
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


def _codes(terms: SicknessTerms, episode: SicknessEpisode = _EPISODE) -> list[str]:
    return [issue.code for issue in episode_issues(episode, _PAY, terms)]


def test_a_ccnl_without_a_daily_quota_cannot_pay_the_episode() -> None:
    """The sickness rule is there, the absence rule is not."""
    (issue,) = episode_issues(_EPISODE, None, _terms())

    assert issue.code == "sickness_daily_quota_missing"
    assert "work_rules.absence_rules" in issue.message
    assert issue.status is CalculationStatus.INCOMPLETE


@pytest.mark.parametrize("cover", [None, True])
def test_an_unknown_inps_cover_asks_the_category(cover: bool | None) -> None:
    """Indemnified days whose payer is not known."""
    issues = episode_issues(_EPISODE, _PAY, _terms(inps_cover=cover))

    asked = [i.fact for i in issues if i.code == "sickness_inps_cover_unknown"]
    assert asked == ([] if cover else ["category"])


@pytest.mark.parametrize("stated", [None, 39])
def test_show_business_asks_the_daily_contributions(stated: int | None) -> None:
    """INPS pays with 40 daily contributions."""
    episode = replace(_EPISODE, daily_contributions=stated)

    codes = _codes(_terms(regime="spettacolo"), episode)

    assert ("sickness_daily_contributions_unknown" in codes) is (stated is None)


@pytest.mark.parametrize("known_from", [None, date(2026, 3, 1)])
def test_a_comporto_over_the_year_asks_from_when_it_is_known(
    known_from: date | None,
) -> None:
    """A history that starts in March may miss days that move the comporto."""
    terms = _terms("acconciatura-estetica-confartigianato")
    rules = replace(present(terms.rules), worker=SicknessWorker(known_from=known_from))

    codes = _codes(replace(terms, rules=rules))

    assert ("sickness_history_unknown" in codes) is (known_from is not None)


def test_the_reference_month_of_the_daily_wage_is_recorded() -> None:
    """Operai agricoli florovivaisti: 1 February of each year."""
    work = present(load_ccnl("operai-agricoli-florovivaisti").work_rules)
    clause = present(work.subsector_rules["florovivaisti"].sickness_rules)
    rules = SickPayRules(load_sick_pay_rates(), True, clause)

    inputs = _inputs(_EPISODE, (_FIRST, _LAST), None, SicknessTerms(rules=rules))

    assert inputs["employer_share_wage_reference"] == "02-01 each calendar year"
