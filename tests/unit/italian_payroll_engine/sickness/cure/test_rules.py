"""The terms a cycle of thermal cures is paid with, on the rules of Logistica."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.sickness.cure.rules import cure_terms
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.models import (
    FixedTermSickLimit,
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present

_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
    fixed_term=FixedTermSickLimit(short_work_days=30, paid_directly=True),
)
_ILLNESS = SicknessEpisode("S1", date(2026, 6, 8), date(2026, 6, 21))
_CURE = replace(_ILLNESS, thermal_cure=True)


def _terms() -> SicknessTerms:
    work = load_ccnl("logistica-trasporto-confetra").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    return SicknessTerms(
        rules=SickPayRules(_INPS, True, work.sickness_rules),
        history=SicknessHistory((_ILLNESS,)),
        rule="ccnl/x:work_rules.sickness_rules",
        thermal_cure=work.thermal_cure,
    )


def test_an_illness_keeps_its_terms() -> None:
    """Nothing changes, with or without a clause on the cures."""
    terms = _terms()
    assert cure_terms(terms, _ILLNESS) is terms
    bare = replace(terms, thermal_cure=None)
    assert cure_terms(bare, _ILLNESS) is bare


def test_a_ccnl_without_sickness_rules_keeps_its_terms() -> None:
    """The run refuses the episode itself, not for the cure."""
    terms = SicknessTerms()
    assert cure_terms(terms, _CURE) is terms


def test_the_cure_has_its_rate_and_no_history() -> None:
    """90% from the first day to the fourteenth, no count of the absences."""
    terms = _terms()
    work = present(
        load_ccnl("istituzioni-servizi-socio-assistenziali-anaste").work_rules
    )
    event_pay = present(present(work.sickness_rules).event_pay)
    pay_rules = present(terms.rules)
    ordinary = pay_rules.ccnl.model_copy(update={"event_pay": event_pay})
    terms = replace(terms, rules=replace(pay_rules, ccnl=ordinary))
    cured = cure_terms(terms, _CURE)
    assert cured.rules is not None
    ccnl = cured.rules.ccnl
    assert (ccnl.carenza_integration_rate, ccnl.full_pay_integration_rate) == (
        Decimal("0.90"),
        Decimal("0.90"),
    )
    assert (ccnl.max_duration_days, ccnl.cumulation, ccnl.event_pay) == (14, None, None)
    assert cured.history == SicknessHistory()
    assert cured.rule == "ccnl/x:work_rules.thermal_cure"
    assert terms.thermal_cure is not None
    assert ccnl.provenance is terms.thermal_cure.provenance
    assert cured.source is terms.thermal_cure.provenance.location
    assert cured.source is not None
    assert cured.rules.inps is _INPS


def test_a_ccnl_without_the_clause_refuses_the_cure() -> None:
    """The refusal names the feature, the day and what to do."""
    with pytest.raises(MissingRuleError, match="no sourced pay of the thermal") as e:
        cure_terms(replace(_terms(), thermal_cure=None), _CURE)
    assert (e.value.feature, e.value.as_of) == ("sickness", date(2026, 6, 8))
    assert e.value.remediation == (
        "State the absence without thermal_cure, or as unpaid."
    )
