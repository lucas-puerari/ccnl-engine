"""The issue of a fixed-term contract whose length sets its sick pay."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from types import SimpleNamespace
from typing import cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sickness.cumulation.contract.rules import fixed_term_issues
from italian_payroll_engine.sickness.cumulation.results import CumulationReport
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_EPISODE = SicknessEpisode("a", date(2026, 3, 2), date(2026, 3, 5))
#: The days of a contract of one month: 6 of whole pay, 8 of comporto.
_WITHIN = CumulationReport(
    band=SicknessSeniorityBand(
        seniority_months_from=0, full_pay_days=122, comporto_days=183
    ),
    chain_days=6,
    window_days=8,
    reduced=False,
    seniority_reach=False,
    band_changes=False,
    history_reach=False,
    exemption_reach=False,
)


def _terms(slug: str, months: int | None = None) -> SicknessTerms:
    work = load_ccnl(slug).work_rules
    assert work is not None
    rules = SimpleNamespace(
        ccnl=work.sickness_rules, worker=SimpleNamespace(contract_months=months)
    )
    return SicknessTerms(fixed_term=True, rules=cast("SickPayRules", rules))


_METAL = "metalmeccanico-federmeccanica"


@pytest.mark.parametrize(
    ("chain", "window"),
    [pytest.param(7, 8, id="whole-pay"), pytest.param(6, 9, id="comporto")],
)
def test_the_length_is_asked_past_the_shortest_contract(
    chain: int, window: int
) -> None:
    """One day past either limit of a contract of one month."""
    report = replace(_WITHIN, chain_days=chain, window_days=window)
    (issue,) = fixed_term_issues(_EPISODE, report, _terms(_METAL))
    assert issue.code == "sickness_contract_months_unknown"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "planned_months"
    assert issue.capability == "sickness"
    assert issue.message.startswith("sickness episode 'a': the CCNL gives a short ")
    assert "FixedTerm.planned_months" in issue.message


def test_nothing_is_asked_within_the_shortest_contract() -> None:
    """No length could change the days paid."""
    assert fixed_term_issues(_EPISODE, _WITHIN, _terms(_METAL)) == ()


def test_nothing_is_asked_with_the_length() -> None:
    """The days are those of the contract."""
    long = replace(_WITHIN, chain_days=100, window_days=100)
    assert fixed_term_issues(_EPISODE, long, _terms(_METAL, 6)) == ()


def test_nothing_is_asked_of_a_permanent_contract() -> None:
    """The clause is of the fixed-term contracts."""
    terms = replace(_terms(_METAL), fixed_term=False)
    long = replace(_WITHIN, chain_days=100, window_days=100)
    assert fixed_term_issues(_EPISODE, long, terms) == ()


def test_another_scale_asks_its_own_fact() -> None:
    """Autoscuole takes a third of the contract and refuses without it."""
    long = replace(_WITHIN, chain_days=100, window_days=100)
    assert fixed_term_issues(_EPISODE, long, _terms("autoscuole-unasca")) == ()


@pytest.mark.parametrize(
    "terms",
    [
        pytest.param(_terms("metalmeccanico-confapi"), id="no-clause"),
        pytest.param(SicknessTerms(fixed_term=True), id="no-rules"),
    ],
)
def test_a_clause_not_in_the_bundle_is_a_rule_missing(terms: SicknessTerms) -> None:
    """At any day, with or without the length."""
    (issue,) = fixed_term_issues(_EPISODE, _WITHIN, terms)
    assert issue.code == "sickness_fixed_term_proportion"
    assert issue.capability == "sickness"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.RULE
    assert issue.fact is None
    assert issue.message == (
        "sickness episode 'a': the CCNL scales the full-pay and comporto days to "
        "the length of a fixed-term contract, which is not modelled"
    )


@pytest.mark.parametrize(
    ("months", "expected_facts"),
    [(None, ("planned_months",)), (3, ())],
    ids=["duration-unknown", "months-without-dates"],
)
def test_rounded_pay_requires_the_duration_but_not_the_expiry(
    months: int | None, expected_facts: tuple[str, ...]
) -> None:
    """Autostrade's rounded pay banks can use stated months without dates."""
    episode = SicknessEpisode("rounded", date(2026, 7, 6), date(2026, 7, 9))
    work = load_ccnl("autostrade-trafori").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    ccnl = work.sickness_rules.in_force(episode.started_on)
    assert ccnl.cumulation is not None
    report = replace(
        _WITHIN, band=ccnl.cumulation.bands[0], chain_days=4, window_days=4
    )
    worker = SicknessWorker(fixed_term=True, contract_months=months)
    rules = SickPayRules(load_sick_pay_rates(), True, ccnl, worker, fixed_term=True)
    terms = SicknessTerms(fixed_term=True, rules=rules)

    issues = fixed_term_issues(episode, report, terms)

    assert tuple(issue.fact for issue in issues) == expected_facts


@pytest.mark.parametrize(
    ("protection", "caps_term"),
    [
        pytest.param(object(), False, id="protection-alone"),
        pytest.param(None, True, id="paid-period-alone"),
    ],
)
def test_either_clause_of_the_term_asks_for_the_expiry(
    protection: object, *, caps_term: bool
) -> None:
    """A contract with no expiry known is asked for it, whichever the clause."""
    paid = SimpleNamespace(scale_by_contract=caps_term, term_caps_protection=False)
    cumulation = SimpleNamespace(
        scales_term=True,
        fixed_term_rounded_pay=None,
        fixed_term_paid_period=paid,
        fixed_term_protection_provenance=protection,
        fixed_term_proportion=None,
    )
    rules = SimpleNamespace(
        ccnl=SimpleNamespace(cumulation=cumulation),
        worker=SimpleNamespace(contract_days=lambda: None),
    )
    terms = SicknessTerms(fixed_term=True, rules=cast("SickPayRules", rules))

    (issue,) = fixed_term_issues(_EPISODE, _WITHIN, terms)

    assert (issue.code, issue.fact, issue.capability, issue.status) == (
        "sickness_contract_months_unknown",
        "planned_months",
        "sickness",
        CalculationStatus.PROVISIONAL,
    )
