"""italian_payroll_engine: Italian CCNL payroll computation library.

Public API
----------
The single entry point is :class:`PayrollEngine`.  Construct it with
:meth:`~PayrollEngine.bundled` and call
:meth:`~PayrollEngine.calculate_period` for one cedolino,
:meth:`~PayrollEngine.calculate_competence_year` for every run of a
competence year, :meth:`~PayrollEngine.calculate_tax_year` for every
payment cashed in a tax year and :meth:`~PayrollEngine.close_tax_year` to
open the next tax year.

The root holds the common path: the facade, the request and plan types and
what they need, the results the facade returns, every public error and
:data:`engine_version` and :data:`bundle_version`, the version of the bundled
knowledge.  Every other public name lives in exactly one of four
namespaces:

- :mod:`italian_payroll_engine.inputs`: facts beyond the common path (contract types,
  hours, seniority, family, tax facts, calendar, opening state and balances);
- :mod:`italian_payroll_engine.events`: work events of a period;
- :mod:`italian_payroll_engine.results`: assurance, blockers, decisions, limitations,
  capability gaps and remittance lines;
- :mod:`italian_payroll_engine.catalog`: bundled contracts, ruleset readiness and the
  capability catalog.

:mod:`italian_payroll_engine.repository.ports` is the knowledge port, public to extend
the bundle with a repository of one's own; computing on the bundled data does
not need it.

Usage::

    from datetime import date
    from italian_payroll_engine import (
        Employment, EmployerProfile, Headcount, PayrollEngine, PayrollRun,
        PeriodInput,
    )
    from italian_payroll_engine.inputs import Permanent

    engine = PayrollEngine.bundled()
    result = engine.calculate_period(PeriodInput(
        run=PayrollRun.regular(2026, 1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    ))
    print(result.is_payable, result.period_net)
    for blocker in result.blockers:
        print(blocker.code, blocker.feature, blocker.detail)

``PayrollEngine.bundled(mode="operational")`` also blocks payment from any
``draft`` ruleset; :meth:`~PayrollEngine.list_contracts` and
:meth:`~PayrollEngine.inspect_ruleset` report readiness before any run.
"""

from __future__ import annotations

from italian_payroll_engine.api import PayrollEngine
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import Employment
from italian_payroll_engine.errors import (
    DataIntegrityError,
    InvalidInputError,
    MissingRequiredFactError,
    MissingRuleError,
    OutOfScopeError,
    PayrollEngineError,
    UnknownCcnlError,
    UnknownLevelError,
    UnsupportedTaxYearError,
)
from italian_payroll_engine.period.inputs import PeriodFacts, PeriodInput
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.version import __bundle_version__ as bundle_version
from italian_payroll_engine.version import __version__ as engine_version
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.results import (
    CompetenceYearResult,
    TaxYearResult,
)
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan

__all__ = [
    "CompetenceYearPlan",
    "CompetenceYearResult",
    "DataIntegrityError",
    "EmployerProfile",
    "Employment",
    "Headcount",
    "InvalidInputError",
    "MissingRequiredFactError",
    "MissingRuleError",
    "OutOfScopeError",
    "PayrollEngine",
    "PayrollEngineError",
    "PayrollRun",
    "PeriodFacts",
    "PeriodInput",
    "PeriodResult",
    "TaxYearPlan",
    "TaxYearResult",
    "UnknownCcnlError",
    "UnknownLevelError",
    "UnsupportedTaxYearError",
    "bundle_version",
    "engine_version",
]
