"""WorkEvent union type — the discriminated union of all payroll event types."""

from __future__ import annotations

from ccnl_engine.absence.inputs import (
    AbsenceEvent,
    SickLeaveEvent,
)
from ccnl_engine.absence.insured.extraordinary.inputs import ExtraordinaryLeaveEvent
from ccnl_engine.absence.insured.injury.inputs import WorkInjuryEvent
from ccnl_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from ccnl_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from ccnl_engine.absence.insured.permit.inputs import DisabilityPermitEvent
from ccnl_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from ccnl_engine.absence.insured.rest.inputs import NursingRestEvent
from ccnl_engine.absence.insured.violence.inputs import GenderViolenceLeaveEvent
from ccnl_engine.absence.insured.weather.inputs import WeatherStopEvent
from ccnl_engine.compensation.board.inputs import BoardLodgingEvent
from ccnl_engine.compensation.board.price.inputs import BoardTakenEvent
from ccnl_engine.compensation.hardship.inputs import HardshipWorkEvent
from ccnl_engine.compensation.meal.inputs import MealIndennityEvent
from ccnl_engine.compensation.polling_duty.inputs import PollingDutyEvent
from ccnl_engine.extra_month.monthly.inputs import MonthlyRateiEvent
from ccnl_engine.leave.flexibility.inputs import FlexibilityWeekEvent
from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.leave.study.inputs import StudyPermitEvent
from ccnl_engine.personal_withholding.fine.inputs import DisciplinaryFineEvent
from ccnl_engine.severance.advance.inputs import TfrAdvanceEvent
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.termination.inputs import TerminationTFREvent
from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
from ccnl_engine.variable_pay.arrears.inputs import ArrearsEvent
from ccnl_engine.variable_pay.crew.inputs import AbsentTeammateEvent
from ccnl_engine.variable_pay.inputs import (
    BilateralFundEvent,
    BonusEvent,
    FringeEvent,
    WelfareEvent,
)
from ccnl_engine.variable_pay.piecework.inputs import PieceworkEvent
from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from ccnl_engine.working_time.availability.inputs import (
    IntermittentAvailabilityEvent,
)
from ccnl_engine.working_time.call_back.inputs import CallBackEvent
from ccnl_engine.working_time.inputs import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from ccnl_engine.working_time.presence.inputs import PresenceWorkEvent
from ccnl_engine.working_time.separate.inputs import SeparateWorkEvent
from ccnl_engine.working_time.standby.inputs import StandbyEvent
from ccnl_engine.working_time.training.inputs import TrainingHoursEvent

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
    | MaternityLeaveEvent
    | PaternityLeaveEvent
    | GenderViolenceLeaveEvent
    | MilitaryRecallEvent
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
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    GenderViolenceLeaveEvent,
    MilitaryRecallEvent,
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
