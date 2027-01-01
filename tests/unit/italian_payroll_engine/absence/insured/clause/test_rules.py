"""Direct checks of insurance clauses selected for a run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.clause import rules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules


@pytest.fixture
def clauses() -> InsuredAbsenceRules:
    """Use the bundle that distinguishes the legacy injury rules.

    Returns:
        The insured terms of the agreement.
    """
    work = load_ccnl("logistica-trasporto-confetra").work_rules
    assert work is not None
    assert work.insured_absence is not None
    return work.insured_absence


@pytest.mark.parametrize(
    ("section", "available", "legacy"),
    [
        (True, True, True),
        (False, True, False),
        (None, True, False),
        (True, False, False),
    ],
)
def test_only_the_legacy_employer_uses_the_alternate_clause(
    clauses: InsuredAbsenceRules,
    *,
    section: bool | None,
    available: bool,
    legacy: bool,
) -> None:
    """Keep the other insured clauses and do not mutate the source."""
    employer = EmployerProfile(
        headcount=Headcount(20), legacy_section_applicable=section
    )
    terms = (
        clauses
        if available
        else clauses.model_copy(update={"legacy_section_injury": None})
    )
    found = rules.of_section(terms, employer)
    assert rules.of_section(None, employer) is None
    if legacy:
        assert terms.legacy_section_injury is not None
        assert found is not None
        assert found.injury is terms.legacy_section_injury
        assert found.model_copy(update={"injury": terms.injury}) == terms
        assert clauses.injury is not found.injury
    else:
        assert found is terms


@pytest.mark.parametrize("mode", ["target", "no_injury", "no_clauses"])
def test_injury_holiday_delegation(
    clauses: InsuredAbsenceRules, monkeypatch: pytest.MonkeyPatch, mode: str
) -> None:
    """Use the selected injury target rather than the standard run calendar."""
    ctx = build_context(_req(11), bundled_repository(), bundled_policies())
    assert clauses.injury is not None
    target = SicknessHoliday(
        rate=Decimal(1),
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING, note="test"),
    )
    injury = clauses.injury.model_copy(update={"holiday": target})
    chosen = (
        None
        if mode == "no_clauses"
        else clauses.model_copy(update={"injury": None})
        if mode == "no_injury"
        else clauses.model_copy(update={"injury": injury})
    )
    sundays = Mock(return_value=frozenset({date(2026, 11, 1)}))
    monkeypatch.setattr(rules, "worked_sundays", sundays)
    found = rules.injury_sundays(ctx, chosen)
    if mode == "target":
        assert found == frozenset({date(2026, 11, 1)})
        sundays.assert_called_once_with(ctx, target)
    else:
        assert found == frozenset()
        sundays.assert_not_called()


@pytest.mark.parametrize("mode", ["missing", "empty", "category"])
def test_category_flag_depends_on_the_category_table(mode: str) -> None:
    """An ordinary injury clause does not imply a category split."""
    work = load_ccnl("metalmeccanico-artigianato").work_rules
    assert work is not None
    assert work.injury_rules_by_category
    configured = (
        None
        if mode == "missing"
        else work.model_copy(update={"injury_rules_by_category": {}})
        if mode == "empty"
        else work
    )
    assert rules.injury_by_category(configured) is (mode == "category")
