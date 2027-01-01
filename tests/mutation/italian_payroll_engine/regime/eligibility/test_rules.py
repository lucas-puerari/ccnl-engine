"""Eligibility assessment splits and provenance records."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.regime.eligibility.rules import RegimeFacts, assess_regime
from italian_payroll_engine.regime.models import EmployerActivity, EmploymentSector
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules

_RULES = load_variable_pay_rules(2026)
_FACTS = RegimeFacts(
    prior_income=Decimal(20_000),
    sector=EmploymentSector.PRIVATE,
    activity=EmployerActivity.OTHER,
    waived_regimes=frozenset(),
    agreement_signed_on=date(2025, 3, 1),
)


def test_default_cap_limits_eligible_amount() -> None:
    """Without an available balance the full annual cap applies."""
    regime = _RULES.rinnovo.model_copy(update={"annual_cap": Decimal(100)})
    result = assess_regime(regime, _FACTS, Decimal(150), 2026)
    assert result.eligible_amount == Decimal(100)
    assert result.ordinary_amount == Decimal(50)
    assert result.cap_available == Decimal(100)


def test_ineligibility_suppresses_missing_fact() -> None:
    """Definite ineligibility does not report an unrelated missing fact."""
    facts = replace(_FACTS, sector=EmploymentSector.PUBLIC, prior_income=None)
    result = assess_regime(_RULES.rinnovo, facts, Decimal(10), 2026)
    assert result.reason_code == "sector_not_eligible"
    assert result.missing_fact is None


def test_decision_records_known_facts() -> None:
    """Known income, sector, waiver and signing date are recorded."""
    result = assess_regime(_RULES.rinnovo, _FACTS, Decimal(10), 2026)
    inputs = result.decision(Decimal(0)).inputs
    assert inputs["prior_income"] == Decimal(20_000)
    assert inputs["sector"] == "private"
    assert inputs["waived"] == "false"
    assert inputs["agreement_signed_on"] == "2025-03-01"


def test_decision_records_unknown_income() -> None:
    """A missing income is normalized to the unknown marker."""
    result = assess_regime(
        _RULES.rinnovo, replace(_FACTS, prior_income=None), Decimal(10), 2026
    )
    assert result.decision(Decimal(0)).inputs["prior_income"] == "unknown"


def test_decision_records_employer_activity() -> None:
    """A regime with exclusions records the declared activity."""
    result = assess_regime(_RULES.notte_festivi_turni, _FACTS, Decimal(10), 2026)
    assert result.decision(Decimal(0)).inputs["employer_activity"] == "other"


def test_decision_uses_ruleset_version() -> None:
    """A present ruleset supplies the version rather than the tax year."""
    regime = _RULES.rinnovo
    assert regime.ruleset is not None
    regime = regime.model_copy(
        update={
            "ruleset": regime.ruleset.model_copy(update={"version": "test-version"})
        }
    )
    result = assess_regime(regime, _FACTS, Decimal(10), 2026)
    assert result.decision(Decimal(0)).rule_version == "test-version"


def test_decision_without_ruleset_uses_tax_year() -> None:
    """A regime without a ruleset uses the payment year as version."""
    regime = _RULES.rinnovo.model_copy(update={"ruleset": None})
    result = assess_regime(regime, _FACTS, Decimal(10), 2026)
    assert result.decision(Decimal(0)).rule_version == "2026"


def test_decision_omits_cap_when_no_balance() -> None:
    """A cap is recorded only when its available balance is known."""
    regime = _RULES.rinnovo.model_copy(update={"annual_cap": Decimal(100)})
    result = replace(
        assess_regime(regime, _FACTS, Decimal(10), 2026), cap_available=None
    )
    assert "annual_cap" not in result.decision(Decimal(0)).inputs


def test_unknown_issue_has_provisional_status() -> None:
    """A missing required fact produces a provisional issue."""
    result = assess_regime(
        _RULES.rinnovo, replace(_FACTS, prior_income=None), Decimal(10), 2026
    )
    issue = result.issue()
    assert issue is not None
    assert issue.status is CalculationStatus.PROVISIONAL


def test_unknown_issue_identifies_capability_and_source() -> None:
    """An issue identifies the affected capability and statutory source."""
    result = assess_regime(
        _RULES.rinnovo, replace(_FACTS, prior_income=None), Decimal(10), 2026
    )
    issue = result.issue()
    assert issue is not None
    assert issue.capability == "rinnovo_substitute_tax"
    assert issue.source == _RULES.rinnovo.source
