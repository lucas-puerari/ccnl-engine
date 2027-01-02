(
    """The types a request of :class:`~italian_payroll_engine.PayrollEngine`"""
    """ is built from."""
)

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.inputs import MaternityVariablePay
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.absence.insured.permit.inputs import InsuredPermitKind
from italian_payroll_engine.absence.insured.weather.inputs import WeatherStopDay
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.balance.serializers import STATE_TYPES
from italian_payroll_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption,
    ExemptionMeasure,
    MothersExemption,
)
from italian_payroll_engine.contribution.zone.models import AgriculturalZone
from italian_payroll_engine.employer.inputs import (
    EmployerProfile,
    Headcount,
    InailCoverage,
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
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.employment.inputs import Apprentice, Employment, Permanent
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
from italian_payroll_engine.event.types import WORK_EVENT_TYPES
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
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome
from italian_payroll_engine.leave.inputs import FerieDonation
from italian_payroll_engine.leave.study.models import StudyPermitKind
from italian_payroll_engine.pension_fund.inputs import (
    NoPensionFund,
    PaidAbsenceCashShares,
    PensionFundEnrolment,
)
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.inputs import PeriodFacts, PeriodInput
from italian_payroll_engine.personal_withholding.damage.inputs import (
    DamageClaim,
    DamagedThing,
)
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.regime.models import (
    EmployerActivity,
    EmploymentSector,
    SubstituteTaxRegime,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.severance.provision.models import TfrFundBalance
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.tax_credit.art15.inputs import Art15Expense, Art15Kind
from italian_payroll_engine.tax_credit.foreign.inputs import (
    EarlierYearTax,
    ForeignTaxPaid,
)
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.travel.inputs import DocumentedRefund
from italian_payroll_engine.withholding.assistance.inputs import (
    Form730Kind,
    Form730Line,
    Form730Settlement,
)
from italian_payroll_engine.withholding.deferral.inputs import ShortfallDeferralRequest
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkKind,
    OvertimeKind,
    ShiftKind,
)
from italian_payroll_engine.working_time.separate.inputs import (
    SeparateWorkKind,
    SeparateWorkTime,
)
from italian_payroll_engine.working_time.standby.inputs import StandbyKind
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
)
from italian_payroll_engine.working_time.supplement.models import SupplementWork
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan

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
            PaidAbsenceCashShares,
            PaidHolidayDays,
            PayrollRun,
            PensionFundEnrolment,
            PersonalWithholding,
            PersonalWithholdingKind,
            FerieDonation,
            LeaveHours,
            WeatherStopDay,
            PeriodFacts,
            CommissionFacts,
            DocumentedRefund,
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
