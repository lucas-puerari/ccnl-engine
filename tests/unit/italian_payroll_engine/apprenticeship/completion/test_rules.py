"""Completion validates the cohort and identifies missing dating facts."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.apprenticeship.completion.rules import training_end
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import MissingRequiredFactError


def test_old_cohort_requires_a_named_track_before_completion() -> None:
    """Edilizia PMI contracts before April 2024 need the earlier track named."""
    ccnl = load_ccnl("edilizia-pmi-confapi-aniem")
    with pytest.raises(MissingRequiredFactError) as caught:
        training_end(ccnl, ccnl.level_by_code("2"), Apprentice(30), date(2024, 3, 31))
    assert caught.value.feature == "apprenticeship"


def test_missing_hire_date_identifies_the_affected_ruleset_and_feature() -> None:
    """After 36 months, a start date is needed to date the Assofarm end."""
    ccnl = load_ccnl("farmacie-municipalizzate-assofarm")
    with pytest.raises(MissingRequiredFactError) as caught:
        training_end(
            ccnl, ccnl.level_by_code("4"), Apprentice(36, suspension_days=()), None
        )
    assert caught.value.feature == "base_salary"
    assert caught.value.ruleset == "farmacie-municipalizzate-assofarm"
    assert caught.value.remediation == (
        "State Employment.employment_period or Apprentice.training_ends_on."
    )


def test_missing_suspensions_identify_the_facts_needed() -> None:
    """Assofarm extends training for qualifying suspensions, which must be known."""
    ccnl = load_ccnl("farmacie-municipalizzate-assofarm")
    with pytest.raises(MissingRequiredFactError) as caught:
        training_end(ccnl, ccnl.level_by_code("4"), Apprentice(36), date(2023, 1, 1))
    assert caught.value.feature == "base_salary"
    assert caught.value.remediation == (
        "State Apprentice.training_ends_on or Apprentice.suspension_days."
    )


def test_a_track_without_a_suspension_rule_ends_after_its_months() -> None:
    """36 months from 1 January 2023 end on 31 December 2025, absences or not."""
    ccnl = load_ccnl("metalmeccanico-confimi-pmi")
    apprentice = Apprentice(36, suspension_days=(90,))

    end = training_end(ccnl, ccnl.level_by_code("3"), apprentice, date(2023, 1, 1))

    assert end == date(2025, 12, 31)
