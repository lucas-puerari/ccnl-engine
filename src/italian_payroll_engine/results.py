"""What a :class:`~italian_payroll_engine.PeriodResult` reports beyond its amounts.

Assurance and blockers, decisions and issues, model limitations, capability
gaps, unresolved requirements, runs a year left out and the remittance lines;
:func:`result_to_json` writes a whole result as JSON, and
:func:`compare_totals` compares the totals of a run with another payroll.
:data:`PUBLIC_FACTS` maps the detail of a ``missing_fact`` blocker to the
public field that supplies it.
"""

from __future__ import annotations

from italian_payroll_engine.assurance.models import (
    BlockerCode,
    CoverageStatus,
    EvidenceStatus,
    Payability,
    ResultAssurance,
    ResultBlocker,
)
from italian_payroll_engine.capability.requirement.rules import UnresolvedRequirement
from italian_payroll_engine.capability.results import CapabilityGap, CapabilityScope
from italian_payroll_engine.comparison.totals.items.rules import (
    ProviderItem,
    UnreconciledItem,
)
from italian_payroll_engine.comparison.totals.models import (
    TOTALS,
    TotalDifference,
    TotalsComparison,
)
from italian_payroll_engine.comparison.totals.services import compare_totals
from italian_payroll_engine.decision.fact.models import PUBLIC_FACTS
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    DecisionOrigin,
    IssueCause,
)
from italian_payroll_engine.default.models import FactEnforcement
from italian_payroll_engine.default.services import RequiredFact
from italian_payroll_engine.extra_month.progress.models import ExtraMonthProgress
from italian_payroll_engine.interchange.result.serializers import result_to_json
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import (
    RemittanceColumn,
    RemittanceLine,
)
from italian_payroll_engine.limitation.models import (
    LimitationStatus,
    ModelLimitation,
    MonetaryImpact,
)
from italian_payroll_engine.limitation.types import ResultTotal
from italian_payroll_engine.pay_item.voce.rules import VoceSide, VoceUnit
from italian_payroll_engine.period.payslip.line.models import PayslipLine, Progressives
from italian_payroll_engine.year.coverage.models import UncoveredRun

__all__ = [
    "PUBLIC_FACTS",
    "TOTALS",
    "AccountKind",
    "BlockerCode",
    "CalculationDecision",
    "CalculationIssue",
    "CalculationStatus",
    "CapabilityGap",
    "CapabilityScope",
    "CoverageStatus",
    "DecisionOrigin",
    "EvidenceStatus",
    "ExtraMonthProgress",
    "FactEnforcement",
    "IssueCause",
    "LimitationStatus",
    "ModelLimitation",
    "MonetaryImpact",
    "Payability",
    "PayslipLine",
    "Progressives",
    "ProviderItem",
    "RemittanceColumn",
    "RemittanceLine",
    "RequiredFact",
    "ResultAssurance",
    "ResultBlocker",
    "ResultTotal",
    "TotalDifference",
    "TotalsComparison",
    "UncoveredRun",
    "UnreconciledItem",
    "UnresolvedRequirement",
    "VoceSide",
    "VoceUnit",
    "compare_totals",
    "result_to_json",
]
