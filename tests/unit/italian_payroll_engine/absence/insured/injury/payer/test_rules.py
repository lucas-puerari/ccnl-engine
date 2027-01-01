"""Direct checks for the injury indemnity payer and its fallback notice."""

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.injury.models import InjuryRules
from italian_payroll_engine.absence.insured.injury.payer.rules import injury_payer
from italian_payroll_engine.contribution.inail.types import InailCoverage
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


def _rules(*, by_employer: bool) -> InjuryRules:
    return InjuryRules(
        carenza_rate=Decimal(1),
        integration_rate=Decimal(1),
        inail_indemnity=True,
        inail_by_employer=by_employer,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )


def test_fixed_or_absent_injury_rules_are_unchanged() -> None:
    """The employer's position cannot override clauses without an opt-in."""
    employer = EmployerProfile(Headcount(20), inail_rate=InailCoverage.STATE_MANAGED)
    fixed = _rules(by_employer=False)
    assert injury_payer(None, employer) == (None, ())
    assert injury_payer(fixed, employer) == (fixed, ())


@pytest.mark.parametrize(
    ("employer", "insured", "notice"),
    [
        (None, True, True),
        (EmployerProfile(Headcount(20)), True, True),
        (
            EmployerProfile(Headcount(20), inail_rate=InailCoverage.NOT_APPLICABLE),
            True,
            True,
        ),
        (EmployerProfile(Headcount(20), inail_rate=Decimal(0)), True, False),
        (
            EmployerProfile(Headcount(20), inail_rate=InailCoverage.STATE_MANAGED),
            False,
            False,
        ),
    ],
)
def test_opted_in_injury_payer_uses_only_the_stated_position(
    employer: EmployerProfile | None, insured: bool, notice: bool
) -> None:
    """A missing or ambiguous premium position does not waive indemnity."""
    selected, issues = injury_payer(_rules(by_employer=True), employer)
    assert selected is not None
    assert selected.inail_indemnity is insured
    assert bool(issues) is notice
    for issue in issues:
        assert issue.fact == "inail_rate"
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.blocks is False
        assert issue.capability == "workplace_injury"
        assert issue.message.startswith("Ordinary INAIL indemnity assumed.")
