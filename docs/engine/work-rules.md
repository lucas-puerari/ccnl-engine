# Work rules (L3)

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

Import event types from the `ccnl_engine` package, like every other public name.

```python
--8<-- "docs/examples/event/example.py"
```

---

## Event types

All events are frozen dataclasses. Every event carries an `event_date`;
amounts are `Decimal` values in EUR, validated on construction.

| Event | Fields | Treatment |
|---|---|---|
| `OvertimeEvent` | `hours`, `hourly_rate` (default `None`: the CCNL hourly base), `multiplier` (default `None`: from the CCNL band), `kind` (`OvertimeKind`, default `WEEKDAY`) | Pay `hours × hourly_rate × multiplier`; INPS and IRPEF, TFR as [below](#overtime-and-premiums-in-the-tfr-base) |
| `NightShiftEvent` | `supplement_amount` or `hours` | Night-work supplement; INPS and IRPEF, TFR as below |
| `HolidayWorkEvent` | `supplement_amount` or `hours`, `kind` (`HolidayWorkKind`, default `HOLIDAY`) | Public holiday, Sunday or weekly rest-day supplement; INPS and IRPEF, TFR as below |
| `ShiftWorkEvent` | `supplement_amount` or `hours` and `kind` (`ShiftKind`) | Shift allowance; INPS and IRPEF, TFR as below |
| `AbsenceEvent` | `hours`, `hourly_rate` (default `None`: the CCNL quota), `working_days`, `end_date`, `suspends_accrual`, `reason`, `no_pay_due` | Unpaid absence deducted from pay; reduces the INPS and TFR base |
| `SicknessEpisode` | `episode_id`, `started_on`, `ended_on`, `relapse_of`, `prior_worked_days` (fixed-term), `hospital_stays`, `has_dependants`, `serious_illness` | Sickness episode; the engine derives the deduction, INPS indemnity, CCNL integration and carenza pay of the days in the run's month; see [Sickness](#sickness) |
| `MaternityLeaveEvent` | `started_on`, `ended_on`, `maternity_base_pay`, `first_day_of_leave` | Compulsory maternity leave; the engine derives the deduction, the INPS indemnity it advances and the CCNL top-up of the days in the run's month; see [Maternity leave and work injury](work-rules-events.md#maternity-leave-and-work-injury) |
| `PaternityLeaveEvent` | `days`, `paternity_base_pay` | Compulsory paternity leave (10 days, 20 for a multiple birth); the engine derives the deduction and the INPS indemnity it advances for the days in the run's month; see [Maternity leave and work injury](work-rules-events.md#maternity-leave-and-work-injury) |
| `ParentalLeaveEvent` | `started_on`, `ended_on`, `child_born_on`, `taken` (`ParentalLeaveTaken`), `protection_ended_on`, `single_parent`, `parental_base_pay` | Parental leave of an employee for a child born to the couple; the engine derives the deduction and the INPS indemnity at 30% or 80% of each day; see [Maternity leave and work injury](work-rules-events.md#maternity-leave-and-work-injury) |
| `DisabilityPermitEvent` | `days`, `hours` (`LeaveHours`: `day`, `hours`), `kind`, `permit_base_pay` | Days and hours of permit to assist a person with a serious disability (L. 104/1992 art. 33 c. 3); the engine deducts them and pays them back in full as the INPS indemnity it advances; `kind` states instead the ten medical hours of L. 106/2025 or a marriage leave; see [Maternity leave and work injury](work-rules-events.md#maternity-leave-and-work-injury) |
| `BoardLodgingEvent` | `event_date`, `days` | Days of the month a live-in domestic worker does not take the board and lodging provided in kind (CCNL lavoro domestico artt. 17 c. 7, 18 c. 1, 24 c. 2, 27 c. 9, 29 c. 7): the engine pays their value in cash, the monthly value in kind over 30 times the days (Art. 36 c. 3, 6.66 a day in 2026); the TFR base is unchanged, as the value of the whole month is already in it |
| `MealIndennityEvent` | `event_date`, `days` | Days of the month a domestic worker on 6 or more hours with continuous presence is owed a meal the employer does not give (CCNL lavoro domestico art. 14 c. 8): the engine pays its valore convenzionale, `CCNLParameters.meal_indennity_daily` (Tabella F 2026: 2.33), times the days |
| `NursingRestEvent` | `hours` (`LeaveHours`: `day`, `hours`), `child_born_on` | Hours of daily rest in the first year of a child (D.Lgs. 151/2001 artt. 39-41); the engine deducts them at the CCNL hourly base and pays them back in full as the INPS indemnity it advances; see [Maternity leave and work injury](work-rules-events.md#maternity-leave-and-work-injury) |
| `ExtraordinaryLeaveEvent` | `started_on`, `ended_on`, `last_fixed_pay` | Extraordinary leave to assist a person with a serious disability (D.Lgs. 151/2001 art. 42 c. 5); the engine deducts the days and pays the INPS indemnity it advances, up to the yearly maximum; see [Maternity leave and work injury](work-rules-events.md#maternity-leave-and-work-injury) |
| `WorkInjuryEvent` | `injury_on`, `ended_on`, `inail_extra_months_pay`, `inail_ferie_pay` | Temporary inability after a work injury; the engine derives the deduction, the waiting period, the INAIL indemnity (advanced or not) and the CCNL top-up; see [Maternity leave and work injury](work-rules-events.md#maternity-leave-and-work-injury) |
| `SickLeaveEvent` | `amount`, `sick_days`, `waiting_period_days` | Sick pay the caller computed: an override of the engine, never payable; INPS and IRPEF, no TFR |
| `FringeEvent` | `amount` | Fringe benefit (art. 51 c. 3 TUIR); exempt while the year total stays within the threshold, then the whole year total is taxable; see [Fringe benefits](work-rules-events.md#fringe-benefits) |
| `WelfareEvent` | `amount` | Welfare benefit; exempt from INPS and IRPEF, no TFR |
| `TravelAllowanceEvent` | `days`, `outside_municipality`, `meals_lodging` (required), `daily_amount` or `hours_away`, `tfr_base`, `abroad` | Daily travel allowance (indennità di trasferta), paid in cash; outside the comune exempt from IRPEF and INPS up to 46.48 a day (77.47 abroad), reduced by one third or two thirds when meals or lodging are reimbursed or provided (art. 51 c. 5 TUIR, art. 12 c. 2 L. 153/1969); within the comune income in full. Without `daily_amount` the CCNL `work_rules.travel_allowance` amount of the span of `hours_away` is paid (Logistica travelling staff, art. 62), or, for a CCNL that pays by meals and lodging (`quotas`, Federmeccanica art. 7), the whole trasferta for two meals and the overnight stay, otherwise each meal and the overnight stay at their quota, as the event states them (`meals`, `overnight`). The TFR base takes nothing, the whole, or the part above the exemption, as `tfr_base` or the CCNL says; a `trasfertista` (art. 51 c. 6) is rejected. Federmeccanica art. 7: `harsh_site` raises each amount by 10% (high mountains, underground), `sick_days` and `sick_days_before` (those another event or run already paid) limit the days of illness away to ten, and `travel_hours`, the hours of travel outside the working hours of each day of the event (the days of travel are an event of their own), are paid 85% of the hourly pay each, taxed as wage; when not stated the allowance is paid (without one the event is refused) and a notice that does not block names the field (0 for none), but not for a quadro, level A1 or the role `personale_direttivo`, which has no such pay |
| `StandbyEvent` | `kind` (`StandbyKind`: hours, worked day, rest day, holiday, week, week with holiday, week with holiday and rest day; night, residential day and residential month at a flat amount each, as Cooperative sociali and RSA AIOP art. 60 pay them), `quantity`, `calls` | Standby pay (reperibilità) at the CCNL `work_rules.standby_rules` rates of the worker's level band in force on the event date, plus the CCNL fee per call with an intervention; income for IRPEF and INPS; TFR as the CCNL rules say (Federmeccanica: excluded). A CCNL or a date without rates rejects the event (`MissingRuleError`) |
| `BonusEvent` | `amount`, `kind`, `agreement_signed_on` | One-off bonus; `kind` selects ordinary IRPEF, the PdR regime or the renewal regime |
| `BilateralFundEvent` | `employee_amount`, `employer_amount` | Bilateral or health fund contribution; see [Pay components](pay-components-funds.md#bilateral-funds-fondi-bilaterali) |
| `ArrearsEvent` | `amount`, `separate_tax_rate` (optional), `reference_period` | Renewal arrears; see [Renewal arrears](work-rules-events.md#renewal-arrears) |
| `TerminationTFREvent` | `amount`, `separate_tax_rate` (both optional) | TFR settlement at cessazione (art. 19 TUIR); see [TFR settlement](pay-components.md#settlement-at-the-termination) |
| `PresenceWorkEvent` | `hours`, `night_hours`, `level_code`, `rest_day_or_holiday` | Work asked for in a night of presence, at the hourly pay of its level (`work_rules.presence_work`), with one premium; income for IRPEF, INPS and TFR; see [Night care and relief carers](domestic-work.md#night-care-and-relief-carers) |
| `TfrAdvanceEvent` | `amount` | TFR paid in advance by an employer that withholds no tax; see [TFR advance](pay-components.md#advance-during-the-employment) |
| `LeaveTakenEvent` | `bucket` (`LeaveBucket`: `ferie`, `rol`, `ex_festivita`, `banca_ore`), `quantity` (days of ferie, hours of a permit) | Paid leave taken: no pay of its own (the monthly pay holds it), it consumes the balance of its bucket; see [Paid leave](#paid-leave-ferie-rol-and-ex-festivita) |
| `StudyPermitEvent` | `kind` (`StudyPermitKind`: `exam_preparation`, `right_to_study`), `hours`, `hours_taken_before` | Paid study permit: the monthly pay holds it; hours past the CCNL allowance, in proportion for a part-time worker when the CCNL says so, are refused |
| `PieceworkEvent` | `hours`, `profit`, `guarantee`, `average_profit`, `already_paid` | Piecework of a pay period: the profit (utile di cottimo) paid on top of the monthly pay, topped up to the minimum of the CCNL (`work_rules.piecework`), a share of the hourly minimo of the level for each hour (Federmeccanica art. 2: 0.87% to 0.98%); for the hours of a settling tariff or of the indirect works of a steel crew, to a share of an average profit. A long job is counted at its end: the event of the whole job takes off the advances stated in `already_paid`. The overtime, night, holiday and shift premiums of a worker with the role `cottimista` are measured on the hour raised by the minimum share (p. 121), with or without an event; a month with piecework and such premiums, the roles not stated, has a notice that does not block and names the role. Income for IRPEF, INPS and TFR; a CCNL without the rule refuses it |
| `AbsentTeammateEvent` | `absent_pay`, `sharers` | Day of an absent member of the crew shared in equal parts among those who did the work (`work_rules.crew_cover`; Federmeccanica, steel plants, art. 9). Income for IRPEF, INPS and TFR; refused where the CCNL or the sub-sector has no such clause |
| `PollingDutyEvent` | `days`, `compensatory_rest` | Electoral duty on rest days, non-working days or holidays (L. 69/1992 art. 1): one daily quota of the monthly pay each, on top of it, or a compensatory rest that changes nothing |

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
which does not block the run. A CCNL whose bands for the kind all start beyond a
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
| Absence | `hours × hourly base` (`by_hourly`), `working_days × monthly / 26` (`by_26`; also 22 and 30); within the [pay of the month](work-rules-events.md#unpaid-absences-and-the-pay-of-the-month) | `work_rules.absence_rules`, only when `verified`; decision `ccnl_absence_quota_applied` |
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
artt. 148 and 151), in neither (`excluded`: FIPE art. 157), or in the hour only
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

A night or shift event dated on a Sunday is paid as an ordinary night. Where
the CCNL counts the Sundays among the festive days and prints a row of their
own for those hours (`sunday_apart` on the band), the run adds the
provisional issue `sunday_night_paid_as_ordinary_night`, which names the
kinds of `HolidayWorkEvent` to send instead.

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

In a hospital stay (`SicknessEpisode.hospital_stays`) INPS pays a worker without
dependants two fifths of the band until the day before the discharge (INPS circ.
132/2021 point 2.3). `has_dependants=False` states it; not stated, the band is
paid whole with a `sickness_dependants_unknown` notice. The CCNL makes up the
reduction, unless its integration follows the indemnity
(`integration_follows_indemnity`, Turismo art. 228 c. 4). A day hospital is a day
of a stay for INPS (same circular), but a stay of a single day is read as its own
discharge and is paid whole, for every CCNL: a known limit.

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
the episode and its relapses. A CCNL that counts several episodes sets a
cumulation instead ([below](#sickness-counted-over-several-episodes)).

The payable days of each class are counted with the CCNL daily quota of an
unpaid absence (`work_rules.absence_rules.daily_divisor_method`), the same
count as a hire or termination month, unless the sickness rules set their
own (`work_rules.sickness_rules.daily_divisor_method`: the CCNL lavoro
domestico pays sickness in thirtieths and absences in twenty-sixths), and
never exceed one monthly pay,
however many episodes the month holds: the episodes of a run are taken by
first day, whatever their order in the facts, and the days past the pay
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
`insurer_ratei_unknown`, and nothing is withheld.

The closing state records each episode up to its last processed day
(`EmploymentAccrualState.sickness_episodes`); `OpeningBalances` takes the
same records for a worker taken over from another provider. Each episode
records one `sickness` decision with the classified days in its inputs.

| Missing | Effect |
|---|---|
| CCNL `work_rules.sickness_rules` | Nothing posted; `incomplete` issue `sickness_rule_missing` |
| CCNL daily quota | Nothing posted; `incomplete` issue `sickness_daily_quota_missing` |

#### INPS daily base

INPS pays its share on the retribuzione media globale giornaliera (RMGG) of
the month immediately before the illness (INPS circ. 134368 A.G.O. 14 of 28
January 1981, point 11; circ. 55 of 4 April 2024, Allegato 1), on the days
it pays (point 7.3): an operaio the weekdays, the Saturday of a short week
included, not the Sundays and the national holidays; an impiegato, and a
lavoratore dello spettacolo, every day but the holidays falling on a Sunday.
The national holidays are those of L. 260/1949 as amended
(`knowledge/calendar/holiday/national.json`: 4 October from 2026). `SicknessEpisode.inps_base`
(`InpsSicknessBase`) states the pay of that month as the payroll history
holds it: the *retribuzione teorica* of its UniEmens flow, the days worked
or paid, the other recurring payments of the year and, for a month not
worked in full, the pay of a whole month. The engine adds the monthly share
of the additional months of the CCNL in force in that month, on the pay of
a whole month:

| Worker | RMGG |
|---|---|
| impiegato, quadro, dirigente (point 11.2) | (pay + share) / 30 |
| impiegato of a month not worked in full (point 11.2 d-f) | pay / days worked or paid, Sundays and paid holidays included + share / 30 |
| operaio (point 11.3) | pay / days worked or paid + share / 25 |
| lavoratore dello spettacolo (INPS circ. 132/2021 par. 2.4; `SpettacoloSicknessBase`) | pay of the last 40 daily contributions, 13th and bonuses included / their number; at most 100 EUR for a fixed-term worker |

The base is fixed for the episode: a pay change during it moves the CCNL
deduction and the employer top-up, not the INPS share, and a relapse
without a base of its own takes that of the episode it continues. The
`sickness` decision records it as `inps_daily_base`.

Without a base the engine can read (no `inps_base` in the relapse chain,
an operaio without the days, an impiegato of a month not worked in full
without the pay of a whole month, an unknown category, or a lavoratore
dello spettacolo without the pay of the last daily contributions) the INPS
share is computed on the CCNL daily quota meanwhile and the episode has the
provisional issue `sickness_inps_base_unknown`, a `missing_fact` blocker
on `inps_base`: the run is not payable until the fact is stated.

One engine limitation stays open: for a CCNL without a cumulation, tiers
and comporto count one relapse chain, not the CCNL window across episodes
(`sickness_cumulation_window`).

#### Sickness counted over several episodes

`work_rules.sickness_rules.cumulation` holds the rules of a CCNL that
counts the sickness of several episodes. Metalmeccanici Federmeccanica
(Sez. Quarta Titolo VI Art. 2) is the first:

| Seniority | Full pay | Then | Comporto breve |
|---|---|---|---|
| up to 3 years | first 122 days of the chain | 80% | 183 days |
| 3 to 6 years | first 153 days | 80% | 274 days |
| over 6 years | first 214 days | 80% | 365 days |

- The chain sums the days of consecutive episodes; it restarts for an
  episode that starts after at least 61 calendar days of work.
- The comporto counts the sick days of the three years that end on the
  day; a day past it is left out with an `incomplete` issue (the comporto
  prolungato and the days added for a certified disability are not
  modelled).
- From the fourth short absence (at most 5 days) of a calendar year, the
  first three days are paid 66%, from the fifth 50%, unless the CCNL
  exempts the absence (`SicknessEpisode.short_absence_exempt`).
- The band is the one of the seniority on the first day of the episode.

A seniority band can count over its own window (`window_months`: Logistica
Confetra art. 63, 24 months up to 5 years of seniority and 30 above) and pay
the days past its full-pay days by steps (`steps`, by day of the count: the
PA comparti pay 90% for 3 months and 50% for the next 6); a day in no step
takes `reduced_integration_rate`.

Without `reset_after_days` there is no chain: the full-pay days are counted
over the same window as the comporto. The CCNL lavoro domestico (Art. 27
cc. 4-7) pays the sickness within the comporto, 50% up to the third day
and 100% from the fourth, for at most 8, 10 or 15 days "complessivi
nell'anno" by seniority, and keeps the job 10, 45 or 180 days in the 365
days from the event.

A fact the engine does not know raises a `provisional` issue, a blocker,
only when it could change a day the run pays:

| Issue | When | Settled by |
|---|---|---|
| `sickness_history_unknown` | days before the recorded history could pass a threshold | `OpeningBalances.sickness_known_from` (the hire date when the imported episodes are complete), or `Employment.employment_period` |
| `sickness_seniority_unknown` | the counts pass the days of the first band | `Employment.seniority` |
| `sickness_short_absence_exemption_unknown` | a short absence could be reduced | `SicknessEpisode.short_absence_exempt` |
| `sickness_fixed_term_prior_work_unknown` | a fixed-term episode without its days of work before it | `SicknessEpisode.prior_worked_days` |
| `sickness_seniority_band_changes` | the band changes within the days paid | not modelled |
| `sickness_hospital_stays_unknown` | a reduced day of a CCNL that pays long hospital stays in full (Federmeccanica: over 10 consecutive days, up to 61 days) | `SicknessEpisode.hospital_stays` |
| `sickness_dependants_unknown` (a notice, it does not block) | INPS pays a day of a hospital stay | `SicknessEpisode.has_dependants` |
| `inps_seasonal_payer_unknown` (a notice, it does not block) | a seasonal contract of a CCNL whose clause was not read, or a contract not stated of a CCNL that leaves the payment to INPS | `FixedTerm.peak_period`, or not modelled |
| `sickness_hospital_stay_not_modelled` | a reduced day of a CCNL whose hospital rule is not in the bundle | not modelled |
| `sickness_serious_illness_unknown` | a reduced day of a CCNL that treats a particularly serious illness apart (Logistica art. 63: 18 months in full, outside the comporto; Concia art. 60 B: comporto 2, 3, 4 months longer) | `SicknessEpisode.serious_illness` |
| `sickness_fixed_term_proportion` | a fixed-term contract (periods scaled to its length) of a CCNL whose clause is not in the bundle | not modelled |
| `sickness_contract_months_unknown` | a fixed-term contract of a CCNL that scales the days in direct proportion (Federmeccanica: up to 24 months, over 24), past the days of a contract of one month | `FixedTerm.planned_months` |

An import without `sickness_known_from` lists the sickness of its tax year
only, from 1 January; the engine's own chained state lists every sick day
of the employment.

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

### Paid leave: ferie, ROL and ex festività

A CCNL whose leave clauses were read states, in `work_rules.leave_rules`,
each bucket with its provenance: `ferie_accrual` (the twelfths of the
yearly days of `entitlement_tiers` and how a month fraction counts),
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
`suspends_accrual`. The permit hours of a part-time worker are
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
(`leave_accrual_not_modelled`), gives no basis
(`termination_basis_not_sourced`, `permit_basis_not_sourced`), a bucket is
overdrawn (`leave_taken_beyond_accrual`: the recovery is not sourced) or
imported balances miss the leave (`missing_fact leave_balances`).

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
and TFR base; `False` leaves them to the worker; not stated, the run settles no
leave and has a `missing_fact recover_excess_ferie` blocker. A withholding above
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
| Chimica | 20 / 25 days, fraction > 15 days | ROL 68 h (giornalieri, 2x5, 2x6), ex festività 40 h | divisor not stated |

The balances are carried in the state and shown on the result
(`PeriodResult.leave_balances`); see [Payroll state](payroll-state.md#leave-balances).
Not modelled, each a limitation of its CCNL: the payout of the residual
permits at the CCNL deadline (Commercio 30 June, Federmeccanica conto ore
after 24 months), the hours absorbed by a 38- or 39-hour week, sector, shift
and comparto hours, and vertical part time.

See [absence and termination events](work-rules-events.md) for the remaining tasks.
