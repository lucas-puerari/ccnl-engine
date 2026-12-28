"""The types a request of :class:`~ccnl_engine.PayrollEngine` is built from."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.hours.inputs import LeaveHours
from ccnl_engine.absence.insured.inputs import MaternityVariablePay
from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from ccnl_engine.absence.insured.permit.inputs import InsuredPermitKind
from ccnl_engine.absence.insured.weather.inputs import WeatherStopDay
from ccnl_engine.agreement.types import TaxSector
from ccnl_engine.balance.serializers import STATE_TYPES
from ccnl_engine.calendar.inputs import CalendarOverride, CalendarOverrideReason
from ccnl_engine.calendar.models import WorkCalendar
from ccnl_engine.compensation.home_work.inputs import HomeWorkFacts
from ccnl_engine.compensation.individual.inputs import IndividualElement
from ccnl_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from ccnl_engine.contribution.ceiling.inputs import ContributionHistory
from ccnl_engine.contribution.exemption.inputs import (
    ContributionExemption,
    ExemptionMeasure,
    MothersExemption,
)
from ccnl_engine.contribution.zone.models import AgriculturalZone
from ccnl_engine.employer.inputs import EmployerProfile, Headcount, InailCoverage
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
from ccnl_engine.employment.fixed_term.inputs import FixedTerm, NaspiExclusion
from ccnl_engine.employment.inputs import Apprentice, Employment, Permanent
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
from ccnl_engine.event.types import WORK_EVENT_TYPES
from ccnl_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from ccnl_engine.family.inputs import (
    Dependent,
    DependentRelationship,
    FamilyComposition,
)
from ccnl_engine.fund.health.stated.inputs import FundRate, FundRateBase
from ccnl_engine.irpef.declaration.inputs import PriorYearTaxFacts
from ccnl_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from ccnl_engine.irpef.prior.inputs import PriorEmployerIncome
from ccnl_engine.leave.study.models import StudyPermitKind
from ccnl_engine.pension_fund.inputs import NoPensionFund, PensionFundEnrolment
from ccnl_engine.period.facts.holiday import PaidHolidayDays
from ccnl_engine.period.inputs import PeriodFacts, PeriodInput
from ccnl_engine.personal_withholding.damage.inputs import (
    DamageClaim,
    DamagedThing,
)
from ccnl_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from ccnl_engine.regime.impatriati.inputs import ImpatriatiRegime
from ccnl_engine.regime.models import (
    EmployerActivity,
    EmploymentSector,
    SubstituteTaxRegime,
)
from ccnl_engine.run.models import PayrollRun
from ccnl_engine.run.types import PeriodId
from ccnl_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from ccnl_engine.severance.provision.models import TfrFundBalance
from ccnl_engine.sickness.diagnosis import SeriousIllnessKind
from ccnl_engine.tax_credit.art15.inputs import Art15Expense, Art15Kind
from ccnl_engine.tax_credit.foreign.inputs import EarlierYearTax, ForeignTaxPaid
from ccnl_engine.variable_pay.commission.inputs import CommissionFacts
from ccnl_engine.withholding.assistance.inputs import (
    Form730Kind,
    Form730Line,
    Form730Settlement,
)
from ccnl_engine.withholding.deferral.inputs import ShortfallDeferralRequest
from ccnl_engine.working_time.inputs import (
    HolidayWorkKind,
    OvertimeKind,
    ShiftKind,
)
from ccnl_engine.working_time.separate.inputs import SeparateWorkKind, SeparateWorkTime
from ccnl_engine.working_time.standby.inputs import StandbyKind
from ccnl_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
)
from ccnl_engine.working_time.supplement.models import SupplementWork
from ccnl_engine.year.competence.inputs import CompetenceYearPlan
from ccnl_engine.year.tax_year.inputs import TaxYearPlan

if TYPE_CHECKING:
    from collections.abc import Mapping

__all__ = ["REQUEST_TYPES"]

#: Every type a request may contain, keyed by the tag it is written with:
#: the request types, what they hold and the types of an opening state.
REQUEST_TYPES: Mapping[str, type] = MappingProxyType({
    **STATE_TYPES,
    **{
        cls.__name__: cls
        for cls in (
            *WORK_EVENT_TYPES,
            AgriculturalZone,
            Apprentice,
            ApprenticeshipProgramme,
            CalendarOverride,
            CalendarOverrideReason,
            CompetenceYearPlan,
            CollectiveDismissal,
            ContributableHours,
            LevelHours,
            ContributionHistory,
            CurrentYearTaxFacts,
            DamageClaim,
            DamagedThing,
            Dependent,
            DualHours,
            DependentRelationship,
            EmployerActivity,
            EmployerProfile,
            Employment,
            EarnedIncrements,
            SeniorityPromotion,
            SecondLevelAgreement,
            SecondLevelElement,
            SecondLevelRate,
            RateUnit,
            FundRate,
            FundRateBase,
            SupplementWork,
            EmploymentChange,
            EmploymentPeriod,
            EmploymentSector,
            ExtraMonthKind,
            ExtraMonthSchedule,
            FamilyComposition,
            FixedTerm,
            ForeignTaxPaid,
            EarlierYearTax,
            Headcount,
            HigherDuties,
            ImpatriatiRegime,
            PriorEmployerIncome,
            Form730Settlement,
            Form730Line,
            Form730Kind,
            Art15Expense,
            ContributionExemption,
            ExemptionMeasure,
            MothersExemption,
            Art15Kind,
            HolidayWorkKind,
            InsuredPermitKind,
            InailCoverage,
            IncomeEstimateQuality,
            IndividualElement,
            ParentalLeaveTaken,
            DismissalGround,
            MaternityVariablePay,
            NaspiCase,
            NaspiExclusion,
            NoPensionFund,
            OvertimeKind,
            PaidHolidayDays,
            PayrollRun,
            PensionFundEnrolment,
            PersonalWithholding,
            PersonalWithholdingKind,
            LeaveHours,
            WeatherStopDay,
            PeriodFacts,
            CommissionFacts,
            HomeWorkFacts,
            PeriodId,
            PeriodInput,
            Permanent,
            PriorYearTaxFacts,
            PublicEndOfService,
            SeniorityFact,
            SenioritySource,
            SeriousIllnessKind,
            SharedWeeklyHours,
            SeparateWorkKind,
            SeparateWorkTime,
            ShiftKind,
            ShortfallDeferralRequest,
            StandbyKind,
            StudyPermitKind,
            SubstituteTaxRegime,
            TaxSector,
            TaxYearPlan,
            TerminationCause,
            TfrFundBalance,
            WeeklyHours,
            Weekday,
            Rota,
            ServiceLodging,
            LodgingHeating,
            WorkCalendar,
            WorkerCategory,
            WorkPattern,
        )
    },
})
