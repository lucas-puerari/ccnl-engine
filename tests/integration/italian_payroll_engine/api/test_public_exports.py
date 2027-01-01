"""Contract tests for italian_payroll_engine's public API surface.

The public API is the package root plus four namespaces.  The root holds the
common path; every other public name lives in exactly one namespace.  These
tests guard each ``__all__`` against drift, keep the five modules disjoint
(one import path per name, no alias) and keep the public snippets on them.
"""

from __future__ import annotations

import ast
import dataclasses
import importlib
import inspect
import re
import types
from pathlib import Path

import pytest

import italian_payroll_engine
from italian_payroll_engine import errors as errors_module
from italian_payroll_engine.decision.fact.models import PUBLIC_FACTS
from italian_payroll_engine.errors import PUBLIC_ERROR_CODES, PayrollEngineError

_REPO = Path(__file__).parents[4]
ROOT_PACKAGE = "italian_payroll_engine"
#: Public namespace modules next to the package root.
PUBLIC_NAMESPACES = frozenset({
    f"{ROOT_PACKAGE}.inputs",
    f"{ROOT_PACKAGE}.events",
    f"{ROOT_PACKAGE}.results",
    f"{ROOT_PACKAGE}.catalog",
    f"{ROOT_PACKAGE}.repository.ports",
})

