# Work rules (L3)

Use `PeriodFacts.events` to price work beyond the monthly base. For example, overtime raises gross pay and an unpaid absence reduces it.

Variable work data for a payroll run (overtime, absences, sick leave,
supplements, benefits, bonuses) is passed as work events in
`PeriodFacts.events`: on `PeriodInput.facts` for one run, or in
`CompetenceYearPlan.periods` keyed by month or by run id for a year. Events are part
of the run and change the
result according to the treatment in the table below. For example, overtime
raises `period_gross`; an unpaid absence is reported in
`unpaid_absence_deduction`; a bilateral fund contribution changes only
`period_net` and `period_employer_cost`. Each event appears as pay items in
`result.pay_items`.

Import work event types from `ccnl_engine.events`. Import `PeriodFacts` and
`PeriodInput` from `ccnl_engine`.

```python
--8<-- "docs/examples/event/example.py"
```

---

## Event types

Events are frozen dataclasses and use dates appropriate to their type. A
one-day event usually has `event_date`; an episode or leave has a start and
end date. Monetary amounts use `Decimal` and are validated on construction.

| Event | Guide |
|---|---|
| `OvertimeEvent` | [Input and treatment](#overtimeevent) |
| `NightShiftEvent` | [Input and treatment](#nightshiftevent) |
| `HolidayWorkEvent` | [Input and treatment](#holidayworkevent) |
| `ShiftWorkEvent` | [Input and treatment](#shiftworkevent) |
| `AbsenceEvent` | [Input and treatment](#absenceevent) |
| `SicknessEpisode` | [Input and treatment](#sicknessepisode) |
| `MaternityLeaveEvent` | [Input and treatment](#maternityleaveevent) |
| `PaternityLeaveEvent` | [Input and treatment](#paternityleaveevent) |
| `ParentalLeaveEvent` | [Input and treatment](#parentalleaveevent) |
| `DisabilityPermitEvent` | [Input and treatment](#disabilitypermitevent) |
| `BoardLodgingEvent` | [Input and treatment](#boardlodgingevent) |
| `MealIndennityEvent` | [Input and treatment](#mealindennityevent) |
| `NursingRestEvent` | [Input and treatment](#nursingrestevent) |
| `ExtraordinaryLeaveEvent` | [Input and treatment](#extraordinaryleaveevent) |
| `WorkInjuryEvent` | [Input and treatment](#workinjuryevent) |
| `WeatherStopEvent` | [Input and treatment](#weatherstopevent) |
| `SickLeaveEvent` | [Input and treatment](#sickleaveevent) |
| `FringeEvent` | [Input and treatment](#fringeevent) |
| `WelfareEvent` | [Input and treatment](#welfareevent) |
| `TravelAllowanceEvent` | [Input and treatment](#travelallowanceevent) |
| `StandbyEvent` | [Input and treatment](#standbyevent) |
| `BonusEvent` | [Input and treatment](#bonusevent) |
| `BilateralFundEvent` | [Input and treatment](#bilateralfundevent) |
| `ArrearsEvent` | [Input and treatment](#arrearsevent) |
| `TerminationTFREvent` | [Input and treatment](#terminationtfrevent) |
| `PresenceWorkEvent` | [Input and treatment](#presenceworkevent) |
| `TfrAdvanceEvent` | [Input and treatment](#tfradvanceevent) |
| `LeaveTakenEvent` | [Input and treatment](#leavetakenevent) |
| `StudyPermitEvent` | [Input and treatment](#studypermitevent) |
| `PieceworkEvent` | [Input and treatment](#pieceworkevent) |
| `AbsentTeammateEvent` | [Input and treatment](#absentteammateevent) |
| `PollingDutyEvent` | [Input and treatment](#pollingdutyevent) |

### Event input and treatment reference

See [Event API](../api/events.md) for constructor fields and defaults.

#### OvertimeEvent

`hours`, `hourly_rate` (default `None`: the CCNL hourly base), `multiplier` (default `None`: from the CCNL band), `kind` (`OvertimeKind`, default `WEEKDAY`).

Pay `hours × hourly_rate × multiplier`; INPS and IRPEF, TFR as [below](#overtime-and-premiums-in-the-tfr-base)

#### NightShiftEvent

`supplement_amount` or `hours`. Night-work supplement; INPS and IRPEF, TFR as below

#### HolidayWorkEvent

`supplement_amount` or `hours`, `kind` (`HolidayWorkKind`, default `HOLIDAY`).

Public holiday, Sunday or weekly rest-day supplement; INPS and IRPEF, TFR as below

#### ShiftWorkEvent

`supplement_amount` or `hours` and `kind` (`ShiftKind`).

Shift allowance; INPS and IRPEF, TFR as below

#### AbsenceEvent

`hours`, `hourly_rate` (default `None`: the CCNL quota), `working_days`, `end_date`, `suspends_accrual`, `reason`, `no_pay_due`. Unpaid absence deducted from pay; reduces the INPS and TFR base

#### SicknessEpisode

`episode_id`, `started_on`, `ended_on`, `relapse_of`, `prior_worked_days` (fixed-term), `hospital_stays`, `has_dependants`, `serious_illness`. Sickness episode; the engine derives the deduction, INPS indemnity, CCNL integration and carenza pay of the days in the run's month; see [Sickness](#sickness)

#### MaternityLeaveEvent

`started_on`, `ended_on`, `maternity_base_pay`, `first_day_of_leave`. Compulsory maternity leave; the engine derives the deduction, the INPS indemnity it advances and the CCNL top-up of the days in the run's month; see [Maternity leave and work injury](work-rules-events.md#maternity-and-paternity-leave)

#### PaternityLeaveEvent

`days`, `paternity_base_pay`. Compulsory paternity leave (10 days, 20 for a multiple birth); the engine derives the deduction and the INPS indemnity it advances for the days in the run's month; see [Maternity leave and work injury](work-rules-events.md#maternity-and-paternity-leave)

#### ParentalLeaveEvent

`started_on`, `ended_on`, `child_born_on`, `taken` (`ParentalLeaveTaken`), `protection_ended_on`, `single_parent`, `parental_base_pay`. Parental leave of an employee for a child born to the couple; the engine derives the deduction and the INPS indemnity at 30% or 80% of each day; see [Maternity leave and work injury](work-rules-events.md#maternity-and-paternity-leave)

#### DisabilityPermitEvent

`days`, `hours` (`LeaveHours`: `day`, `hours`), `kind`, `permit_base_pay`. Days and hours of permit to assist a person with a serious disability (L. 104/1992 art. 33 c. 3); the engine deducts them and pays them back in full as the INPS indemnity it advances; `kind` states instead the ten medical hours of L. 106/2025 or a marriage leave; see [Maternity leave and work injury](work-rules-events.md#maternity-and-paternity-leave)

#### BoardLodgingEvent

`event_date`, `days`. Days of the month a live-in domestic worker does not take the board and lodging provided in kind (CCNL lavoro domestico artt. 17 c. 7, 18 c. 1, 24 c. 2, 27 c. 9, 29 c. 7): the engine pays their value in cash, the monthly value in kind over 30 times the days (Art. 36 c. 3, 6.66 a day in 2026); the TFR base is unchanged, as the value of the whole month is already in it

#### MealIndennityEvent

`event_date`, `days`. Days of the month a domestic worker on 6 or more hours with continuous presence is owed a meal the employer does not give (CCNL lavoro domestico art. 14 c. 8): the engine pays its valore convenzionale, `CCNLParameters.meal_indennity_daily` (Tabella F 2026: 2.33), times the days

#### NursingRestEvent

`hours` (`LeaveHours`: `day`, `hours`), `child_born_on`. Hours of daily rest in the first year of a child (D.Lgs. 151/2001 artt. 39-41); the engine deducts them at the CCNL hourly base and pays them back in full as the INPS indemnity it advances; see [Maternity leave and work injury](work-rules-events.md#maternity-and-paternity-leave)

#### ExtraordinaryLeaveEvent

`started_on`, `ended_on`, `last_fixed_pay`. Extraordinary leave to assist a person with a serious disability (D.Lgs. 151/2001 art. 42 c. 5); the engine deducts the days and pays the INPS indemnity it advances, up to the yearly maximum; see [Maternity leave and work injury](work-rules-events.md#maternity-and-paternity-leave)

#### WorkInjuryEvent

`injury_on`, `ended_on`, `inail_extra_months_pay`, `inail_ferie_pay`, `unjustified_absence_hours_before`, `disease_days_before` (occupational disease only), `contractual_wage_by_year`, `top_up_days_in_year`. Temporary inability after a work injury; the engine derives the deduction, the waiting period, the INAIL indemnity (advanced or not) and the CCNL top-up; see [Maternity leave and work injury](work-rules-events.md#maternity-and-paternity-leave)

#### WeatherStopEvent

`days` (`WeatherStopDay`: `day`, `hours`, `on_site`), `pending_hours`, `days_in_year`, `other_cause`, `daily_pay_before`. Hours of a month the weather stops a building site, or days of CISOA of a farm worker; the engine derives the wage guarantee of INPS the employer advances and, on a line of its own, the rest of the pay the employer owes for the hours on the site; the hours stay out of `ordinary_hours_worked`; see [Maternity leave and work injury](work-rules-events.md#maternity-and-paternity-leave) and [CISOA](work-rules-taxed-events.md#days-of-cisoa-of-a-farm-worker)

#### SickLeaveEvent

`amount`, `sick_days`, `waiting_period_days`. Sick pay the caller computed: an override of the engine, never payable; INPS and IRPEF, no TFR

#### FringeEvent

`amount`. Fringe benefit (art. 51 c. 3 TUIR); exempt while the year total stays within the threshold, then the whole year total is taxable; see [Fringe benefits](work-rules-taxed-events.md#fringe-benefits)

#### WelfareEvent

`amount`. Welfare benefit; exempt from INPS and IRPEF, no TFR

#### TravelAllowanceEvent

`days`, `outside_municipality`, `meals_lodging` (required), `daily_amount` or `hours_away`, `tfr_base`, `abroad`, `host_province`. Daily travel allowance (indennità di trasferta), paid in cash; outside the comune exempt from IRPEF and INPS up to 46.48 a day (77.47 abroad), reduced by one third or two thirds when meals or lodging are reimbursed or provided (art. 51 c. 5 TUIR, art. 12 c. 2 L. 153/1969); within the comune income in full.

Without `daily_amount` the CCNL `work_rules.travel_allowance` amount of the span of `hours_away` is paid (Logistica travelling staff, art. 62), or, for a CCNL that pays by meals and lodging (`quotas`, Federmeccanica art. 7), the whole trasferta for two meals and the overnight stay, otherwise each meal and the overnight stay at their quota, as the event states them (`meals`, `overnight`).

The TFR base takes nothing, the whole, or the part above the exemption, as `tfr_base` or the CCNL says; a `trasfertista` (art. 51 c. 6) is rejected.

Federmeccanica art. 7: `harsh_site` raises each amount by 10% (high mountains, underground), `sick_days` and `sick_days_before` (those another event or run already paid) limit the days of illness away to ten, and `travel_hours`, the hours of travel outside the working hours of each day of the event (the days of travel are an event of their own), are paid 85% of the hourly pay each, taxed as wage; when not stated the allowance is paid (without one the event is refused) and a notice that does not block names the field (0 for none), but not for a quadro, level A1 or the role `personale_direttivo`, which has no such pay.

Edilizia ANCE operai art. 21 A: on the days with the overnight stay `host_province` is the province of the works, whose higher indennità territoriale is paid for the ordinary hours of those days as ordinary pay

#### StandbyEvent

`kind` (`StandbyKind`: hours, worked day, rest day, holiday, week, week with holiday, week with holiday and rest day; night, residential day and residential month at a flat amount each, as Cooperative sociali and RSA AIOP art. 60 pay them), `quantity`, `calls`. Standby pay (reperibilità) at the CCNL `work_rules.standby_rules` rates of the worker's level band in force on the event date, plus the CCNL fee per call with an intervention; income for IRPEF and INPS; TFR as the CCNL rules say (Federmeccanica: excluded).

A CCNL or a date without rates rejects the event (`MissingRuleError`)

#### BonusEvent

`amount`, `kind`, `agreement_signed_on`. One-off bonus; `kind` selects ordinary IRPEF, the PdR regime or the renewal regime

#### BilateralFundEvent

`employee_amount`, `employer_amount`, `in_cassa_edile_share`, `fund`, `employer_amount_taxable`. Bilateral or health fund contribution, the employer part in the IRPEF base when `employer_amount_taxable`; see [Pay components](pay-components-funds.md#bilateral-funds-fondi-bilaterali)

#### ArrearsEvent

`amount`, `separate_tax_rate` (optional), `reference_period`, `in_tfr_base`. Renewal arrears; see [Renewal arrears](work-rules-taxed-events.md#renewal-arrears)

#### TerminationTFREvent

For a death covered by a CCNL minimum-service clause, set
`eligible_death_survivor=True` only for the surviving spouse or a minor child
already cohabiting with and dependent on the worker. `False` pays ordinary
TFR and notice; omitted eligibility pays ordinary amounts with a provisional
notice. The fact is recorded on the TFR event and also selects the death
notice band when both events are in the same run. A worker still on probation,
a fixed-term worker, and a worker already past the minimum keep ordinary service.

`amount`, `separate_tax_rate` (both optional).

TFR settlement at cessazione (art. 19 TUIR); see [TFR settlement](pay-components.md#settlement-at-the-termination)

#### PresenceWorkEvent

`hours`, `night_hours`, `level_code`, `rest_day_or_holiday`. Work asked for in a night of presence, at the hourly pay of its level (`work_rules.presence_work`), with one premium; income for IRPEF, INPS and TFR; see [Night care and relief carers](domestic-work.md#night-care-and-relief-carers)

#### TfrAdvanceEvent

`amount`, or none for the quota of the month.

TFR paid in advance, taxed apart by an employer that withholds tax; see [TFR advance](work-rules-taxed-events.md#tfr-advance-during-the-employment)

#### LeaveTakenEvent

`bucket` (`LeaveBucket`: `ferie`, `rol`, `ex_festivita`, `banca_ore`), `quantity` (days of ferie, hours of a permit).

Paid leave taken: no pay of its own (the monthly pay holds it), it consumes the balance of its bucket; see [Paid leave](#paid-leave-ferie-rol-and-ex-festivita)

#### StudyPermitEvent

`kind` (`StudyPermitKind`: `exam_preparation`, `right_to_study`, `compulsory_schooling`, `university_exam`, `graduation_exam`), `hours`, `hours_taken_before`. Paid study permit: the monthly pay holds it; hours past the CCNL allowance, in proportion for a part-time worker when the CCNL says so, are refused. For an exam-specific allowance, use one event per exam, state only that exam's scheduled paid hours and leave `hours_taken_before` at zero. A CCNL may require a role, such as `sales_rep`, to grant those hours.

#### PieceworkEvent

`hours`, `profit`, `guarantee`, `average_profit`, `already_paid`. Piecework of a pay period: the profit (utile di cottimo) paid on top of the monthly pay, topped up to the minimum of the CCNL (`work_rules.piecework`), a share of the hourly minimo of the level for each hour (Federmeccanica art. 2: 0.87% to 0.98%; Chimica affini PMI art. 28: 5%, the contingenza of 1994 taken off the minimo by `base_deduction`); for the hours of a settling tariff or of the indirect works of a steel crew, to a share of an average profit.

A long job is counted at its end: the event of the whole job takes off the advances stated in `already_paid`. The overtime, night, holiday and shift premiums of a worker with the role `cottimista` are measured on the hour raised by the minimum share (p. 121), with or without an event; a month with piecework and such premiums, the roles not stated, has a notice that does not block and names the role.

Income for IRPEF, INPS and TFR (out of the TFR where `supplement_tfr.piecework` says so); a CCNL without the rule refuses it.

Refused where the profit is an element of the hours (`work_rules.piecework.element`, Edilizia ANCE operai): state an `IndividualElement` of that code

#### AbsentTeammateEvent

`absent_pay`, `sharers`. Day of an absent member of the crew shared in equal parts among those who did the work (`work_rules.crew_cover`; Federmeccanica, steel plants, art. 9).

Income for IRPEF, INPS and TFR; refused where the CCNL or the sub-sector has no such clause

#### PollingDutyEvent

`days`, `compensatory_rest`. Electoral duty on rest days, non-working days or holidays (L. 69/1992 art. 1): one daily quota of the monthly pay each, on top of it, or a compensatory rest that changes nothing
### Overtime multiplier

D.Lgs. 66/2003 art. 5 c. 5 leaves the overtime supplement to the CCNL and
sets no statutory rate, so the engine has no default multiplier.

| `multiplier` | CCNL band of `kind` | Paid with | Decision and status |
|---|---|---|---|
| `None` | present | `1 + band` | `overtime` decision `ccnl_overtime_band_applied`, origin `engine`, citing the band and its source |
| `None` | absent | nothing: `MissingRuleError` | the run is rejected; its remediation says to pass an explicit multiplier |
| explicit | equal to a band | the caller's value | `caller_supplied` decision only |
| explicit | different | the caller's value | `caller_supplied` decision and a `provisional` issue `caller_multiplier_differs_from_ccnl` with both values |
| explicit | absent | the caller's value | `caller_supplied` decision only |

A caller-supplied multiplier, matching a band or not, is a
`caller_supplied_rule` blocker: the result is not payable until the value is
validated outside the engine.

`kind` selects the band: `WEEKDAY` (straordinario diurno), `NIGHT`, `HOLIDAY`,
`REST_DAY` or `NIGHT_HOLIDAY`, matched against the `applies_to_kinds` of the
CCNL `work_rules.time_supplements.overtime_bands`. `REST_DAY` is overtime on the
weekly rest day for the CCNLs that pay it apart from the public holidays
(Logistica travelling staff, art. 13 c. 6: 30% on Saturday and Sunday, 65% on
the festività); a CCNL without a `rest_day` band pays it with its `HOLIDAY`
band. `HOLIDAY_COMPENSATORY_REST` and `NIGHT_HOLIDAY_COMPENSATORY_REST` are the
overtime of a holiday for which the worker takes a compensatory rest
(metalmeccanico: 35% in place of 55%). The rest must really be given: without it
the overtime is `HOLIDAY` or `NIGHT_HOLIDAY`, at the full rate. A CCNL without
such a band pays it as `HOLIDAY` or `NIGHT_HOLIDAY`. `REST_DAY` is daytime
overtime: at night state `NIGHT_HOLIDAY` where the CCNL pays the rest day like a
holiday, and `NIGHT` where its festive premium is for the holidays alone
(Turismo art. 220: ten night hours of a level 4 on the rest day are 157.74, and
177.46 on a holiday). `SUNDAY` and `NIGHT_SUNDAY` are the Sunday of a worker who
rests on another day. Stated on the weekly rest day of the run
(`Employment.weekly_rest_day`, Sunday unless stated), they are paid as sent, and
where the CCNL pays the rest day otherwise the run adds the provisional issue
`sunday_overtime_on_the_weekly_rest_day`, which names `REST_DAY`. The band used
is the first tier: the percentage band with code `OT_*` that has no hour
threshold and no context condition. When the CCNL also has bands that start
beyond an hour threshold, the hours of the event are split between them and paid
at the weighted multiplier (`hour_tiers` in the decision):

- a weekly threshold (commercio: 15% up to 48 weekly hours, 20% beyond) from
  `weekly_hours_before`;
- a weekly threshold on part-time supplementary hours (autoscuole: 18% from the
  second hour of the week) from the supplementary events of the same week,
  Monday to Sunday, by `event_date`. State each week as its own event. A week
  that starts in the month before may hold hours an earlier run paid: state
  them in `weekly_supplementary_hours_before`, or the run carries the notice
  `overtime_supplementary_week_unknown`, which does not block it;
- a daily threshold (metalmeccanico: 25% for the first two hours, 30% beyond)
  from the overtime events of the same `event_date`, counted in the order of
  the request. Every hour of overtime counts, by day or at night, on Saturday,
  a rest day or a holiday, banked or with a caller multiplier; supplementary,
  elastic and multi-week hours do not. State each day as its own event and
  the hours of one day in the order they were worked;
- a daily threshold on the hours *worked*, the ordinary ones included
  (`daily_count: worked`: portieri from the 10th hour of the day, terme past
  8 hours on the rest day), from `daily_hours_before`, which also places the
  later overtime of its date. Overtime of the weekly rest day (`REST_DAY`, or
  `SUNDAY` when Sunday is the rest day) can leave it out: the holiday work and
  the earlier overtime of the date are the whole day. The two are different
  hours: an hour stated in both events is paid its premium twice;
- with both, an hour takes the higher of the two tiers it reached; a single
  band with a daily and a weekly threshold needs both.

A tier that cannot be placed leaves its hours at the lower one and the run is
`provisional` with issue `overtime_tier_not_applied`: a weekly tier without
`weekly_hours_before`; a daily tier on a date holding more than 24 overtime
hours, a total and not a day; supplementary hours beyond those a week leaves up
to the full time, a total of several weeks; a daily tier on the hours worked, for overtime of
any other day or kind, without `daily_hours_before`. Pass an explicit multiplier
for the hours beyond the threshold (a multiplier equal to a higher tier raises
no difference issue). A tier paid although its clause leaves out a case no
event states (metalmeccanico: 50% past two Saturday hours, repair and
maintenance excepted) carries the notice `overtime_tier_exception_not_checked`,
which does not block the run. Overtime of a
CCNL with a rate of its own for the workers on shifts (Telecomunicazioni: 40% at
night and not 50%; Energia: the weekday overtime of the quadri) is paid as that
of a worker not on shifts, with the notice `overtime_shift_status_unknown`,
until `in_periodic_shift` is stated. Where the week of the third shift has an
hour of its own (Area comunicazione: 36 hours at the same pay, the month over 156 and
not 173), `third_shift_week` on the overtime, holiday or night event of a worker who
rotates prices it on that hour; unstated, the hour is that of the other weeks, with the
notice `third_shift_week_unknown`, which does not block. A CCNL whose bands for the kind all start beyond a
threshold, or are not in force on the event date gives no multiplier. A
kind with no percentage band but a band in EUR per hour (`indennita_per_hour`:
the PA tables of fixed hourly amounts, e.g. the scuola ATA Tabella E1.7) is
paid that amount for each hour in place of `hourly_rate`, with multiplier 1.
A band that lists `levels` applies only to those levels. The derived band is a payable rule of `overtime`: its
provenance status is reported in `capability_report.rule_sources`.

```python
from datetime import date
from decimal import Decimal

from ccnl_engine.events import OvertimeEvent, OvertimeKind

# Metalmeccanico OT_NOTTURNO 50%: 2 h x 15.00 EUR x 1.50 = 45.00 EUR.
night = OvertimeEvent(
    date(2026, 3, 10), Decimal(2), Decimal("15.00"), kind=OvertimeKind.NIGHT
)
# Without hourly_rate: 2 h x the CCNL hourly base x 1.50.
derived = OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=OvertimeKind.NIGHT)
```

### Hourly rate, supplements and absence quota from the CCNL

Without `OvertimeEvent.hourly_rate`, the `supplement_amount` of a night,
holiday or shift event or `AbsenceEvent.hourly_rate`, the engine derives
the value from the CCNL, only from a rule whose source is verified:

| Value | Derived as | Rule |
|---|---|---|
| Hourly base | monthly pay elements of `hourly_base_method` / `parameters.hourly_divisor` in force on the event date | `work_rules.time_supplements.hourly_base_method`, read only when `hourly_base_provenance` is `verified` |
| Overtime hourly rate | the hourly base | decision `ccnl_hourly_rate_derived` |
| Night, holiday, Sunday, rest-day, shift supplement | `rate × hours × hourly base` (the band's own `base` when it names one) | the `supplement_bands` band of the event's work, level and role; decision `ccnl_supplement_applied` |
| Absence | `hours × hourly base` (`by_hourly`), `working_days × monthly / 26` (`by_26`; also 22 and 30), over the Mondays to Fridays of the month (`by_month_hours`; without `working_days`, `hours × monthly / hours of the full-time schedule in the month`), and `hours × hourly base` for an absence of hours, the hours of one date up to its daily quota (`hours`: `up_to_day`; `each_hour` where the clause prices the hours lost, Cooperative sociali art. 41, and for the `each_hour_reasons`, the strike of Funzioni centrali, Funzioni locali and Sanità); the `monthly` is that of the hourly base, or every monthly element but those `base_excluded` lists where the clause names another pay than the overtime (Alimentari, ANAV); a day of a horizontal part-timer divides the pay at the hours worked (D.Lgs. 81/2015 art. 7 c. 2), one of a vertical part time is refused; within the [pay of the month](work-rules-events.md#unpaid-absences-and-the-pay-of-the-month) | `work_rules.absence_rules`, a day only when `verified`, an hour also under a rule taken by analogy; decision `ccnl_absence_quota_applied` |
| Absence of a whole month without pay | the pay of the month | `AbsenceEvent.no_pay_due`; decision `whole_month_without_pay` |

`hourly_base_method` names the elements of the worker's full-time monthly
pay (the CCNL divisor is a full-time divisor; an apprentice's chain is
reduced by the percentage): `minimo_tabellare` (base salary),
`minimo_e_anzianita` (base salary and seniority, chimica art. 15 punto 1),
`minimo_anzianita_e_contingenza` (the same with the contingenza, Terme art. 24)
or `gross_incl_allowances` (base salary, seniority and every fixed
allowance paid in cash). The individual elements of the worker
(`Employment.individual_elements`: superminimi, merito, assegni ad
personam) enter the base as `time_supplements.individual_elements` says:
in the hour and its maggiorazioni (`included`: chimica art. 15 punto 1,
Federmeccanica art. 3, Confapi art. 38, Studi artt. 95 and 135, Turismo
artt. 148 and 151, FIPE artt. 157 and 160), in neither (`excluded`), or in the hour only
(`hour_only`: Commercio and Terziario art. 149, the hour at the
retribuzione di fatto, the maggiorazione on the normale retribuzione; the
decision reports the restated `multiplier_on_hour`). A band whose own `base` is
the paga base, with the contingenza at most, never counts them (Turismo art. 126
and Terme art. 24 X: the 10% of a Sunday). Every derived decision
reports `individual_elements` (`included`, `not_included` or `none`); a
worker with individual elements under a CCNL without a `verified` or `derived`
rule has no derived rate. A CCNL that sets `hourly_divisor_weekly_hours` (Turismo, Pubblici
Esercizi, Terziario: 40) derives nothing for an employment whose stated
full-time week differs, whose divisor is not modelled.
Where the staff of one level has several normal weeks (`usual_levels` of
`week_divisors`: FISM, 32 hours for the teachers and 35 for the educators),
an hour priced without `full_time_weekly_hours` takes the CCNL divisor and
raises the notice `full_time_week_default`, which does not block.
A clause that leaves the longer week to the firm, up to a limit, is a `role_week`
(Chimica affini PMI art. 16, role `discontinuo`, up to 48 hours): with the role and
`full_time_weekly_hours` stated, the minimo, the scatti and the divisor follow the
hours, and the overtime has the `long_week_overtime_bands`. In a sub-sector of its
`lower` clause the bands begin sooner for a shorter week (the tanneries: up to 45
hours, the 10% from the 46th and not from the 49th).

A role with its own overtime rates has them in `role_overtime_bands`: they take the
place of the general bands of the same kinds. `weekly_count: overtime` counts the
extra hours of the week alone.

A supplement band (`SupplementBand`) pays one work (`night`, `holiday`,
`holiday_compensatory_rest`, `sunday`, `rest_day`, `day_shift`,
`night_shift`), may be reserved to levels or to a role of
`Employment.roles` (Turismo `qualifica_notturna`, 12%; Terziario
`impianto_carburante_autostradale`, 10% on Sundays); with role bands the
roles must be stated. The engine posts the maggiorazione only. A band
whose CCNL also pays the hours themselves on top of the monthly pay
(`hours_paid_apart: true`, e.g. Turismo art. 220) or whose text does not
settle it (`null`, chimica and metalmeccanici) makes the run `provisional`
with issue `supplement_hours_not_posted`: those hours are ordinary pay the
engine does not post.

Overtime a CCNL pays apart to a role needs the roles too. Where the CCNL pays
no hour to the role (Metalmeccanico artigianato, `funzioni_direttive` at level
1; Commercio, Confesercenti and DMO, `preposto_direzione` at the first two
levels, with the 30% alone on a Sunday), the overtime of a worker whose roles
are not stated is paid as that of the others, with the notice
`overtime_role_exclusion_unknown`, which does not block the run.

A night or shift event dated on a Sunday is paid as an ordinary night. Where
the CCNL counts the Sundays among the festive days and prints a row of their
own for those hours (`sunday_apart` on the band), the run adds the
provisional issue `sunday_night_paid_as_ordinary_night`, which names the
kinds of `HolidayWorkEvent` to send instead.

Where the night takes in the holiday, or the holiday the night, the CCNL has one
rate for the hours, of kind `NIGHT_HOLIDAY` or `NIGHT_SUNDAY` (Federmeccanica art.
7, "onnicomprensiva"; Chimica affini PMI art. 17, "la maggiore assorbe la
minore"). State them in that event alone: a holiday event and a night event for
the same hours are both paid, as the run does not know that they are the same.

The 8 pilot CCNLs carry the data; each lists in its coverage note "HOURLY
RATE AND SUPPLEMENTS" what is derived and what stays the caller's:

| CCNL | Night | Holiday | Other | Absence |
|---|---|---|---|---|
| chimica-farmaceutica-federchimica | caller (company window) | 50% | day shift 4% | caller (rule derived) |
| turismo-federalberghi | 25% (12% role) | 20% | | 1/26 |
| pubblici-esercizi-fipe-angem | 25% | 20% | Sunday 10% on paga base and contingenza | 1/26 |
| terziario-confesercenti, commercio-confcommercio | 15% | 30% | Sunday 30% (10% role), rest day 30% | 1/26 |
| metalmeccanico-confapi | caller (window, shift column) | 55% | compensatory rest 10% | caller (rule derived) |
| metalmeccanico-federmeccanica | caller (window, shift column) | 50% | compensatory rest 10% | caller (rule derived) |
| studi-professionali-confprofessioni | caller (unconfirmed) | 30% | | 1/26 |

A CCNL may print a column of premiums for each category (Terme art. 24:
Sunday overtime 50% for the operai, 65% for the impiegati). At a level that
holds both, without `Employment.category`, the event is priced in each
category: a premium they share is paid; one that differs, or that only one
of them has, is left out, the hours are paid without it and the run is
`incomplete` with issue `premium_category_unknown`, for that event only.

Where the CCNL sets no value the engine applies, the event is rejected
with `MissingRuleError` naming the reason, its remediation the field to
pass; where the value depends on an input the request leaves out (the
working days of an absence, the roles of the worker, the shift kind), with
`InvalidInputError` naming that input. A value the
caller states is applied as given and reported as a `caller_supplied`
decision listing only the fields the caller stated. The
`separate_tax_rate` of arrears comes from the caller; the TFR settlement is
computed by the engine, its payout and rate are optional overrides.

### Overtime and premiums in the TFR base

Art. 2120 c. 2 c.c. puts in the TFR base every sum paid "a titolo non
occasionale", unless the CCNL says otherwise. The engine reads, in order:

1. the `tfr` of the band that pays the event, when the CCNL names it;
2. `work_rules.supplement_tfr`: one value for `overtime` (beyond the normal
   hours) and one for `premiums` (night, shift, Sunday and holiday work, and
   the part-time and multi-week hours within the normal week).

| Value | Effect |
|---|---|
| `included` | In the base |
| `excluded` | Out of the base |
| `if_regular` | The CCNL is silent: in when the work is regular |

The event says whether its work is regular: `NightShiftEvent.regular`,
`HolidayWorkEvent.regular`, `ShiftWorkEvent.regular` and
`OvertimeEvent.non_occasional`. A shift is regular unless `regular=False`; the
others, when not stated, stay out and the run has the notice
`supplement_regularity_unstated` with the amount left out.

A CCNL without the rule has not been read on this point: its supplements stay
out of the base, with the notice `supplement_tfr_not_read`. Neither notice
blocks the payslip. A public employee under the TFS accrues no TFR and has
neither.

### Sickness

A `SicknessEpisode` is one illness: a stable `episode_id`, the first and
last day on the certificates and, for a relapse (*ricaduta*), the
`relapse_of` id of the episode it continues. Pass the same episode, same id
and start, to every regular run whose month it touches; a later run may
extend `ended_on`. Only the run that posts the monthly pay of its month
(a regular run, or a termination run when the regular run is not closed)
accepts an episode, so no day is paid twice.

Each calendar day has an index in the episode, counted on from the episode
it continues for a relapse. The index sets:

| Days | INPS (INPS page on the sickness indemnity) | Worker receives |
|---|---|---|
| 1-3 (carenza) | nothing | CCNL `carenza_integration_rate`, only past `carenza_min_days` of sickness when the CCNL sets it |
| 4-20 | 50% | the CCNL tier rate of the pay, or the INPS indemnity when it is higher: a tier below INPS, such as a half pay, then has no top-up |
| 21-180 | 66.66% | the same |
| past the comporto | its band, within its 180 days of sickness a year | the INPS share alone, deducted like the other sick days, no CCNL top-up, `provisional` issue: the comporto ends the CCNL treatment and the protection of the job, not the INPS indemnity (art. 2110 c.c.) |

A waiting day the CCNL does not pay whole takes nothing off on a day without work due:
with a vertical part time by the week (`Employment.work_pattern`) only the agreed days
are taken off, each at the quota of the CCNL. In FIPE, three days a week from Monday
to Wednesday, ill from Thursday to Sunday: nothing off. The indemnified days, the
quotas over 30 (domestic work: days of the calendar) and a worker without a stated
pattern keep the days of the week. An illness that starts on a day off has the whole
INPS rate (circular 182/1997 par. 1); circular 41/2006 par. 6-2 pays less an illness
that starts in a pause and does not say whether a week has one: a declared reading.

In a hospital stay (`SicknessEpisode.hospital_stays`) INPS pays a worker without
dependants two fifths of the band until the day before the discharge (INPS circ.
132/2021 point 2.3). `has_dependants=False` states it; not stated, the band is
paid whole with a `sickness_dependants_unknown` notice. The CCNL makes up the
reduction, unless its integration follows the indemnity
(`integration_follows_indemnity`, Turismo art. 228 c. 4). A day hospital is a day
of a stay for INPS (same circular), but a stay of a single day is read as its own
discharge and is paid whole, for every CCNL: a known limit.

When INPS denies the sickness (`inps_recognized=False`) it pays nothing. By default
the employer still pays the CCNL target less the INPS rate; it pays nothing after the
waiting period where the integration follows the indemnity, and the whole day on a
holiday the clause pays for itself (`SicknessHoliday.when_denied`, Pubblici Esercizi
art. 131 c. 4). A caller who does not state the denial gets the sickness as accepted.
Where the employer adds a fixed share to INPS (`employer_share`, the beach
establishments and the day hotels of Pubblici Esercizi) such a holiday pays the higher
of the share and what the day exceeds the INPS indemnity by; with `inps_recognized` not
stated the share is left out, so the holiday stops at the whole day and may be short.

INPS pays the sickness and the maternity, paternity, parental and gender-violence
leave of a seasonal worker itself, unless the CCNL has the employer advance them
(D.L. 663/1979 art. 1 c. 6). A contract is seasonal when `FixedTerm` states
`naspi_exclusion` `SEASONAL` or `peak_period`. Where the clause of the CCNL was
read (`seasonal_advanced`, today the Turismo and the Pubblici Esercizi files) the payslip leaves the
indemnity out and keeps the integration; elsewhere the employer advances it with
an `inps_seasonal_payer_unknown` notice.

A fixed-term contract pays sickness for no more days than those of work in
the 12 months before the episode, every employer counted
(`SicknessEpisode.prior_worked_days`, D.L. 463/1983 art. 5 c. 1); with 30
days or fewer, for at most 30 days in the calendar year, the INPS share
paid by INPS directly (c. 3). The employer advances the INPS share only for
the calendar days of the employment in those 12 months; INPS pays the later
days directly (c. 5), so their share is not on the payslip. The operai agricoli
a tempo determinato (`inps_regime` `agricoltura`, operai agricoli e
florovivaisti) are paid by INPS directly from the first indemnified day and
the days of c. 1 do not apply: INPS pays them for the days of their
registration in the elenchi (`SicknessEpisode.agricultural_days`), 51 at
least: those of the year before the illness, and for a sickness that goes on
into the next year those of the year it started in (INPS circ. 157/1984,
point 2.4). Every sick day counts, the unpaid ones too. A new year does not
start the days of c. 1 or the 30 of c. 3 again for the same sickness (INPS
circ. 160/1983). The days past the limit are unpaid sickness (`fixed_term_limit`, deducted). Without
`prior_worked_days` the limit is not applied and the run has a provisional
`sickness_fixed_term_prior_work_unknown` issue. The 30 days of c. 3 and
the source are the `fixed_term` record of `sickness/indemnity/rates.json`,
cited in the rule sources of a fixed-term run.

A CCNL whose workers INPS indemnifies at other rates names the regime in
`work_rules.sickness_rules.inps_regime`; its bands replace the ones above,
while the carenza, the 180-day maximum and the cover stay. The bundle holds
one regime, `pubblici_esercizi`: 80% from day 4 to day 180 for the
employees of pubblici esercizi and laboratori di pasticceria, whose
employers pay the additional sickness contribution of 0.77% (INPS page and
circ. 71/1985). A regime the table lacks is a data error. The employers of
a regime also pay its additional contribution: the INPS table of the year
lists it under `inps.sick_pay_supplements` (0.77% of the INPS taxable pay
for `pubblici_esercizi`, in the terziario tables), and every run adds it to
the employer contributions as the `sick_pay_supplement_employer` component.
A year whose table has no supplement for the regime is a data error.

A sector table can set some workers apart: the owners of buildings pay for a
porter less IVS and no sickness contribution, for a clerk no sickness
contribution (INPS circ. 194/2014, Tabella 7.20). `meta.insured_groups` of the
CCNL gives the group of each level, `inps.insured_groups` of the year what the
group does not pay of the sector rates. INPS pays no sickness to a group
without the contribution; an apprentice has the rates and the cover of the law.

`sickness_rules.entitlement` says from when such a CCNL pays: after some months
of service (`service_months`), and which first days of a short illness stay
unpaid (`short_unpaid_days`).

The beach establishments and the day hotels of Pubblici Esercizi are outside the
regime: arts. 250 and 266 of the CCNL have INPS at 50% and two thirds, and circ. 71/1985
ties the 80% and the 0.77% to the CCNL classing the business as a pubblico esercizio.
Their `EmployerProfile.subsector` is `stabilimenti_balneari` or `alberghi_diurni`. A bar
or restaurant attached to one is a pubblico esercizio (art. 1 c. 1, I g): run its staff
with no `subsector`, and the 80% and the 0.77% apply. No INPS text was found that names
the rate of CSC 7.05.03 or of the day hotels.

INPS pays the days of at most 180 days of sickness in a calendar year. Every
sick day of every recorded episode counts, the waiting period, Sundays and
holidays included (INPS circ. 120/2004, annex 2); sick days the state does not
record are not seen. A sickness that goes on into the next year is one
episode for the waiting period and the rate, and has up to 180 days more
(INPS circ. 9/1983 point 1 and 145/1993 point 6):

- when the 180 days had not run out before 31 December, from 1 January;
- when they had, from 1 January only while the job goes on with a pay, even
  small, borne by the employer. If the comporto had ended, INPS pays nothing
  and the run has the provisional issue `sickness_inps_new_year_suspended`;
  if the job is within the comporto and the CCNL pays nothing, the share is
  computed and the provisional issue `sickness_inps_new_year_unpaid` gives it
  with the other reading, 0.00;
- in the third year, only after work was resumed: a day between two episodes.

INPS covers the worker by the rules of
`knowledge/sickness/indemnity/rates.json`: operai of industry and the
terziario and impiegati of the terziario (secondary source), operai of the
building and artisan sectors, quadri of the terziario and apprentices
(unverified); not impiegati and quadri of industry (secondary source),
dirigenti, public employees or domestic workers (unverified). Each rule
names its source in the file. Without a rule the cover is unknown: the days
are paid at the CCNL rate only and a `provisional` issue
`sickness_inps_cover_unknown` names the fact `category` when the level does
not fix it. For most CCNLs the tier is the one of the month of sickness
(30 days) the day falls in, so a month that crosses a tier threshold pays
each day its own rate, and the comporto ends past `max_duration_days` of
the episode and its relapses. Past the days of an unbroken absence some keep the
job for (`continuous_comporto_days`) the run says so and pays the same:
`sickness_continuous_comporto_passed`. A CCNL that counts several episodes sets a
cumulation instead ([Sickness: episodes](work-rules-sickness.md#sickness-counted-over-several-episodes)).

The payable days of each class are counted with the CCNL daily quota of an
unpaid absence (`work_rules.absence_rules.daily_divisor_method`), the same
count as a hire or termination month, unless the sickness rules set their
own (`work_rules.sickness_rules.daily_divisor_method`: the CCNL lavoro
domestico pays sickness in thirtieths and absences in twenty-sixths);
[the weekly rest](work-rules-sickness.md#days-and-weekly-rest) says which days
of the week count. The days never exceed one monthly pay, however many episodes
the month holds: the episodes of a run are taken by first day, whatever their order in the facts, and the days past the pay
left by the earlier ones are dropped. Their pay is rounded once on the days
counted so far, not band by band, so the sick days of a month never deduct
more than the monthly pay. The run deducts the daily pay of the sick days (`absence_deduction`) and pays
back the INPS share as `sickness_inps_item` (outside the contribution base,
the days are covered by figurative contributions) and the employer share
and carenza pay as `sickness_item`. TFR keeps the full monthly pay (art.
2120 c. 3 c.c.).

A CCNL may set only the part of the indemnity for the monthly pay against the
employer share and withhold the part for the 13th and 14th when it pays them
(`counted_indemnity: monthly_pay`, Autoscuole art. 23 D cc. 3-6). The run of
the illness records that part in the window of each extra month
(`ExtraMonthWindow.insurer_ratei`); the run that pays the extra month, or the
last one of the employment, withholds it in one line (`insurer_ratei_<run>`),
out of the INPS and IRPEF bases, not of the TFR. An illness after the extra
month is paid is withheld by its own run. A part not known is a notice,
`insurer_ratei_unknown`, and nothing is withheld. A maternity leave does the same
with `extra_months_withheld`.

The closing state records each episode up to its last processed day
(`EmploymentAccrualState.sickness_episodes`); `OpeningBalances` takes the
same records for a worker taken over from another provider. Each episode
records one `sickness` decision with the classified days in its inputs.

| Missing | Effect |
|---|---|
| CCNL `work_rules.sickness_rules` | Nothing posted; `incomplete` issue `sickness_rule_missing` |
| CCNL daily quota | Nothing posted; `incomplete` issue `sickness_daily_quota_missing` |

The daily base of the INPS share, the months of a tier and the rules that
count several episodes are in
[Sickness: INPS base and episodes](work-rules-sickness.md).

#### A month whose days differ from the divisor

No CCNL text in the bundle says how a month of sickness is deducted when
its payable days differ from the divisor, so the run raises the
`provisional` issue `sickness_month_quota_mismatch` when every payable day
of a fully posted month is sick yet part of the pay is left (24/26 of a
February by 26), or a payable day is worked yet the sick days deduct the
whole pay (sick 1 to 30 of a 31-day month by 30). The days of another suspension,
or of an unpaid absence deducted at the CCNL quota, are not worked:
[they take the rest of the month](work-rules-events.md#unpaid-absences-and-the-pay-of-the-month).

`SickLeaveEvent` remains as an explicit override: an amount the caller
computed. It records a caller-supplied `sickness` decision, so the result is
never payable.

### Paid leave: ferie, ROL and ex festività {#paid-leave-ferie-rol-and-ex-festivita}

A CCNL whose leave clauses were read states, in `work_rules.leave_rules`,
each bucket with its provenance: `ferie_accrual` (the twelfths of the
yearly days of `entitlement_tiers`, how a month fraction counts and, with
`first_month`, a leave year of its own: from September in FISM, its balances
named by the year it ends in),
`permits` (the yearly hours of `rol` and `ex_festivita` by employer size,
a single `rol` pool with `includes_ex_festivita` when the CCNL pools them,
a new-hire `ramp`, limited to the hires up to `hired_until` or to the
employers up to `headcount_max` when the text says so, and `day_hours` for
a bucket whose hours left are paid by the day) and `termination` (the basis of the indemnity for
the residual leave). A CCNL without them accrues nothing.

Every regular run credits its competence month: a twelfth of the yearly
entitlement of each bucket, when the month counts under its rule
(`whole_month`, `more_than_half`: more than fifteen days, `half_or_more`,
or `cumulated`: the fractions of the year summed). Under `twenty_sixths` a
month fraction credits the share of a twelfth its working days served make,
counted Monday to Saturday over 26 (Turismo art. 225). The days served are
those of the employment in the month, less the days of the absences with
`suspends_accrual`. Where a CCNL leaves the absences without pay out of the
permits, the bucket says how, whatever `suspends_accrual` states:
`unpaid_days_unserved` takes every day without any pay out of the days served,
or a twenty-sixth off the month under that rule (FIPE art. 114, Turismo art.
111), `absences_by_day` takes their share of the
working days off the twelfth (Terme art. 18). With `parental_leave_unserved` the
days of a parental leave are absent too, by the same measure (Logistica art. 9,
CED art. 119). The permit hours of a part-time worker are
proportional to the weekly hours; a ramp applies the share in force on the
last day of the month. What the request cannot tell is not guessed
silently: a month fraction under a bucket whose rule the text leaves open
accrues nothing, an unknown seniority takes the default days, an unknown
hire date the first step of the ramp, an absence without `suspends_accrual`
counts as served, and each marks the balance `exact = False`.

A `LeaveTakenEvent` is decided by the `leave` capability: final, amount
zero, when the CCNL accrues its bucket; incomplete
(`leave_bucket_not_modelled`) otherwise. The leave is taken from the oldest
balance with a residual first, then from the balance of the year, which may
go negative (leave granted in advance). An unpaid absence stays an
`AbsenceEvent`.

The run that closes the employment pays every residual as a
`leave_settlement_item` (ordinary IRPEF, INPS and TFR base) and decides
`termination_residual_leave`: final, or provisional when a balance is
inexact; incomplete with nothing paid when the CCNL accrues no leave
(`leave_accrual_not_modelled`; final and nil when the ferie and the permits are
paid with each hour of intermittent work: `leave_paid_with_hours`), gives no basis
at all (`termination_basis_not_sourced`) or imported balances miss the leave
(`missing_fact leave_balances`). Each bucket is settled on its own: one
overdrawn (`leave_taken_beyond_accrual`: the recovery is not sourced) or
without a basis (`permit_basis_not_sourced`) stays out, with a blocker whose
message names it and its days or hours, and the others are paid. Its excess is
not set off against them: no clause read says so.

The hours a worker banks (`OvertimeEvent.banked`) go to the account named by
`leave_rules.banked_overtime`: a permit bucket, used and paid as its permits
(Confapi, `rol`), or `banca_ore`, an account of its own whose hours left are
paid with the December pay of their year (`year_end`, Autoscuole art. 16
c. 14). A run takes the events of its own month alone: for overtime worked
after the December pay was prepared, calculate December again from the same
opening state. Hours of an earlier year left open in the opening balances are
paid by the first run, with the notice `banked_overtime_paid_late`.

A CCNL may let the employer withhold the ferie taken beyond the accrual
(`leave_rules.termination.excess_recovery`, Autoscuole art. 22 c. 7). The
employer states the choice in `EmploymentPeriod.recover_excess_ferie`: `True`
withholds the days at the same day of pay, a negative item of the INPS, IRPEF
and TFR base; `False` leaves them to the worker; not stated, the ferie stay out
of the settlement with a `missing_fact recover_excess_ferie` blocker. A withholding above
the pay of the run raises `OutOfScopeError` (`negative_net`).

| CCNL | Ferie | Permits | Residual at termination |
|---|---|---|---|
| Commercio, Confesercenti | 26 days, month rule not stated | ex festività 32 h, ROL 56 h (72 above 15 employees; 0% / 50% / 100% at 0 / 24 / 48 months for hires after 1 March 2011), whole months | ferie: monthly pay / 26; permits: monthly pay / hourly divisor |
| DMO Federdistribuzione | 26 days, month rule not stated | as Commercio (Art. 141) | ferie: monthly pay / 26; permits: monthly pay / 168 |
| Farmacie private | 26 days, month rule not stated | ex festività 32 h, ROL 40 h (0% / 50% / 100% at 0 / 36 / 72 months for hires from 1 November 2021 by pharmacies up to 40 employees) | ferie: monthly pay / 26; permits: monthly pay / 173 |
| Turismo | 26 days, cumulated fractions not modelled | pool of 104 h with the ex festività | ferie: monthly pay / 26; pool: monthly pay / 172 |
| FIPE, Ristorazione collettiva | 26 days, cumulated fractions not modelled | ex festività 32 h, ROL 72 h (0% / 50% / 100% for hires after 1 January 2018) | ferie: monthly pay / 26; permits: monthly pay / 172 |
| Metalmeccanici (Federmeccanica, Confapi) | 20 / 21 / 25 days, fraction > 15 days | PAR pool of 104 h | divisor not stated |
| Studi professionali | 22 days (five-day week), month rule not stated | ex festività 32 h; ROL 40 h of the five-day week (0% / 50% / 75% / 100% for hires within the 2024-2027 term), whole months | ferie: monthly pay / 26; ex festività by the day of 8 h at monthly pay / 26; ROL: monthly pay / 170 |
| Chimica | 20 / 25 days, fraction > 15 days | ROL 68 h (giornalieri, 2x5, 2x6), paid by the month to a part-timer (`part_time_pay`), ex festività 40 h | divisor not stated |

The balances are carried in the state and shown on the result
(`PeriodResult.leave_balances`); see [Payroll state](payroll-state.md#leave-balances).
Not modelled, each a limitation of its CCNL: the payout of the residual
permits at the CCNL deadline (Commercio 30 June, Federmeccanica conto ore
after 24 months), the hours absorbed by a 38- or 39-hour week, sector, shift
and comparto hours, and vertical part time.

See [absence and termination events](work-rules-events.md) for the remaining tasks.
