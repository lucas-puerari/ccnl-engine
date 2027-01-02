# `italian_payroll_engine.events`

Passa gli eventi di lavoro in `PeriodFacts.events` quando calcoli una busta paga. Ogni evento modifica lordo, netto e costo del datore di lavoro secondo il proprio trattamento. Per le regole e le fasce CCNL, leggi [Straordinari e altri eventi](../engine/work-rules.md).

::: italian_payroll_engine.events.AbsenceEvent

::: italian_payroll_engine.events.ArrearsEvent

Per il reintegro, questo evento liquida le mensilità documentate, al netto delle somme già versate.

::: italian_payroll_engine.events.ReinstatementBackpayEvent

::: italian_payroll_engine.events.BilateralFundEvent

::: italian_payroll_engine.events.BonusEvent

::: italian_payroll_engine.events.DisabilityPermitEvent

::: italian_payroll_engine.events.ExtraordinaryLeaveEvent

::: italian_payroll_engine.events.FringeEvent

::: italian_payroll_engine.events.HolidayWorkEvent

::: italian_payroll_engine.events.HolidayWorkKind

::: italian_payroll_engine.events.HourlyParentalLeaveEvent
::: italian_payroll_engine.events.InsuredPermitKind

::: italian_payroll_engine.events.LeaveBucket

::: italian_payroll_engine.events.LeaveTakenEvent
::: italian_payroll_engine.events.FerieDonation
::: italian_payroll_engine.events.FlexibilityWeekEvent
::: italian_payroll_engine.events.MaternityLeaveEvent

::: italian_payroll_engine.events.MaternityVariablePay

::: italian_payroll_engine.events.MonthlyRateiEvent

::: italian_payroll_engine.events.NoticeIndemnityEvent

::: italian_payroll_engine.events.NursingRestEvent

::: italian_payroll_engine.events.BoardLodgingEvent

::: italian_payroll_engine.events.BoardTakenEvent

::: italian_payroll_engine.events.DisciplinaryFineEvent

::: italian_payroll_engine.events.HardshipWorkEvent

::: italian_payroll_engine.events.TrainingHoursEvent

::: italian_payroll_engine.events.CallBackEvent

::: italian_payroll_engine.events.SeparateWorkEvent

::: italian_payroll_engine.events.SeparateWorkKind

::: italian_payroll_engine.events.SeparateWorkTime

::: italian_payroll_engine.events.PieceworkEvent

::: italian_payroll_engine.events.AbsentTeammateEvent

::: italian_payroll_engine.events.PollingDutyEvent

::: italian_payroll_engine.events.StudyPermitEvent

::: italian_payroll_engine.events.StudyPermitKind

::: italian_payroll_engine.events.MealIndennityEvent

::: italian_payroll_engine.events.NightShiftEvent

::: italian_payroll_engine.events.OvertimeEvent

::: italian_payroll_engine.events.OvertimeKind

::: italian_payroll_engine.events.ParentalLeaveEvent

::: italian_payroll_engine.events.ParentalLeaveTaken

::: italian_payroll_engine.events.PaternityLeaveEvent

::: italian_payroll_engine.events.GenderViolenceLeaveEvent

::: italian_payroll_engine.events.MilitaryRecallEvent

::: italian_payroll_engine.events.PeriodId

::: italian_payroll_engine.events.LeaveHours

::: italian_payroll_engine.events.ShiftKind

::: italian_payroll_engine.events.ShiftWorkEvent

::: italian_payroll_engine.events.SickLeaveEvent

::: italian_payroll_engine.events.MedicalVisitEvent

La visita medica retribuita si indica con la data e, se fruita a ore, con le ore di permesso.

::: italian_payroll_engine.events.SicknessEpisode

::: italian_payroll_engine.events.SeriousIllnessKind

In un episodio di malattia, `serious_illness_kind` registra una condizione documentata, non l'idoneità prevista dal contratto. Il contratto seleziona le condizioni ammesse con `SicknessCumulation.qualifying_kinds`. Se l'insieme è vuoto, il flag `serious_illness` determina i limiti estesi.

Per l'art. 41 II del CCNL Poste Italiane servono un certificato specialistico attuale per una grave patologia elencata, l'invalidità civile certificata ai sensi della L. 68/99 oppure una terapia salvavita certificata collegata a una delle due condizioni.

::: italian_payroll_engine.events.InpsSicknessBase

::: italian_payroll_engine.events.SpettacoloSicknessBase

::: italian_payroll_engine.events.AgriculturalDays

::: italian_payroll_engine.events.StandbyEvent

::: italian_payroll_engine.events.IntermittentAvailabilityEvent

::: italian_payroll_engine.events.PresenceWorkEvent

::: italian_payroll_engine.events.StandbyKind

::: italian_payroll_engine.events.TerminationTFREvent

::: italian_payroll_engine.events.TfrAdvanceEvent

::: italian_payroll_engine.events.DocumentedRefund

::: italian_payroll_engine.events.TravelAllowanceEvent

::: italian_payroll_engine.events.FuelMileage

::: italian_payroll_engine.events.WageSupportEvent

::: italian_payroll_engine.events.WeatherStopDay

::: italian_payroll_engine.events.WeatherStopEvent

::: italian_payroll_engine.events.WelfareEvent

::: italian_payroll_engine.events.WorkEvent

::: italian_payroll_engine.events.WorkInjuryEvent