EXPECTED_PUBLIC: dict[str, frozenset[str]] = {
    "italian_payroll_engine.repository.ports": frozenset({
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
    }),
    "italian_payroll_engine": frozenset({
        "PayrollEngineError",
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
    }),
    "italian_payroll_engine.inputs": frozenset({
        "Apprentice",
        "ContributionExemption",
        "ExemptionMeasure",
        "ExtraMonthKind",
        "ExtraMonthSchedule",
        "ImportedRatei",
        "MothersExemption",
        "CalendarOverride",
        "CalendarOverrideReason",
        "CollectiveDismissal",
        "CommissionFacts",
        "ContributableHours",
        "ContributionHistory",
        "CurrentYearTaxFacts",
        "DamageClaim",
        "DamagedThing",
        "DeferredShortfall",
        "Dependent",
        "DependentRelationship",
        "DualHours",
        "EarlierYearTax",
        "ApprenticeshipProgramme",
        "Art15Expense",
        "Art15Kind",
        "AgriculturalZone",
        "EmployerActivity",
        "EarnedIncrements",
        "EmploymentChange",
        "EmploymentPeriod",
        "EmploymentSector",
        "EmploymentSpell",
        "EngineMode",
        "FamilyComposition",
        "FixedTerm",
        "ForeignTaxPaid",
        "Form730Installment",
        "Form730Kind",
        "Form730Line",
        "Form730Settlement",
        "InailCoverage",
        "IncomeEstimateQuality",
        "IndividualElement",
        "InpsBaseYtd",
        "LeaveBalance",
        "LevelHours",
        "DismissalGround",
        "NaspiCase",
        "NaspiExclusion",
        "NoPensionFund",
        "OpeningBalances",
        "PaidHolidayDays",
        "PaymentId",
        "PayrollRunId",
        "PensionFundEnrolment",
        "PeriodState",
        "EarningsYtd",
        "EmploymentAccrualState",
        "EmploymentObligations",
        "ExtraMonthWindow",
        "FringeYtd",
        "LeaveAccount",
        "RegimeCapAccount",
        "SommaEsenteAccount",
        "TaxCashState",
        "TaxYtd",
        "TerminationState",
        "TrattamentoAccount",
        "UlterioreDetrazioneAccount",
        "WithheldToDate",
        "WithholdingShortfall",
        "Permanent",
        "PersonalWithholding",
        "PersonalWithholdingKind",
        "PriorEmployerIncome",
        "PriorYearTaxFacts",
        "PublicEndOfService",
        "RecoveryObligation",
        "RateUnit",
        "RecoveryPlan",
        "SecondLevelAgreement",
        "SecondLevelElement",
        "SecondLevelRate",
        "FundRate",
        "FundRateBase",
        "SeniorityFact",
        "SeniorityPromotion",
        "SenioritySource",
        "ShortfallDeferralRequest",
        "SubstituteTaxRegime",
        "SupplementWork",
        "SurtaxComponent",
        "SurtaxObligation",
        "TaxSector",
        "TerminationCause",
        "TfrFundBalance",
        "TfrAdvancePaid",
        "TfrQuotaYtd",
        "WeeklyHours",
        "WorkCalendar",
        "Weekday",
        "Rota",
        "RunKind",
        "HigherDuties",
        "ServiceLodging",
        "SharedWeeklyHours",
        "HomeWorkFacts",
        "ImpatriatiRegime",
        "LodgingHeating",
        "WorkPattern",
        "WorkerCategory",
        "SchemaMigration",
        "StateOrigin",
        "StateProducer",
        "StoredState",
        "request_from_json",
        "request_to_json",
        "stored_closing_state",
        "stored_imported_state",
        "stored_state_from_json",
        "stored_state_to_json",
        "validate_request_json",
    }),
    "italian_payroll_engine.events": frozenset({
        "AbsenceEvent",
        "AgriculturalDays",
        "ArrearsEvent",
        "ReinstatementBackpayEvent",
        "BilateralFundEvent",
        "BoardLodgingEvent",
        "BoardTakenEvent",
        "DisciplinaryFineEvent",
        "DocumentedRefund",
        "MealIndennityEvent",
        "HardshipWorkEvent",
        "TrainingHoursEvent",
        "CallBackEvent",
        "SeparateWorkEvent",
        "SeparateWorkKind",
        "SeparateWorkTime",
        "BonusEvent",
        "DisabilityPermitEvent",
        "ExtraordinaryLeaveEvent",
        "FringeEvent",
        "GenderViolenceLeaveEvent",
        "MilitaryRecallEvent",
        "MonthlyRateiEvent",
        "HolidayWorkEvent",
        "HolidayWorkKind",
        "HourlyParentalLeaveEvent",
        "InpsSicknessBase",
        "InsuredPermitKind",
        "LeaveBucket",
        "LeaveTakenEvent",
        "FlexibilityWeekEvent",
        "MaternityLeaveEvent",
        "MaternityVariablePay",
        "NoticeIndemnityEvent",
        "NursingRestEvent",
        "NightShiftEvent",
        "OvertimeEvent",
        "OvertimeKind",
        "ParentalLeaveEvent",
        "ParentalLeaveTaken",
        "PaternityLeaveEvent",
        "PeriodId",
        "PieceworkEvent",
        "AbsentTeammateEvent",
        "PollingDutyEvent",
        "StudyPermitEvent",
        "StudyPermitKind",
        "LeaveHours",
        "SeriousIllnessKind",
        "ShiftKind",
        "ShiftWorkEvent",
        "SickLeaveEvent",
        "MedicalVisitEvent",
        "SicknessEpisode",
        "SpettacoloSicknessBase",
        "StandbyEvent",
        "IntermittentAvailabilityEvent",
        "StandbyKind",
        "TerminationTFREvent",
        "TfrAdvanceEvent",
        "PresenceWorkEvent",
        "TravelAllowanceEvent",
        "WageSupportEvent",
        "WeatherStopDay",
        "WeatherStopEvent",
        "WelfareEvent",
        "WorkEvent",
        "WorkInjuryEvent",
    }),
    "italian_payroll_engine.results": frozenset({
        "FactEnforcement",
        "RequiredFact",
        "ExtraMonthProgress",
        "IssueCause",
        "PUBLIC_FACTS",
        "TOTALS",
        "TotalDifference",
        "ProviderItem",
        "TotalsComparison",
        "UnreconciledItem",
        "compare_totals",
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
        "LimitationStatus",
        "ModelLimitation",
        "MonetaryImpact",
        "Payability",
        "PayslipLine",
        "Progressives",
        "RemittanceColumn",
        "RemittanceLine",
        "ResultAssurance",
        "ResultBlocker",
        "ResultTotal",
        "UncoveredRun",
        "UnresolvedRequirement",
        "VoceSide",
        "VoceUnit",
        "result_to_json",
    }),
    "italian_payroll_engine.catalog": frozenset({
        "Jurisdiction",
        "SourceDocument",
        "municipalities",
        "regions",
        "AssuranceAxes",
        "CapabilityCatalog",
        "CapabilityEntry",
        "CapabilityImplementation",
        "CcnlId",
        "ContractFamily",
        "ContractSummary",
        "FamilyAssignment",
        "LevelSummary",
        "RulesetAssurance",
        "RulesetIdentity",
        "RulesetKind",
        "RulesetReadiness",
        "ValidityWindow",
        "get_ccnl",
        "list_families",
        "search_ccnls",
        "supported_tax_years",
    }),
}

