"""Facts a caller passes to :class:`~italian_payroll_engine.PayrollEngine`.

Everything a request or a plan carries beyond the common path: contract
types, hours, seniority, the TFR fund, family, prior and current year tax
facts, the calendar, the opening state and the balances imported from another provider,
the JSON form of a request, with every error it holds, and the JSON form of
a stored state, bound to the engine and repository that produced it.
"""

from __future__ import annotations

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.cash.account.models import (
    EarningsYtd,
    FringeYtd,
    RegimeCapAccount,
    TaxYtd,
    WithholdingShortfall,
)
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.balance.opening.provider.services import OpeningBalances
from italian_payroll_engine.balance.persistence.models import (
    SchemaMigration,
    StateOrigin,
    StateProducer,
    StoredState,
)
from italian_payroll_engine.balance.persistence.serializers import (
    stored_state_from_json,
    stored_state_to_json,
)
from italian_payroll_engine.balance.termination.models import TerminationState
from italian_payroll_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption,
    ExemptionMeasure,
    MothersExemption,
)
from italian_payroll_engine.employer.inputs import (
    AgriculturalZone,
    EmployerActivity,
    InailCoverage,
    TaxSector,
)
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.employment.duties.inputs import HigherDuties
from italian_payroll_engine.employment.fact.hours.inputs import (
    ContributableHours,
    LevelHours,
)
from italian_payroll_engine.employment.fact.inputs import (
    PublicEndOfService,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.employment.lodging.inputs import (
    LodgingHeating,
    ServiceLodging,
)
from italian_payroll_engine.employment.period.inputs import (
    CollectiveDismissal,
    DismissalGround,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
)
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.employment.rota.inputs import Rota
from italian_payroll_engine.employment.sharing.inputs import SharedWeeklyHours
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.extra_month.balance.inputs import ImportedRatei
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.family.inputs import (
    Dependent,
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.fund.health.stated.inputs import FundRate, FundRateBase
from italian_payroll_engine.interchange.request.serializers import (
    request_from_json,
    request_to_json,
)
from italian_payroll_engine.interchange.request.validators import validate_request_json
from italian_payroll_engine.interchange.state.services import (
    stored_closing_state,
    stored_imported_state,
)
from italian_payroll_engine.irpef.declaration.inputs import (
    ForeignTaxPaid,
    PriorYearTaxFacts,
    ShortfallDeferralRequest,
    SubstituteTaxRegime,
)
from italian_payroll_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.pension_fund.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
)
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.personal_withholding.damage.inputs import (
    DamageClaim,
    DamagedThing,
)
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.personal_withholding.models import WithheldToDate
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.models import PayrollRunId
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.severance.provision.models import (
    TfrAdvancePaid,
    TfrFundBalance,
    TfrQuotaYtd,
)
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)
from italian_payroll_engine.tax_credit.account.models import (
    SommaEsenteAccount,
    TrattamentoAccount,
    UlterioreDetrazioneAccount,
)
from italian_payroll_engine.tax_credit.art15.inputs import Art15Expense, Art15Kind
from italian_payroll_engine.tax_credit.foreign.inputs import EarlierYearTax
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.withholding.assistance.inputs import (
    Form730Installment,
    Form730Kind,
    Form730Line,
    Form730Settlement,
)
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
)
from italian_payroll_engine.working_time.supplement.models import SupplementWork

__all__ = [
    "AgriculturalZone",
    "Apprentice",
    "ApprenticeshipProgramme",
    "Art15Expense",
    "Art15Kind",
    "CalendarOverride",
    "CalendarOverrideReason",
    "CollectiveDismissal",
    "CommissionFacts",
    "ContributableHours",
    "ContributionExemption",
    "ContributionHistory",
    "CurrentYearTaxFacts",
    "DamageClaim",
    "DamagedThing",
    "DeferredShortfall",
    "Dependent",
    "DependentRelationship",
    "DismissalGround",
    "DualHours",
    "EarlierYearTax",
    "EarnedIncrements",
    "EarningsYtd",
    "EmployerActivity",
    "EmploymentAccrualState",
    "EmploymentChange",
    "EmploymentObligations",
    "EmploymentPeriod",
    "EmploymentSector",
    "EmploymentSpell",
    "EngineMode",
    "ExemptionMeasure",
    "ExtraMonthKind",
    "ExtraMonthSchedule",
    "ExtraMonthWindow",
    "FamilyComposition",
    "FixedTerm",
    "ForeignTaxPaid",
    "Form730Installment",
    "Form730Kind",
    "Form730Line",
    "Form730Settlement",
    "FringeYtd",
    "FundRate",
    "FundRateBase",
    "HigherDuties",
    "HomeWorkFacts",
    "ImpatriatiRegime",
    "ImportedRatei",
    "InailCoverage",
    "IncomeEstimateQuality",
    "IndividualElement",
    "InpsBaseYtd",
    "LeaveAccount",
    "LeaveBalance",
    "LevelHours",
    "LodgingHeating",
    "MothersExemption",
    "NaspiCase",
    "NaspiExclusion",
    "NoPensionFund",
    "OpeningBalances",
    "PaidHolidayDays",
    "PaymentId",
    "PayrollRunId",
    "PensionFundEnrolment",
    "PeriodState",
    "Permanent",
    "PersonalWithholding",
    "PersonalWithholdingKind",
    "PriorEmployerIncome",
    "PriorYearTaxFacts",
    "PublicEndOfService",
    "RateUnit",
    "RecoveryObligation",
    "RecoveryPlan",
    "RegimeCapAccount",
    "Rota",
    "RunKind",
    "SchemaMigration",
    "SecondLevelAgreement",
    "SecondLevelElement",
    "SecondLevelRate",
    "SeniorityFact",
    "SeniorityPromotion",
    "SenioritySource",
    "ServiceLodging",
    "SharedWeeklyHours",
    "ShortfallDeferralRequest",
    "SommaEsenteAccount",
    "StateOrigin",
    "StateProducer",
    "StoredState",
    "SubstituteTaxRegime",
    "SupplementWork",
    "SurtaxComponent",
    "SurtaxObligation",
    "TaxCashState",
    "TaxSector",
    "TaxYtd",
    "TerminationCause",
    "TerminationState",
    "TfrAdvancePaid",
    "TfrFundBalance",
    "TfrQuotaYtd",
    "TrattamentoAccount",
    "UlterioreDetrazioneAccount",
    "Weekday",
    "WeeklyHours",
    "WithheldToDate",
    "WithholdingShortfall",
    "WorkCalendar",
    "WorkPattern",
    "WorkerCategory",
    "request_from_json",
    "request_to_json",
    "stored_closing_state",
    "stored_imported_state",
    "stored_state_from_json",
    "stored_state_to_json",
    "validate_request_json",
]
