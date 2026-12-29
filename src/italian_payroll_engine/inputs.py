"""Facts a caller passes to :class:`~ccnl_engine.PayrollEngine`.

Everything a request or a plan carries beyond the common path: contract
types, hours, seniority, the TFR fund, family, prior and current year tax
facts, the calendar, the opening state and the balances imported from another provider,
the JSON form of a request, with every error it holds, and the JSON form of
a stored state, bound to the engine and repository that produced it.
"""

from __future__ import annotations

from ccnl_engine.assurance.policies import EngineMode
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.balance.obligation.models import RecoveryObligation
from ccnl_engine.balance.opening.provider.services import OpeningBalances
from ccnl_engine.balance.persistence.models import (
    SchemaMigration,
    StateOrigin,
    StateProducer,
    StoredState,
)
from ccnl_engine.balance.persistence.serializers import (
    stored_state_from_json,
    stored_state_to_json,
)
from ccnl_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from ccnl_engine.calendar.models import WorkCalendar
from ccnl_engine.calendar.payment.models import PaymentId
from ccnl_engine.compensation.home_work.inputs import HomeWorkFacts
from ccnl_engine.compensation.individual.inputs import IndividualElement
from ccnl_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from ccnl_engine.contribution.base.models import InpsBaseYtd
from ccnl_engine.contribution.ceiling.inputs import ContributionHistory
from ccnl_engine.contribution.exemption.inputs import (
    ContributionExemption,
    ExemptionMeasure,
    MothersExemption,
)
from ccnl_engine.employer.inputs import (
    AgriculturalZone,
    EmployerActivity,
    InailCoverage,
    TaxSector,
)
from ccnl_engine.employment.apprentice.inputs import ApprenticeshipProgramme, DualHours
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.change.inputs import EmploymentChange
from ccnl_engine.employment.duties.inputs import HigherDuties
from ccnl_engine.employment.fact.hours.inputs import ContributableHours, LevelHours
from ccnl_engine.employment.fact.inputs import (
    PublicEndOfService,
    WeeklyHours,
    WorkPattern,
)
from ccnl_engine.employment.fixed_term.inputs import NaspiExclusion
from ccnl_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from ccnl_engine.employment.lodging.inputs import LodgingHeating, ServiceLodging
from ccnl_engine.employment.period.inputs import (
    CollectiveDismissal,
    DismissalGround,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
)
from ccnl_engine.employment.rest_day.inputs import Weekday
from ccnl_engine.employment.rota.inputs import Rota
from ccnl_engine.employment.sharing.inputs import SharedWeeklyHours
from ccnl_engine.employment.spell.models import EmploymentSpell
from ccnl_engine.extra_month.balance.inputs import ImportedRatei
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind
from ccnl_engine.family.inputs import (
    Dependent,
    DependentRelationship,
    FamilyComposition,
)
from ccnl_engine.fund.health.stated.inputs import FundRate, FundRateBase
from ccnl_engine.interchange.request.serializers import (
    request_from_json,
    request_to_json,
)
from ccnl_engine.interchange.request.validators import validate_request_json
from ccnl_engine.interchange.state.services import (
    stored_closing_state,
    stored_imported_state,
)
from ccnl_engine.irpef.declaration.inputs import (
    ForeignTaxPaid,
    PriorYearTaxFacts,
    ShortfallDeferralRequest,
    SubstituteTaxRegime,
)
from ccnl_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from ccnl_engine.leave.balance.models import LeaveBalance
from ccnl_engine.pension_fund.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
)
from ccnl_engine.period.facts.holiday import PaidHolidayDays
from ccnl_engine.personal_withholding.damage.inputs import (
    DamageClaim,
    DamagedThing,
)
from ccnl_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from ccnl_engine.regime.impatriati.inputs import ImpatriatiRegime
from ccnl_engine.regime.models import EmploymentSector
from ccnl_engine.run.models import PayrollRunId
from ccnl_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from ccnl_engine.severance.provision.models import (
    TfrAdvancePaid,
    TfrFundBalance,
    TfrQuotaYtd,
)
from ccnl_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)
from ccnl_engine.tax_credit.recovery.models import RecoveryPlan
from ccnl_engine.variable_pay.commission.inputs import CommissionFacts
from ccnl_engine.withholding.deferral.inputs import DeferredShortfall
from ccnl_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
)

__all__ = [
    "AgriculturalZone",
    "Apprentice",
    "ApprenticeshipProgramme",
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
    "EarnedIncrements",
    "EmployerActivity",
    "EmploymentChange",
    "EmploymentPeriod",
    "EmploymentSector",
    "EmploymentSpell",
    "EngineMode",
    "ExemptionMeasure",
    "ExtraMonthKind",
    "FamilyComposition",
    "FixedTerm",
    "ForeignTaxPaid",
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
    "PriorYearTaxFacts",
    "PublicEndOfService",
    "RateUnit",
    "RecoveryObligation",
    "RecoveryPlan",
    "Rota",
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
    "StateOrigin",
    "StateProducer",
    "StoredState",
    "SubstituteTaxRegime",
    "SurtaxComponent",
    "SurtaxObligation",
    "TaxSector",
    "TerminationCause",
    "TfrAdvancePaid",
    "TfrFundBalance",
    "TfrQuotaYtd",
    "Weekday",
    "WeeklyHours",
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
