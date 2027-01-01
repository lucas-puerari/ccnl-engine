"""The days of work a fixed-term episode is missing."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.agricultural.inputs import AgriculturalDays
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.issue.rules import fixed_term_fact
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present

_EPISODE = SicknessEpisode("sample", date(2026, 3, 9), date(2026, 3, 13))


def _rules(
    regime: str | None = None, ccnl_id: str = "commercio-confcommercio"
) -> SickPayRules:
    work = present(load_ccnl(ccnl_id).work_rules)
    return SickPayRules(
        load_sick_pay_rates().for_regime(regime),
        True,
        present(work.sickness_rules),
        fixed_term=True,
    )


def test_a_permanent_contract_lacks_nothing() -> None:
    """Neither do the rules of a CCNL that are not there."""
    assert fixed_term_fact(_EPISODE, replace(_rules(), fixed_term=False)) is None
    assert fixed_term_fact(_EPISODE, None) is None


@pytest.mark.parametrize(
    ("ccnl_id", "meanwhile"),
    [
        ("commercio-confcommercio", "the days are paid without that limit"),
        # A CCNL with a minimum paid period for fixed-term contracts.
        ("sanita-aran", "only the minimum paid days are counted meanwhile"),
    ],
)
def test_the_issue_says_what_is_paid_meanwhile(ccnl_id: str, meanwhile: str) -> None:
    """The minimum paid days, where the CCNL has them."""
    fact = fixed_term_fact(_EPISODE, _rules(ccnl_id=ccnl_id))

    assert fact is not None
    assert fact[1].endswith(f"state prior_worked_days, {meanwhile}")


def test_the_prior_worked_days_are_asked_until_stated() -> None:
    """D.L. 463/1983 art. 5."""
    fact = fixed_term_fact(_EPISODE, _rules())

    assert fact is not None
    assert (fact[0], fact[2]) == (
        "sickness_fixed_term_prior_work_unknown",
        "prior_worked_days",
    )
    assert "the 12 months before" in fact[1]
    stated = replace(_EPISODE, prior_worked_days=0)
    assert fixed_term_fact(stated, _rules()) is None


@pytest.mark.parametrize("stated", [False, True])
def test_a_farm_worker_is_asked_the_days_of_the_elenchi(stated: bool) -> None:
    """INPS pays an operaio agricolo directly."""
    rules = _rules("agricoltura")
    assert rules.paid_directly
    episode = _EPISODE
    if stated:
        episode = replace(_EPISODE, agricultural_days=AgriculturalDays(60, 0))

    fact = fixed_term_fact(episode, rules)

    assert (fact is None) is stated
    if fact is not None:
        assert (fact[0], fact[2]) == (
            "sickness_agricultural_days_unknown",
            "agricultural_days",
        )
