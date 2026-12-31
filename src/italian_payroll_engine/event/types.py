"""WorkEvent union type — the discriminated union of all payroll event types."""

from __future__ import annotations

from italian_payroll_engine.absence.inputs import (
    AbsenceEvent,
    SickLeaveEvent,
)
from italian_payroll_engine.absence.insured.extraordinary.inputs import (
    ExtraordinaryLeaveEvent,
)
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from italian_payroll_engine.absence.insured.permit.inputs import DisabilityPermitEvent
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.absence.insured.rest.inputs import NursingRestEvent
from italian_payroll_engine.absence.insured.support.inputs import WageSupportEvent
from italian_payroll_engine.absence.insured.violence.inputs import (
    GenderViolenceLeaveEvent,
)
from italian_payroll_engine.absence.insured.weather.inputs import WeatherStopEvent
from italian_payroll_engine.compensation.board.inputs import BoardLodgingEvent
from italian_payroll_engine.compensation.board.price.inputs import BoardTakenEvent
from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
from italian_payroll_engine.compensation.meal.inputs import MealIndennityEvent
from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.extra_month.monthly.inputs import MonthlyRateiEvent
from italian_payroll_engine.leave.flexibility.inputs import FlexibilityWeekEvent
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.study.inputs import StudyPermitEvent
from italian_payroll_engine.personal_withholding.fine.inputs import (
    DisciplinaryFineEvent,
)
from italian_payroll_engine.severance.advance.inputs import TfrAdvanceEvent
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from italian_payroll_engine.variable_pay.crew.inputs import AbsentTeammateEvent
from italian_payroll_engine.variable_pay.inputs import (
    BilateralFundEvent,
    BonusEvent,
    FringeEvent,
    WelfareEvent,
)
from italian_payroll_engine.variable_pay.piecework.inputs import PieceworkEvent
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.availability.inputs import (
    IntermittentAvailabilityEvent,
)
from italian_payroll_engine.working_time.call_back.inputs import CallBackEvent
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.presence.inputs import PresenceWorkEvent
from italian_payroll_engine.working_time.separate.inputs import SeparateWorkEvent
from italian_payroll_engine.working_time.standby.inputs import StandbyEvent
from italian_payroll_engine.working_time.training.inputs import TrainingHoursEvent

__all__ = ["WORK_EVENT_TYPES", "WorkEvent"]

WorkEvent = (
    OvertimeEvent
    | NightShiftEvent
    | HolidayWorkEvent
    | ShiftWorkEvent
    | StandbyEvent
    | IntermittentAvailabilityEvent
    | PresenceWorkEvent
    | AbsenceEvent
    | SickLeaveEvent
    | SicknessEpisode
    | MedicalVisitEvent
    | MaternityLeaveEvent
    | PaternityLeaveEvent
    | GenderViolenceLeaveEvent
    | MilitaryRecallEvent
    | WageSupportEvent
    | WeatherStopEvent
    | ParentalLeaveEvent
    | DisabilityPermitEvent
    | NursingRestEvent
    | HourlyParentalLeaveEvent
    | NoticeIndemnityEvent
    | ExtraordinaryLeaveEvent
    | WorkInjuryEvent
    | BonusEvent
    | FringeEvent
    | TravelAllowanceEvent
    | WelfareEvent
    | ArrearsEvent
    | ReinstatementBackpayEvent
    | BilateralFundEvent
    | TerminationTFREvent
    | TfrAdvanceEvent
    | LeaveTakenEvent
    | FlexibilityWeekEvent
    | BoardLodgingEvent
    | BoardTakenEvent
    | DisciplinaryFineEvent
    | MealIndennityEvent
    | HardshipWorkEvent
    | TrainingHoursEvent
    | CallBackEvent
    | SeparateWorkEvent
    | PollingDutyEvent
    | StudyPermitEvent
    | PieceworkEvent
    | AbsentTeammateEvent
    | MonthlyRateiEvent
)

#: The classes of :data:`WorkEvent`, for ``isinstance`` checks.
WORK_EVENT_TYPES: tuple[type[WorkEvent], ...] = (
    OvertimeEvent,
    NightShiftEvent,
    HolidayWorkEvent,
    ShiftWorkEvent,
    StandbyEvent,
    PresenceWorkEvent,
    IntermittentAvailabilityEvent,
    AbsenceEvent,
    SickLeaveEvent,
    SicknessEpisode,
    MedicalVisitEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    GenderViolenceLeaveEvent,
    MilitaryRecallEvent,
    WageSupportEvent,
    WeatherStopEvent,
    ParentalLeaveEvent,
    DisabilityPermitEvent,
    NursingRestEvent,
    HourlyParentalLeaveEvent,
    NoticeIndemnityEvent,
    ExtraordinaryLeaveEvent,
    WorkInjuryEvent,
    BonusEvent,
    FringeEvent,
    TravelAllowanceEvent,
    WelfareEvent,
    ArrearsEvent,
    ReinstatementBackpayEvent,
    BilateralFundEvent,
    TerminationTFREvent,
    TfrAdvanceEvent,
    LeaveTakenEvent,
    FlexibilityWeekEvent,
    BoardLodgingEvent,
    BoardTakenEvent,
    DisciplinaryFineEvent,
    MealIndennityEvent,
    HardshipWorkEvent,
    TrainingHoursEvent,
    CallBackEvent,
    SeparateWorkEvent,
    PollingDutyEvent,
    StudyPermitEvent,
    PieceworkEvent,
    AbsentTeammateEvent,
    MonthlyRateiEvent,
)
