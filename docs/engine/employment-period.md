# Employment period

Use employment dates to compute only the runs the worker served. For example, a worker hired in July and leaving in September has three regular runs.

How the dates of the employment select the runs of a year and pay a month
covered in part. The entry point is [Computing payroll](index.md).

`Employment.employment_period` selects the runs of the year:

- a regular run for every month with at least one employed day;
- an extra-month run only when its payment month is such a month, so a
  worker employed from July to September has no tredicesima or
  quattordicesima run;
- one IRPEF withholding slot per selected run, so the conguaglio settles on
  the last run of the employment;
- an employment with no day in the year raises `InvalidInputError`.

A month the employment covers only in part (hire on the 15th, end before the
last day) keeps its run and pays the daily quotas of its employed days, in
`calculate_period` and in the year plans alike. The quota is the one the CCNL
sets for unpaid absences, `work_rules.absence_rules.daily_divisor_method`,
with its provenance:

- `by_22`: one twenty-second per employed Monday to Friday (a five-day
  week);
- `by_26`: one twenty-sixth per employed Monday to Saturday (Sundays are not
  paid days, a public holiday on a weekday is);
- `by_30`: one thirtieth per day of a 30-day commercial month (a span to the
  month end runs to day 30, day 31 counts as day 30);
- `by_hourly`: `daily_hours / hourly_divisor` per employed Monday to Friday;
  with `absence_rules.part_month_less_hours` the whole month less the same
  quota for each Monday to Friday out of the employment, never below the hours
  worked once half of the month is out (Chimica art. 16 point 1 b);
- `by_month_hours`: one share per employed Monday to Friday out of the
  Mondays to Fridays of the month (weekday holidays included), for a CCNL
  that deducts unworked hours in proportion to the working hours of the
  month. Sick days use the same divisor.

These weeks end with a Sunday of rest. When `Employment.weekly_rest_day` is
another day the week ends with that day: with the rest on Monday, Monday to
Saturday becomes Tuesday to Sunday, and Monday to Friday becomes Tuesday to
Saturday. No CCNL text names the second free day of such a week; the engine
takes the day before the rest. The same days count in a hire, a termination, a
promotion inside the month, a sickness, an injury and the leaves an insurer
pays.

Each pay component is prorated and rounded on its own, after the part-time
ratio, and never above one monthly pay (2 March 2026, a Monday after a
Sunday 1st, pays the whole of March). The `base_salary` decision has reason
`pay_chain_prorated` and records `employed_from`, `employed_until`,
`divisor_method`, `payable_days` and `divisor`; the absence rule and, for
`by_hourly`, the hourly divisor join the rules of `base_salary`.

The monthly pay of a competence month is posted once, by the run that
closes the month first. The regular run posts it. A termination run posts
it, prorated the same way, only when the regular run of its month is not
closed in the opening state (a termination closes the competence year, so
no regular run of the month can follow it); after the regular run it posts
no monthly pay, only its own items (events, TFR, the second conguaglio). An
adjustment run corrects a run already closed and never posts the monthly
pay. A run that posts none has a `base_salary` decision with reason
`monthly_pay_posted_by_another_run`, amount 0.00 and input
`monthly_pay_posted_by` (the regular run id, or `corrected_run`).
A regular or termination run of a month outside the months of a vertical
part time (`Employment.work_pattern`) posts no monthly pay either: reason
`vertical_part_time_month_not_worked`, amount 0.00 and input
`month_worked=false`.
Extra-month runs follow the accrual rule below.

A month whose hours or level change on a day other than the first pays each
stretch for its payable days. What is due at the end of the employment (the
leave left, the notice) takes the pay of the last stretch, and a holiday on a
Sunday the pay in force on its day, never the mean of the month. Two
exceptions for the ferie: those left after a lower pay keep the mean, unless
the CCNL values them at the hours they matured at (Logistica art. 56; for the
part-time workers Commercio, DMO, Confesercenti, Studi professionali, CED and
FIAIP), and those taken beyond the accrual are withheld at the lowest pay of the month.

A sickness, a work injury and a leave are deducted and paid at the pay of
their days: the two sides of one that crosses the change are paid apart, like
one that crosses two months, and the items of the later side name its first
day (`_from_16`). Overtime, night work, an unpaid absence, a day of electoral
duty and a trip take the pay of their day. The bound on what the leaves without
employer pay take off counts each day left at the pay of its side. A month
without a day worked keeps the mean, so that nothing of it is left, with the
notice `month_of_a_change_at_mean_pay`.

