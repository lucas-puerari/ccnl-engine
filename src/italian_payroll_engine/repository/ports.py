"""The knowledge port of the engine and the models it returns.

A :class:`~italian_payroll_engine.PayrollEngine` reads every rule through a
:class:`KnowledgeRepository`; pass your own to
``PayrollEngine(repository=...)`` to add CCNL files or a year the bundle
does not hold, without a fork.  :class:`BundledKnowledgeRepository` is the
one the package ships; a custom repository can wrap it and override what
it changes.  The port also returns ``ContractSummary`` and ``TaxSector``
(:mod:`italian_payroll_engine.catalog`), ``CapabilityCatalog`` and ``ModelLimitation``
(:mod:`italian_payroll_engine.results`).  Below the facade every service receives
the repository it is given: none falls back to the bundled data.
"""

from __future__ import annotations

from italian_payroll_engine.absence.insured.models import InsuredAbsenceRates
from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.family.models import FamilyDeductionRules
from italian_payroll_engine.pay_item.policies import PolicyResolver
from italian_payroll_engine.period.ports import KnowledgeRepository
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.sector.models import YearRules
from italian_payroll_engine.sickness.indemnity.models import InpsSickPayRates
from italian_payroll_engine.surtax.models import SurtaxRules
from italian_payroll_engine.variable_pay.models import VariablePayRules

__all__ = [
    "CCNL",
    "BundledKnowledgeRepository",
    "FamilyDeductionRules",
    "InpsSickPayRates",
    "InsuredAbsenceRates",
    "KnowledgeRepository",
    "PolicyResolver",
    "SurtaxRules",
    "VariablePayRules",
    "YearRules",
    "bundled_policies",
]
