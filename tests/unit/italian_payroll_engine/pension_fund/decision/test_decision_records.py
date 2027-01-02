"""Complete pension decisions under D.Lgs. 252/2005 arts. 1, 8 and 16."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.fund.models import ContractualFundContribution
from italian_payroll_engine.pension_fund.decision.services import (
    pension_decision,
    pension_fund_issue,
)
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import (
    PensionContribution,
    PensionFundTerms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.provenance.ruleset.models import RulesetIdentity


_CCNl = load_ccnl("logistica-trasporto-confetra")
_RULESET = cast("RulesetIdentity", _CCNl.ruleset)
_RULE = "ccnl/logistica-trasporto-confetra"
_CAPABILITY = "pension_fund_contribution"


def _contribution(*, enrolled: bool) -> PensionContribution:
    """Return a contribution: art. 50, 1% of 1,000 is 10 euros a side.

    Returns:
        The 10 euro employer contribution and optional 10 euro employee share.
    """
    terms = None
    if enrolled:
        fund = _CCNl.parameters.employer_funds[0]
        terms = PensionFundTerms(
            fund=fund,
            rate_period=ValidityPeriod(
                valid_from=date(2025, 1, 1), valid_until=None, value=Decimal("0.01")
            ),
            employer_rate=Decimal("0.01"),
            employee_rate=Decimal("0.01"),
            employee_min_rate=None,
            tfr_to_fund=False,
            rules=ComplementaryPensionRules(
                deduction_cap=Decimal("5164.57"),
                solidarity_rate=Decimal("0.10"),
            ),
        )
    return PensionContribution(
        terms=terms,
        base=Decimal(1000),
        employer=Decimal(10),
        employee=Decimal(10) if enrolled else Decimal(0),
        solidarity=Decimal(1),
        deductible=Decimal(20) if enrolled else Decimal(10),
        contractual=Decimal(0) if enrolled else Decimal(10),
    )


def test_enrolled_decision_records_all_amounts_and_sources() -> None:
    """Art. 50: 1% of 1,000 on each side is 10 + 10 = 20 euros."""
    pension = _contribution(enrolled=True)
    fund = _CCNl.parameters.employer_funds[0]
    assert fund.provenance is not None
    assert pension_decision(_CCNl, pension, 2026, unknown=False) == CalculationDecision(
        capability=_CAPABILITY,
        status=CalculationStatus.FINAL,
        reason_code="enrolled",
        rule=f"{_RULESET.id}:employer_funds[PRIAMO]",
        rule_version=_RULESET.version,
        inputs={
            "fund_code": "PRIAMO",
            "base": Decimal(1000),
            "employer_rate": Decimal("0.01"),
            "employee_rate": Decimal("0.01"),
            "employee_min_rate": "not_in_bundle",
            "employer": Decimal(10),
            "employee": Decimal(10),
            "solidarity": Decimal(1),
            "deductible": Decimal(20),
            "deduction_cap": Decimal("5164.57"),
            "tfr_to_fund": "false",
            "contractual": Decimal(0),
            "contribution_base": "contractual_minimum",
        },
        source=fund.provenance.location,
        amount=Decimal(20),
    )


def test_enrolled_decision_without_provenance_keeps_the_amount() -> None:
    """Art. 50: 10 euros per side remain due without a recorded source."""
    pension = _contribution(enrolled=True)
    assert pension.terms is not None
    fund = pension.terms.fund.model_copy(update={"provenance": None})
    pension = replace(pension, terms=replace(pension.terms, fund=fund))
    assert pension_decision(_CCNl, pension, 2026, unknown=False) == CalculationDecision(
        capability=_CAPABILITY,
        status=CalculationStatus.FINAL,
        reason_code="enrolled",
        rule=f"{_RULESET.id}:employer_funds[PRIAMO]",
        rule_version=_RULESET.version,
        inputs={
            "fund_code": "PRIAMO",
            "base": Decimal(1000),
            "employer_rate": Decimal("0.01"),
            "employee_rate": Decimal("0.01"),
            "employee_min_rate": "not_in_bundle",
            "employer": Decimal(10),
            "employee": Decimal(10),
            "solidarity": Decimal(1),
            "deductible": Decimal(20),
            "deduction_cap": Decimal("5164.57"),
            "tfr_to_fund": "false",
            "contractual": Decimal(0),
            "contribution_base": "contractual_minimum",
        },
        amount=Decimal(20),
    )


def test_missing_and_not_enrolled_decisions_preserve_fund_list() -> None:
    """Art. 1 c. 2: two possible funds, but no voluntary choice, mean no amount."""
    ccnl = _CCNl.model_copy(update={"ruleset": None})
    funds = "PRIAMO,PREVIDENZA_COOPERATIVA"
    assert pension_decision(ccnl, None, 2026, unknown=True) == CalculationDecision(
        capability=_CAPABILITY,
        status=CalculationStatus.INCOMPLETE,
        reason_code="required_fact_missing",
        rule=_RULE,
        rule_version="2026",
        inputs={"funds": funds},
    )
    assert pension_decision(
        ccnl, _contribution(enrolled=False), 2026, unknown=True
    ) == (
        CalculationDecision(
            capability=_CAPABILITY,
            status=CalculationStatus.INCOMPLETE,
            reason_code="required_fact_missing",
            rule=_RULE,
            rule_version="2026",
            inputs={"funds": funds, "contractual": Decimal(10)},
        )
    )
    assert pension_decision(ccnl, None, 2026, unknown=False) == CalculationDecision(
        capability=_CAPABILITY,
        status=CalculationStatus.FINAL,
        reason_code="not_enrolled",
        rule=_RULE,
        rule_version="2026",
        inputs={"funds": funds},
    )


def test_contractual_only_records_the_whole_contribution() -> None:
    """Art. 8 c. 1: a contractual 10 euros is employer money, not employee pay."""
    pension = _contribution(enrolled=False)
    assert pension_decision(_CCNl, pension, 2026, unknown=False) == CalculationDecision(
        capability=_CAPABILITY,
        status=CalculationStatus.FINAL,
        reason_code="contractual_only",
        rule=f"{_RULESET.id}:contractual_fund_contribution",
        rule_version=_RULESET.version,
        inputs={
            "contractual": Decimal(10),
            "employer": Decimal(10),
            "solidarity": Decimal(1),
            "deductible": Decimal(10),
        },
        amount=Decimal(10),
    )


def test_contractual_source_identifies_the_clause() -> None:
    """Art. 8 c. 1: the source of a 10 euro contractual share belongs to its clause."""
    fund = _CCNl.parameters.employer_funds[0]
    assert fund.provenance is not None
    spec = ContractualFundContribution(
        code="PRIAMO",
        description="Contractual share",
        monthly_by_level={
            "3": TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=date(2025, 1, 1),
                        valid_until=None,
                        value=Decimal(10),
                    ),
                )
            ),
        },
        provenance=fund.provenance,
    )
    ccnl = _CCNl.model_copy(
        update={
            "parameters": _CCNl.parameters.model_copy(
                update={"contractual_fund_contribution": spec}
            )
        }
    )
    assert pension_decision(
        ccnl, _contribution(enrolled=False), 2026, unknown=False
    ) == (
        CalculationDecision(
            capability=_CAPABILITY,
            status=CalculationStatus.FINAL,
            reason_code="contractual_only",
            rule=f"{_RULESET.id}:contractual_fund_contribution",
            rule_version=_RULESET.version,
            inputs={
                "contractual": Decimal(10),
                "employer": Decimal(10),
                "solidarity": Decimal(1),
                "deductible": Decimal(10),
            },
            source=fund.provenance.location,
            amount=Decimal(10),
        )
    )


def test_tfr_choice_and_monthly_share_are_recorded() -> None:
    """Art. 8 c. 1: TFR conferred is true; a non-monthly fund has no paid share."""
    pension = _contribution(enrolled=True)
    assert pension.terms is not None
    terms = replace(pension.terms, tfr_to_fund=True)
    pension = replace(pension, terms=terms)
    decision = pension_decision(_CCNl, pension, 2026, unknown=False)
    assert decision is not None
    expected = {
        "fund_code": "PRIAMO",
        "base": Decimal(1000),
        "employer_rate": Decimal("0.01"),
        "employee_rate": Decimal("0.01"),
        "employee_min_rate": "not_in_bundle",
        "employer": Decimal(10),
        "employee": Decimal(10),
        "solidarity": Decimal(1),
        "deductible": Decimal(20),
        "deduction_cap": Decimal("5164.57"),
        "tfr_to_fund": "true",
        "contractual": Decimal(0),
        "contribution_base": "contractual_minimum",
    }
    assert dict(decision.inputs) == expected
    assert decision.amount == Decimal(20)
    notional = replace(terms, tfr_notional=True)
    decision = pension_decision(
        _CCNl, replace(pension, terms=notional), 2026, unknown=False
    )
    assert decision is not None
    assert dict(decision.inputs) == expected | {"tfr_to_fund": "notional"}
    assert decision.amount == Decimal(20)

    # The same contribution on a paid-month basis discloses the share and minimum.
    paid_fund = terms.fund.model_copy(update={"paid_month_only": True})
    paid_terms = replace(
        terms,
        fund=paid_fund,
        paid_share=Decimal("0.5"),
        employee_min_rate=Decimal("0.01"),
    )
    decision = pension_decision(
        _CCNl, replace(pension, terms=paid_terms), 2026, unknown=False
    )
    assert decision is not None
    assert dict(decision.inputs) == expected | {
        "paid_share": Decimal("0.5"),
        "employee_min_rate": Decimal("0.01"),
    }


def test_issue_without_listed_fund_still_names_the_missing_fact() -> None:
    """Art. 1 c. 2: an unlisted fund cannot establish voluntary enrolment."""
    ccnl = _CCNl.model_copy(
        update={
            "parameters": _CCNl.parameters.model_copy(update={"employer_funds": ()})
        }
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(pension_fund=None),
            contract=SimpleNamespace(ccnl=ccnl),
        ),
    )
    assert pension_fund_issue(ctx) == CalculationIssue(
        code="pension_fund_enrolment_unknown",
        capability=_CAPABILITY,
        message=(
            "the CCNL has a negotiated pension fund and the enrolment of "
            "the worker is not stated: the fund contributions and the "
            "destination of the TFR are undetermined, the amounts shown "
            "leave them out; state Employment.pension_fund "
            "(NoPensionFund when not enrolled)"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="pension_fund",
    )


def test_missing_enrolment_issue_names_both_funds_and_fact() -> None:
    """Art. 1 c. 2: neither Priamo nor Previdenza Cooperativa is presumed."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(pension_fund=None),
            contract=SimpleNamespace(ccnl=_CCNl),
        ),
    )
    assert pension_fund_issue(ctx) == CalculationIssue(
        code="pension_fund_enrolment_unknown",
        capability=_CAPABILITY,
        message=(
            "the CCNL has pension funds (PRIAMO, PREVIDENZA_COOPERATIVA) "
            "and the enrolment of the worker is not stated: the fund "
            "contributions and the destination of the TFR are undetermined, "
            "the amounts shown leave them out; state Employment.pension_fund "
            "(NoPensionFund when not enrolled)"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="pension_fund",
    )