A CCNL whose data define no daily quota (no `absence_rules`, or `by_hourly`
without `daily_hours` or an hourly divisor in force) never pays the month in
full: the run posts no pay, the `base_salary` decision is `provisional` with
reason `partial_month_rule_missing` and no amount, and the
`partial_month_rule_missing` issue (`incomplete`) makes it not payable.

Extra months accrue per qualifying month of their window, counted from the
employment dates and never from the runs already closed:

- the 12-month window ends in the payment month and starts at the hire date
  when the worker was hired inside it (hire on 15 March: the June
  quattordicesima accrues March to June, 4/12);
- A month qualifies under `parameters.accrual_rule`. For threshold rules,
  compare its accruing days with `min_days`: `more_than` means strictly
  more than the threshold; `at_least` includes it. Other methods count
  partial months in days, working days or cumulated fractions.

### Accrual methods

| Method | Partial month | Contract example |
|---|---|---|
| `more_than` | More than 15 calendar days | Metalmeccanico Federmeccanica, sez. quarta, titolo IV, art. 7: "la frazione di mese superiore a 15 giorni va considerata come mese intero". |
| `at_least` | 15 calendar days or more | Terziario Confcommercio art. 204: "superiori o uguali a 15 giorni". |
| `working_days_26` | Monday to Saturday, in twenty-sixths of a rateo | Turismo 2024 art. 160 c. 2; fixed terms only in Terme art. 37 III (`parameters.accrual_rule_fixed_term`). |
| `days_365`, `days_360` | A twelfth per full month, then a 365th or 360th of a year for each partial day | Sanità 2022-2024 art. 60 c. 4; Area I dirigenza 2006 art. 63 c. 4. |
| `service_days_365` | A 365th of a year for every day served | Funzioni Locali 2022 art. 75 c. 3. |
| `cumulated_fractions` | Sum partial-month days, one rateo per 30 days and one for a remainder of 15 or more | Pubblici Esercizi art. 183 c. 2. |
| `weekdays_share` | Partial-month Monday to Friday days over those of the month, by hours of a five-day week | Calzaturiero 2024 art. 83: "proporzionale alle ore di effettiva prestazione". |

### Other accrual conditions

