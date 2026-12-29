"""Assistance rates, rule identity and the complete contribution decision."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.fund.assistance.policies import (
    assistance_decision,
    assistance_rules,
    assistance_terms,
)
from italian_payroll_engine.fund.assistance.rules import AssistanceTerms, run_assistance


def test_assistance_terms_and_gap_context() -> None:
    """Art. 54 c. 2: from 2021 worker pays 0.02 and employer 0.04 per hour.

    Before 1 January 2021 neither rate is established; the missing rule
    must identify the contract and the assistance capability.
    """
    ccnl = load_ccnl("lavoro-domestico-non-convivente")
    provenance = ccnl.parameters.assistance_contribution
    assert provenance is not None
    assert assistance_terms(ccnl, date(2026, 3, 1)) == AssistanceTerms(
        employee_per_hour=Decimal("0.02"),
        employer_per_hour=Decimal("0.04"),
        provenance=provenance.provenance,
    )
    with pytest.raises(MissingRuleError) as caught:
        assistance_terms(ccnl, date(2020, 12, 31))
    assert caught.value.as_of == date(2020, 12, 31)
    assert caught.value.ruleset == "lavoro-domestico-non-convivente"
    assert caught.value.feature == "assistance_contribution"


def test_assistance_rule_and_complete_decision() -> None:
    """Art. 54 c. 2: 216 paid hours cost 4.32 + 8.64 = 12.96 EUR.

    A contract without ruleset metadata uses the contract ID and the
    calculation year to identify the applicable clause.
    """
    ccnl = load_ccnl("lavoro-domestico-non-convivente").model_copy(
        update={"ruleset": None}
    )
    clause = ccnl.parameters.assistance_contribution
    assert clause is not None
    rule = "ccnl/lavoro-domestico-non-convivente:parameters.assistance_contribution"
    assert assistance_rules(ccnl, 2026) == ((rule, clause.provenance),)
    terms = assistance_terms(ccnl, date(2026, 3, 1))
    contribution = run_assistance(terms, Decimal(216))
    assert contribution is not None
    assert assistance_decision(ccnl, contribution, 2026) == CalculationDecision(
        capability="assistance_contribution",
        status=CalculationStatus.FINAL,
        reason_code="hourly_rate_applied",
        rule=rule,
        rule_version="2026",
        inputs={
            "hours": Decimal(216),
            "employee_per_hour": Decimal("0.02"),
            "employer_per_hour": Decimal("0.04"),
            "employee": Decimal("4.32"),
            "employer": Decimal("8.64"),
        },
        source=clause.provenance.location,
        amount=Decimal("12.96"),
    )


def test_assistance_rule_with_bundle_and_without_contribution() -> None:
    """Art. 54 c. 2 applies only to domestic work, not to retail trade.

    The domestic contract identifies the clause with its bundled ruleset;
    retail trade has no per-hour assistance amount or decision.
    """
    domestic = load_ccnl("lavoro-domestico-non-convivente")
    clause = domestic.parameters.assistance_contribution
    assert clause is not None
    assert assistance_rules(domestic, 2026) == (
        (
            "ccnl/lavoro-domestico-non-convivente:parameters.assistance_contribution",
            clause.provenance,
        ),
    )
    retail = load_ccnl("commercio-confcommercio")
    assert assistance_terms(retail, date(2026, 3, 1)) is None
    assert assistance_rules(retail, 2026) == ()
    assert assistance_decision(retail, None, 2026) is None
