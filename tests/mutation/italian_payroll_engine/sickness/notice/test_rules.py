"""The terms an illness of the notice is paid with, on the clause of Unimatica."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.models import (
    FixedTermSickLimit,
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.notice.rules import (
    episode_terms,
    notice_due,
    notice_issues,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
    fixed_term=FixedTermSickLimit(short_work_days=30, paid_directly=True),
)
_ILLNESS = SicknessEpisode("S1", date(2026, 6, 8), date(2026, 6, 21))
_NOTICE = replace(_ILLNESS, during_notice=True)
_HIRED, _END = date(2020, 1, 1), date(2026, 6, 30)


def _terms(ccnl: str = "informatica-pmi-unimatica") -> SicknessTerms:
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    return SicknessTerms(
        rules=SickPayRules(_INPS, True, work.sickness_rules),
        history=SicknessHistory((_ILLNESS,)),
        rule="ccnl/x:work_rules.sickness_rules",
        thermal_cure=work.thermal_cure,
        notice_sickness=work.notice_sickness,
        notice_due=True,
    )


def test_an_illness_of_the_notice_has_the_normal_pay() -> None:
    """Whole and gross, with no count; the history stays for the INPS days."""
    terms = _terms()
    assert terms.rules is not None
    ordinary = terms.rules.ccnl.model_copy(
        update={
            "carenza_integration_rate": Decimal(".5"),
            "full_pay_integration_rate": Decimal(".8"),
        }
    )
    terms = replace(terms, rules=replace(terms.rules, ccnl=ordinary))
    found = episode_terms(terms, _NOTICE)
    assert found.rules is not None
    ccnl = found.rules.ccnl
    rates = {ccnl.carenza_integration_rate, ccnl.full_pay_integration_rate}
    assert rates == {Decimal(1)}
    assert (ccnl.cumulation, ccnl.net_basis) == (None, False)
    assert ccnl.max_duration_days == 100_000
    assert found.history is terms.history
    assert found.rules.inps is _INPS
    assert found.rule == "ccnl/x:work_rules.notice_sickness"
    assert terms.notice_sickness is not None
    assert ccnl.provenance is terms.notice_sickness.provenance
    assert found.source is terms.notice_sickness.provenance.location
    assert found.source is not None


def test_no_day_of_the_notice_is_unpaid_by_its_number() -> None:
    """Comunicazione art. 62: no waiting days up to six days, 180 days, bands."""
    terms = _terms("comunicazione-artigianato-confartigianato")
    assert terms.rules is not None
    assert terms.rules.ccnl is not None
    limited = terms.rules.ccnl.model_copy(
        update={"integration_year_days": 180, "carenza_first_day_min_days": 7}
    )
    found = episode_terms(
        replace(terms, rules=replace(terms.rules, ccnl=limited)), _NOTICE
    )
    assert found.rules is not None
    kept = found.rules.ccnl
    assert kept is not None
    assert (kept.tiers, kept.day_bands) == ((), ())
    assert (kept.comporto_windows, kept.comporto_bands) == ((), ())
    assert (kept.carenza_min_days, kept.carenza_by_event) == (None, None)
    assert kept.carenza_first_day_min_days is None
    assert kept.integration_year_days is None


def test_any_other_illness_keeps_its_terms() -> None:
    """Not of the notice, unstated, or without the clause or the rules."""
    terms = _terms()
    assert episode_terms(terms, _ILLNESS) is terms
    assert episode_terms(terms, replace(_ILLNESS, during_notice=False)) is terms
    bare = replace(terms, notice_sickness=None)
    assert episode_terms(bare, _NOTICE) is bare
    empty = replace(terms, rules=None)
    assert episode_terms(empty, _NOTICE) is empty


def test_a_thermal_cure_has_its_own_terms() -> None:
    """The rate of the cure, and no question on the notice."""
    terms = _terms("logistica-trasporto-confetra")
    cure = replace(_ILLNESS, thermal_cure=True)
    found = episode_terms(terms, cure)
    assert found.rule == "ccnl/x:work_rules.thermal_cure"
    assert notice_issues(cure, _terms()) == ()


@pytest.mark.parametrize(
    ("period", "due"),
    [
        (None, False),
        (EmploymentPeriod(_HIRED), False),
        (EmploymentPeriod(_HIRED, _END, TerminationCause.DISMISSAL), True),
        (EmploymentPeriod(_HIRED, _END, TerminationCause.RESIGNATION), True),
        (EmploymentPeriod(_HIRED, _END, TerminationCause.DEATH), False),
        (
            EmploymentPeriod(_HIRED, _END, TerminationCause.DISMISSAL, just_cause=True),
            False,
        ),
        (
            EmploymentPeriod(
                _HIRED, _END, TerminationCause.DISMISSAL, just_cause=False
            ),
            True,
        ),
    ],
    ids=["none", "open", "dismissed", "resigned", "death", "just-cause", "no-cause"],
)
def test_the_ends_that_open_a_notice(
    period: EmploymentPeriod | None, *, due: bool
) -> None:
    """A dismissal and a resignation, not for a just cause."""
    assert notice_due(period) is due


def test_the_run_asks_for_the_fact() -> None:
    """Only with the clause, an end that opens a notice and no answer."""
    terms = _terms()
    (issue,) = notice_issues(_ILLNESS, terms)
    assert issue.code == "sickness_during_notice_unstated"
    assert issue.fact == "during_notice"
    assert issue.capability == "sickness"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.FACT
    assert issue.blocks is False
    assert issue.message == (
        "sickness episode 'S1': the employment ends and the CCNL pays an illness "
        "that starts while the notice is worked at the normal pay less the INPS "
        "indemnity; the run pays the ordinary sick pay; state "
        "SicknessEpisode.during_notice"
    )
    assert notice_issues(_NOTICE, terms) == ()
    assert notice_issues(replace(_ILLNESS, during_notice=False), terms) == ()
    assert notice_issues(_ILLNESS, replace(terms, notice_due=False)) == ()
    assert notice_issues(_ILLNESS, replace(terms, notice_sickness=None)) == ()