A clause a renewal changed carries its
`valid_from` and the `previous` clause: each month of the window is counted
with the clause in force on its first day (Turismo: cumulated fractions until
30 June 2024, twenty-sixths from 1 July). The decision then
records the `day_units` accrued beyond the whole months. A threshold
can count working days instead of calendar days (`working_days`: Monday to
Saturday, Cooperative sociali art. 79, "superiore ai 15 giorni
lavorativi"). `unpaid_periods_deducted` marks a clause that takes the
periods without pay off the extra months (Turismo art. 160 c. 3: "saranno
detratti i ratei relativi ai periodi di assenza dal lavoro non retribuiti"):
the days of an `AbsenceEvent` absent whole accrue nothing, whatever its
`suspends_accrual`, an absence of some hours leaves the day served (one worth a
day or more that does not fill the days it covers is still asked), and under
`working_days_26` each day absent takes a twenty-sixth off the month, in
February as in July. The rule is stored only for
the 66 CCNLs whose signed text was read, with the article and the quote
(status `assumed` until a named reviewer checks it). The other CCNLs use
the engine default, at least 15 days, recorded as a `missing` rule: a run
whose window has a partly accrued month then adds `rule_source_missing`
and is `incomplete`; a window of whole months does not read the rule.


### Inputs recorded on the rateo decision

Each rateo paid records a `base_salary` decision `extra_month_ratei_counted`
with the months, the partly accrued months, the threshold, the comparison
and whether the rule is the CCNL clause (`ccnl`) or the default
(`engine_default`); a `PeriodInput` does not carry a rule of its own
(`request` is the origin of a rule an internal request carries); and what
scaled it: `scale` (the factor of hours and maternity share the ratei are
paid at), `hours_ratio` of the run and the window of the state it opened
with (`state_through`, `state_matured`, `state_liquidated`,
`state_weighted`, `state_days_known`; `"none"` without a window).

### Exceptions that change entitlement

- An `AbsenceEvent` with `suspends_accrual=True` (for example aspettativa non
  retribuita) removes its calendar days from every window. The caller says
  which absences suspend accrual: `False` for an ordinary unpaid absence,
  which reduces pay, not the ratei. Left `None`, the days count as accruing
  and a rateo they could change is `provisional`, with a `missing_fact`
  blocker for `suspends_accrual`. What a single `calculate_period()` call
  on an extra-month run knows of the months before it depends on its
  opening state:
  - a state the engine closed (a `closing_state`, stored and read back or
    not) records, for each window, the ratei matured, the days that accrue
    nothing or are unknown, and the ratei weighted by their hours and
    maternity share: the run counts them as the year plan does;
  - a state imported with `OpeningBalances.extra_month_windows`
    (`ImportedRatei`) states the ratei matured up to a day, not the days
    behind them: they replace the months the rule counts up to that day,
    and the months after it count from their own days;
  - with no history (the zero state, or a state without windows) the run
    counts from the employment dates only: the absences and hours of the
    earlier months are not known;
- the days of a sickness past the months the post is kept for accrue no extra
  month where the CCNL says so (`SicknessCumulation.extra_months_within_comporto`;
  Commercio, operatori di vendita, protocol art. 17);
- past the comporto a CCNL can stop a part of the leave too
  (`SicknessCumulation.leave_past_comporto`; Informatica Unimatica, art. 58): the
  ferie of the categories it names go on at the four weeks of the law alone, 20
  days a year on a five-day week, and in the days a certified disability adds the
  permits stop as well. Chimica affini PMI, art. 45: for every category, the permits
  on every day past the comporto, and 20 days on a six-day week too, because a day
  of ferie there is a fifth of the week (`ferie_in_fifths`);
- where the normal pay holds the premiums of the regular shifts
  (`WorkRules.regular_shift_premiums`; Informatica Unimatica, arts. 114 and 115;
  Chimica affini PMI, art. 34, where they stay out of the TFR as every premium does),
  the caller states their monthly average in `PeriodFacts.shift_premium_average`:
  it is in the tredicesima and its ratei, in the sickness, injury and maternity and
  the TFR of those days and of a paternity leave, in the notice, in a holiday on a Sunday and in the leave
  left at the end. Unstated for a worker on shifts, a run that pays one of these
  reports a `missing_fact` blocker `shift_premium_average_unknown`;

For ASSIV art. 108, the GPG night and risk daily allowances enter only the
thirteenth, including termination twelfths. State the year's monthly average in
`PeriodFacts.thirteenth_presence_average` (zero for none); an unstated average
blocks a thirteenth run, while an unstated worker role is reported rather than
assumed to be GPG. Administrative presence does not qualify.
- when the employment ends before an extra month's payment month, the ratei
  accrued up to the termination are paid on the last regular run as
  `extra_month_earning` items (ordinary IRPEF, INPS and TFR base). A
  quattordicesima whose June run was already paid restarts in July, so an
  end in September liquidates 3/12 of the next one;
- on a CCNL with a `raccordo_element` (the ERC of the CCNL grafici
  editoriali), the run that pays or liquidates the tredicesima also pays
  `Employment.erc_amount` x its months / 12 as a `raccordo_element_earning`
  (ordinary IRPEF and INPS, outside the TFR base). An unstated ERC leaves it
  out with a `missing_fact` blocker `erc_unknown`;
- on a CCNL with an `hourly_pay` (the operai of the CCNL edilizia
  industria), the run that posts the monthly pay of a worker of one of its
  `categories` pays the pay chain over the hourly divisor times
  `PeriodFacts.ordinary_hours_worked` (a part-time worker the full hourly
  rate on the hours worked), and each of its `percentages` of the base
  salary and the named allowances as an `hourly_percentage_earning`
  (ordinary IRPEF, INPS and TFR base): settlement `cash` is paid with the
  pay (riposi annui 4.95%), settlement `cassa_edile` is accrued with the
  Cassa Edile net of the withholdings (18.5%, Allegato D), so its `net_rate`
  of the base (14.2%) is withheld from the net pay as an
  `employee_withholding_item` on `bilateral_fund_employee`. Ferie and permit
  hours are not paid as days, sick days deduct nothing, an `AbsenceEvent`
  is rejected with `InvalidInputError` (its hours are already left out of
  the hours worked), the hours on the duties of a higher level
  (`ContributableHours.at_levels`) are paid at that level where the CCNL has
  the clause (`higher_duties`, Edilizia ANCE Art. 3) and refused elsewhere, the
  IRPEF
  projection adds the percentages of a full month to each regular payment
  to come, and the
  `base_salary` decision has reason `pay_chain_paid_by_the_hour`. Unstated
  hours pay nothing, with a `missing_fact` blocker `hourly_pay_hours_unknown`.
- an `hourly_pay` with a `month` (the levels B, D2 and D4 of the porters)
  counts the hours when they are not stated: the week of the worker
  (`weekly_hours`, `work_pattern`, `full_time_week_days`,
  `weekly_rest_day`; five days when none is stated) on the days of the month,
  less the holidays and the time the absences of the run take, permits paid
  by INPS included. The notice `hourly_pay_hours_counted`, which does not
  block, states the hours and the week. A stated `ordinary_hours_worked` takes
  their place: it holds the hours of the ferie and of the paid permits, and
  not those of the holidays. A holiday is a sixth of the week. The absences
  deduct nothing, since their hours are not there, and the TFR keeps the pay
  of a sickness, an injury or a maternity (art. 2120 c. 3 c.c.). A change of
  level or of hours inside the month is refused.

The work deduction (art. 13 TUIR), the ulteriore detrazione (L. 207/2024
art. 1 c. 6) and the trattamento integrativo are proportioned to the days of
employment in the tax year, at most 365.

CCNL and level validity does not drop runs: a month the salary table does not
cover fails in the salary lookup.

```python
from datetime import date

from ccnl_engine import CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine
from ccnl_engine.inputs import EmploymentPeriod, Permanent

engine = PayrollEngine.bundled()
employer = EmployerProfile(headcount=Headcount(50))

short = engine.calculate_competence_year(
    CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 7, 1), date(2026, 9, 30)),
        ),
        employer=employer,
    )
)
print(len(short.period_results))  # 3: July, August, September
print(short.annual_gross)  # 6243.15: three months plus 3/12 of each extra month
```

Many clauses accrue the quattordicesima from 1 July to 30 June and pay it at
the beginning of July. Its run is the one of June, whatever the day of the
payment: a run of July would count one month too many, and is refused. To pay
it with the July salary, move the day. This example uses `date`,
`CompetenceYearPlan`, `Employment`, `Permanent` and `employer` above:

```python
july = CompetenceYearPlan(
    year=2026,
    employment=Employment(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        contract_type=Permanent(),
    ),
    employer=employer,
    payment_dates={"2026-06-fourteenth": date(2026, 7, 27)},
)
```

It is computed on the pay of June, that of the clause ("in atto al 30 giugno").
Eight clauses name no day of that pay (Multiservizi, Autorimesse, Noleggio
autobus, Recapito, Vigilanza): paid from 1 July, their quattordicesima is
computed on the pay in force in July, so on a rise of that day.

The refusal reads the run and the calendar alone: a caller who states
`extra_month_accrual` decides the months of the extra month.

Where the CCNL names no accrual period, a `CalendarOverride` with the reason
`PAYMENT_MONTH` can move the run itself, and the twelve months with it.

## Average shift premium

The premium of a shift is paid by its event. A CCNL may also put the average
of the cycle in the pay of the days not worked (`work_rules.shift_averages`;
Chimica art. 10): the monthly pay at the rate of the role in
`Employment.roles`, 18% for `turno_3x7`, enters the tredicesima, each day of
ferie taken, each holiday of Monday to Friday without a `HolidayWorkEvent`, the
holidays on a Sunday, the sickness, the injury, the maternity, the ferie left at
the end and the notice indemnity of a worker on shifts when the employment ends.
D1 at 2,420.26 has 435.65 in the tredicesima and 19.92 a day of ferie. The
permits by the hour do not hold it; the TFR of a sickness, an injury or a
maternity does. The cycle rotates evenly. A worker on shifts for part of the year
states `PeriodFacts.thirteenth_shift_months`; without it every matured month counts, with a `thirteenth_shift_months_unknown` notice
that does not block. No event says that a holiday was a rest day of the cycle:
without a `HolidayWorkEvent` it is paid as a holiday not worked. The average is
paid for the holidays from Monday to Friday: a worker whose cycle holds Saturdays
has none for a holiday on a Saturday.

A clause may state one part alone: `rates` for the days not worked,
`thirteenth_rates` for the tredicesima. A CCNL that pays the shifts by the
month (Chimica, Lubrificanti e GPL artt. 9/10: 18.5, 11.5, 10.5 or 4.5% by role)
has an allowance on the level; `monthly_allowances` lists it, and its part of the
13th and 14th is a twelfth for each month on shifts, `thirteenth_shift_months`
and `fourteenth_shift_months`. In that sector only the months wholly on shifts
count ("dodicesimi interi"); in the chemical one a fraction above 15 days is a
month.