#: Public snippets a caller copies: they import from the public API only.
_PUBLIC_SNIPPETS: tuple[Path, ...] = (
    _REPO / "README.md",
    _REPO / "scripts" / "quality" / "smoke" / "test.py",
    *sorted((_REPO / "docs" / "examples").rglob("*.py")),
)

_IMPORT = re.compile(
    r"^\s*(?:from|import)\s+(italian_payroll_engine(?:\.\w+)*)", re.MULTILINE
)


def _module(name: str) -> types.ModuleType:
    return importlib.import_module(name)


def _public_owner(name: str) -> object:
    (owner,) = (
        getattr(_module(module), name)
        for module, names in EXPECTED_PUBLIC.items()
        if name in names
    )
    return owner


def test_public_modules_are_the_root_and_its_namespaces() -> None:
    """The expected surface covers the root and every public namespace."""
    assert set(EXPECTED_PUBLIC) == {ROOT_PACKAGE, *PUBLIC_NAMESPACES}


@pytest.mark.parametrize("module", sorted(EXPECTED_PUBLIC))
def test_all_exact(module: str) -> None:
    """Each ``__all__`` matches the expected set exactly."""
    assert set(_module(module).__all__) == EXPECTED_PUBLIC[module]


@pytest.mark.parametrize("module", sorted(EXPECTED_PUBLIC))
def test_all_names_resolve(module: str) -> None:
    """Every name in ``__all__`` is importable from its module."""
    namespace = _module(module)
    for name in namespace.__all__:
        assert hasattr(namespace, name), f"Missing from {module}: {name}"


@pytest.mark.parametrize("module", sorted(EXPECTED_PUBLIC))
def test_no_public_name_outside_all(module: str) -> None:
    """A public module exposes no other name: no alias of an old import.

    Submodules bound as attributes by the import system are not names.
    """
    namespace = _module(module)
    extra = {
        name
        for name, value in vars(namespace).items()
        if not name.startswith("_")
        and not isinstance(value, types.ModuleType)
        and name != "annotations"
    }
    assert extra <= set(namespace.__all__)


def test_public_modules_are_disjoint() -> None:
    """Each public name has one import path."""
    names = [name for names in EXPECTED_PUBLIC.values() for name in names]
    assert len(names) == len(set(names))


def test_root_stays_the_common_path() -> None:
    """The root stays a short list; anything else goes in a namespace."""
    assert len(italian_payroll_engine.__all__) <= 25


def _engine_errors() -> list[type[PayrollEngineError]]:
    pending, found = [PayrollEngineError], []
    while pending:
        for sub in pending.pop().__subclasses__():
            found.append(sub)
            pending.append(sub)
    return found


def test_every_engine_error_is_public_with_a_public_code() -> None:
    """Each error a caller can catch is exported at the root.

    Its code is a :data:`PUBLIC_ERROR_CODES` commitment and it is not a
    builtin error such as ``ValueError``: one hierarchy, caught as
    :class:`PayrollEngineError`.
    """
    errors = _engine_errors()
    assert errors
    for error in errors:
        assert error.__module__ == errors_module.__name__, error
        assert error.__name__ in italian_payroll_engine.__all__, error
        assert not issubclass(error, ValueError | TypeError | LookupError), error
    assert {_code_of(error) for error in errors} == PUBLIC_ERROR_CODES


def _code_of(error: type[PayrollEngineError]) -> str:
    source = inspect.getsource(error)
    codes: list[str] = re.findall(r'code="([a-z_]+)"', source)
    (code,) = codes
    return code


def test_every_public_fact_is_a_field_of_a_public_input() -> None:
    """``CalculationIssue.fact`` names the public field the caller sets."""
    for fact, path in PUBLIC_FACTS.items():
        owner, field = path.split(".")
        cls = _public_owner(owner)
        assert dataclasses.is_dataclass(cls), path
        assert field == fact, path
        assert field in {f.name for f in dataclasses.fields(cls)}, path


def _imported_modules(path: Path) -> set[str]:
    source = path.read_text(encoding="utf-8")
    if path.suffix == ".py":
        return {
            node.module
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.ImportFrom)
            and node.module
            and node.module.startswith(ROOT_PACKAGE)
        }
    return set(_IMPORT.findall(source))


def test_public_snippets_import_the_public_api_only() -> None:
    """README, examples and the wheel smoke test use no deep namespace."""
    public = set(EXPECTED_PUBLIC)
    deep = {
        p.relative_to(_REPO).as_posix(): sorted(modules - public)
        for p in _PUBLIC_SNIPPETS
        if (modules := _imported_modules(p)) - public
    }
    assert deep == {}
