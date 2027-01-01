"""An injury can need both the employer's section and its holiday treatment."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.injury.integration.rules import (
    injury_issues,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)


@pytest.mark.parametrize("legacy", [None, False, True])
def test_legacy_section_fact_is_needed_for_holiday_and_injury_rate(
    *, legacy: bool | None
) -> None:
    """An unstated legacy section leaves both rules open on Epiphany."""
    req = replace(
        _req(1, slug="logistica-trasporto-confetra", level="3"),
        employer=EmployerProfile(
            headcount=Headcount(20), legacy_section_applicable=legacy
        ),
    )
    terms = present(event_context(req).insured)
    clause = present(present(terms.rules).injury)
    holiday = SicknessHoliday(
        rate=Decimal(1),
        requires_legacy_section=True,
        provenance=present(clause.provenance),
    )
    day = date(2026, 1, 6)
    issues = injury_issues(
        clause.model_copy(update={"holiday": holiday}), terms, (day, day), day
    )
    legacy_issues = [i for i in issues if i.fact == "legacy_section_applicable"]
    assert [(i.code, i.status, i.capability, i.blocks) for i in legacy_issues] == (
        [("missing_fact", CalculationStatus.INCOMPLETE, "workplace_injury", True)] * 2
        if legacy is None
        else []
    )
    if legacy is None:
        holiday_issue, rate_issue = legacy_issues
        assert "holiday" in holiday_issue.message
        assert (
            "the run pays the section in force, not the legacy one"
            in rate_issue.message
        )
