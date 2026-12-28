"""Variable work events for the period-first payroll engine.

Each event type carries the data needed to compute its gross amount and
accounting treatment (INPS, IRPEF, TFR bases).  Events are passed on
:class:`~ccnl_engine.period.requests.PeriodCalculationRequest` and
processed in ``calculate_period``.
"""

from __future__ import annotations

from ccnl_engine.absence.inputs import (
    AbsenceEvent,
    SickLeaveEvent,
)
from ccnl_engine.absence.insured.extraordinary.inputs import ExtraordinaryLeaveEvent
from ccnl_engine.absence.insured.hours.inputs import LeaveHours
from ccnl_engine.absence.insured.injury.inputs import WorkInjuryEvent
from ccnl_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    MaternityVariablePay,
    PaternityLeaveEvent,
)
from ccnl_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from ccnl_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from ccnl_engine.absence.insured.permit.inputs import (
    DisabilityPermitEvent,
    InsuredPermitKind,
)
from ccnl_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from ccnl_engine.absence.insured.rest.inputs import NursingRestEvent
from ccnl_engine.absence.insured.violence.inputs import GenderViolenceLeaveEvent
from ccnl_engine.absence.insured.weather.inputs import WeatherStopDay, WeatherStopEvent
from ccnl_engine.compensation.board.inputs import BoardLodgingEvent
from ccnl_engine.compensation.board.price.inputs import BoardTakenEvent
from ccnl_engine.compensation.hardship.inputs import HardshipWorkEvent
from ccnl_engine.compensation.meal.inputs import MealIndennityEvent
from ccnl_engine.compensation.polling_duty.inputs import PollingDutyEvent
from ccnl_engine.event.types import WORK_EVENT_TYPES, WorkEvent
from ccnl_engine.extra_month.monthly.inputs import MonthlyRateiEvent
from ccnl_engine.leave.flexibility.inputs import FlexibilityWeekEvent
from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.leave.study.inputs import StudyPermitEvent
from ccnl_engine.leave.study.models import StudyPermitKind
from ccnl_engine.leave.types import LeaveBucket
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
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from ccnl_engine.working_time.presence.inputs import PresenceWorkEvent
from ccnl_engine.working_time.separate.inputs import (
    SeparateWorkEvent,
    SeparateWorkKind,
    SeparateWorkTime,
)
from ccnl_engine.working_time.standby.inputs import StandbyEvent, StandbyKind
from ccnl_engine.working_time.training.inputs import TrainingHoursEvent

__all__ = [
    "WORK_EVENT_TYPES",
    "AbsenceEvent",
    "AbsentTeammateEvent",
    "ArrearsEvent",
    "BilateralFundEvent",
    "BoardLodgingEvent",
    "BoardTakenEvent",
    "BonusEvent",
    "CallBackEvent",
    "DisabilityPermitEvent",
    "DisciplinaryFineEvent",
    "ExtraordinaryLeaveEvent",
    "FlexibilityWeekEvent",
    "FringeEvent",
    "GenderViolenceLeaveEvent",
    "HardshipWorkEvent",
    "HolidayWorkEvent",
    "HolidayWorkKind",
    "HourlyParentalLeaveEvent",
    "InsuredPermitKind",
    "IntermittentAvailabilityEvent",
    "LeaveBucket",
    "LeaveHours",
    "LeaveTakenEvent",
    "MaternityLeaveEvent",
    "MaternityVariablePay",
    "MealIndennityEvent",
    "MilitaryRecallEvent",
    "MonthlyRateiEvent",
    "NightShiftEvent",
    "NoticeIndemnityEvent",
    "NursingRestEvent",
    "OvertimeEvent",
    "OvertimeKind",
    "ParentalLeaveEvent",
    "ParentalLeaveTaken",
    "PaternityLeaveEvent",
    "PieceworkEvent",
    "PollingDutyEvent",
    "PresenceWorkEvent",
    "SeparateWorkEvent",
    "SeparateWorkKind",
    "SeparateWorkTime",
    "ShiftKind",
    "ShiftWorkEvent",
    "SickLeaveEvent",
    "SicknessEpisode",
    "StandbyEvent",
    "StandbyKind",
    "StudyPermitEvent",
    "StudyPermitKind",
    "TerminationTFREvent",
    "TfrAdvanceEvent",
    "TrainingHoursEvent",
    "TravelAllowanceEvent",
    "WeatherStopDay",
    "WeatherStopEvent",
    "WelfareEvent",
    "WorkEvent",
    "WorkInjuryEvent",
]
