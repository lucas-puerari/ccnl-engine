"""What the run of a work injury leaves open: a band of the CCNL, the category."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.injury.integration.rules import (
    injury_issues,
    worker_rules,
)
from italian_payroll_engine.absence.insured.injury.models import InjuryIntegrationBand
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.public.builders import context

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules

_ON = date(2026, 1, 9)


def _rules() -> InjuryRules:
    """Return the rules of Metalmeccanica artigianato, left open from day 151.

    Returns:
        The injury rules of the operai, with a point the text does not settle.
    """
    work = load_ccnl("metalmeccanico-artigianato").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    bands = (
        InjuryIntegrationBand(day_from=1, rate=Decimal(1)),
        InjuryIntegrationBand(day_from=151, rate=Decimal(1), open_point="a limit"),
    )
    return work.insured_absence.injury.model_copy(update={"integration_bands": bands})


@pytest.mark.parametrize("stated", [None, False])
def test_legacy_section_is_required_for_the_rate_and_holiday(
    stated: bool | None,
) -> None:
    """An unstated section leaves two distinct decisions open on Epiphany."""
    work = present(load_ccnl("logistica-trasporto-confetra").work_rules)
    rules = present(work.insured_absence)
    injury = present(rules.injury)
    holiday = SicknessHoliday(
        rate=Decimal(1),
        requires_legacy_section=True,
        provenance=present(injury.provenance),
    )
    employer = EmployerProfile(
        headcount=Headcount(20), legacy_section_applicable=stated
    )
    terms = replace(present(context().insured), rules=rules, employer=employer)
    day = date(2026, 1, 6)
    issues = injury_issues(
        injury.model_copy(update={"holiday": holiday}), terms, (day, day), day
    )
    assert [(i.code, i.fact, i.status, i.capability) for i in issues] == (
        [
            (
                "missing_fact",
                "legacy_section_applicable",
                CalculationStatus.INCOMPLETE,
                "workplace_injury",
            )
        ]
        * 2
        if stated is None
        else []
    )


def test_worker_rules_passes_seniority_as_of_the_injury() -> None:
    """Only the four completed months belong to the January 9 injury."""
    terms = replace(
        present(context().insured),
        seniority=SeniorityFact.since(
            date(2025, 8, 10), SenioritySource.EMPLOYER_RECORDS
        ),
    )
    rules = _rules()
    clause = Mock(spec=type(rules))
    clause.for_worker.return_value = rules
    worker_rules(clause, terms, _ON)
    clause.for_worker.assert_called_once_with(
        apprentice=terms.apprentice, seniority_months=4, category=terms.category
    )
