# Domestic work (*lavoro domestico*)

Use this guide to prepare a domestic payroll run. For example, a non-live-in worker on 20 weekly hours uses the CCNL 40-hour full-time week.

Domestic employment (*lavoro domestico*) follows a contribution system entirely
different from the general regime. Understanding the differences is essential before
computing payrolls for this sector.

See [Domain: Social contributions](../domain/components.md#9-social-contributions-inps)
for the background on the general and flat-rate systems.

## Key differences

| Feature | General regime | Domestic work |
|---|---|---|
| INPS contributions | % of gross salary | Flat rate per hour worked (INPS quarterly tables) |
| INPS base | Proportional | Depends on wage bracket |
| Employer as *sostituto d'imposta* | Yes, withholds IRPEF at source | **No**, the worker files directly |
| `weekly_hours` required | No | **Yes**, needed to compute flat INPS |
| IRPEF and surcharges withheld | Yes | No |
| Trattamento integrativo, somma esente, ulteriore detrazione | Paid on the payslip | No |
| Substitute taxes (PdR, renewal, night and shift regimes) | When eligible | No, the amount is ordinary income |

## Usage

Pass `weekly_hours` on `Employment` and the `contributable_hours` of the run
on `PeriodFacts`. The engine uses them together with the flat-rate INPS table
to compute contributions. For a standard live-in worker whose agreed hours are below 54, also pass
`full_time_weekly_hours` so the engine can scale monthly pay. Non-live-in
work defaults to the CCNL 40-hour full-time week. Reduced-hours live-in pay
is flat up to 30 hours.

Both facts are value objects validated when they are built: `WeeklyHours` must
be a positive `Decimal` of at most two decimal places (and not above
`full_time_weekly_hours` when that is given), and
`ContributableHours` must be a non-negative `Decimal`. Impossible values raise
`InvalidInputError` instead of producing negative
contributions.

```python
--8<-- "docs/examples/domestic/example.py"
```

## Convivente vs. non-convivente

The library includes three separate JSON files:

- `lavoro-domestico-convivente.json`: live-in domestic worker, Tabella A
  (art. 14 c. 1 lett. a, up to 54 weekly hours)
- `lavoro-domestico-convivente-orario-ridotto.json`: live-in worker of
  levels B, B super and C hired under art. 14 c. 2, up to 30 weekly hours,
  Tabella B
- `lavoro-domestico-non-convivente.json`: non-live-in domestic worker

Each file carries the correct INPS rate table and level structure for that variant.

The monthly minimum of a non convivente is the Tabella C hourly rate times
40 × 52 / 12 (CCNL of 28 October 2025, art. 14 c. 1 lett. b and chiarimento a
verbale 1): level CS, €8.30 an hour, is €1,438.67 a month.  The hourly divisor
of the file is 173.33, so the hourly rate the INPS bracket reads is the table
rate to the cent.

The full time of a non convivente is therefore the 40 hours of the CCNL, not a
fact of the household: the file states it as `hourly_divisor_weekly_hours`,
and a run whose `full_time_weekly_hours` is not stated takes it.  B at 20
weekly hours is €1,215.07 × 20 / 40 = €607.54, without a missing fact.  A
stated full time is kept; more than 40 weekly hours keep the missing
`full_time_weekly_hours`, since the excess is overtime or another agreement.

A convivente under art. 14 c. 2 is paid the Tabella B minimum "qualunque sia
l'orario di lavoro osservato nel limite massimo delle 30 ore settimanali",
board and lodging in full: level B super is €737.39 a month at 20 or at 30
weekly hours. The file sets `flat_pay_max_weekly_hours` to 30, so the pay is
not proportioned, no full time is needed and more than 30 weekly hours raise
`InvalidInputError`. Seniority is 4% of the Tabella B minimum (art. 37). The
hourly pay is the monthly pay over the hours worked, `weekly_hours` x 52 / 12,
for the INPS hourly bracket, the overtime and the proration: B super at 10
weekly hours is €17.02 an hour, the third INPS bracket.

A convivente under art. 14 c. 1 may agree fewer than 54 weekly hours, but
Tabella A gives monthly values and the CCNL no rule to proportion them. The
engine scales the pay on the stated full time, as a part time (C super at 40
of 54 hours: €884.33).

## Cas.Sa.Colf contribution

The CCNL charges contributi di assistenza contrattuale for the Cas.Sa.Colf and
its other joint bodies: €0.06 per paid hour, of which €0.02 withheld from the
worker and €0.04 paid by the employer (art. 54 c. 2, due at this rate from 1
January 2021, chiarimento a verbale 6).  The engine charges them on the
`contributable_hours` of the run, posts the worker share to the
`bilateral_fund_employee` account (it reduces the net) and the employer share
to `bilateral_fund_employer` (it adds to the employer cost), and records an
`assistance_contribution` decision with the hours, rates and the clause as its
source.  A run is charged on the hours it states, INPS and Cas.Sa.Colf alike:
a tredicesima stated with 0 hours charges nothing, but a competence year gives
every run, the tredicesima included, the hours of its `default_facts` (see
the `extra_month_hours` limitation below).

## Board and lodging of a convivente

A convivente receives board and lodging in kind.  Their valore convenzionale
is set by Tabella F (art. 36 c. 3): in 2026 €2.33 for pranzo e/o colazione,
€2.33 for cena and €2.00 for alloggio a day, a month being 30 days, so
€199.80 a month.  Every level of `lavoro-domestico-convivente.json` carries it
as the allowance `vitto_alloggio`, flagged `in_kind`:

| Run | Effect of board and lodging | Source |
|---|---|---|
| Regular | Not paid in cash; counted in the TFR base: (1,193.84 + 199.80) / 13.5 = €103.23 for level CS | art. 41 c. 1 |
| Tredicesima | Paid in cash: 1,193.84 + 199.80 = €1,393.64 for a full year | art. 39 c. 1, chiarimento a verbale 5 |
| Ratei at termination | Included in the tredicesima ratei | art. 39 c. 2 |
| Notice indemnity and ferie left | Included in the monthly pay they are measured on | arts. 17 c. 6 and 40 c. 4, chiarimento a verbale 5, art. 2121 c. 3 c.c. |
| Overtime and premiums (night, Sunday, holiday) | Paid on the global pay, board and lodging included, and in the TFR base whether regular or not: ten hours of Sunday overtime of level B super, €85.69, take the TFR of the month from €92.83 to €99.18 | art. 41 c. 1 |
| Unpaid absence | A day off is 1/26 of the cash pay, €40.52 for level B super; 1/26 of the value in kind, €7.68, leaves the TFR base. Hours stated without `working_days` leave it. A month without pay takes off the whole value, an almost empty one the same share as the cash | art. 19 c. 6, chiarimento a verbale 1 |
| Reduced hours | Not reduced | art. 14 c. 2 |

Two values are paid in cash on the days the request states:

- `BoardLodgingEvent`: the days a convivente does not take board and lodging
  (ferie art. 17 c. 7, sospensioni art. 18 c. 1, matrimonio art. 24 c. 2,
  malattia and infortunio outside hospital art. 27 c. 9 and art. 29 c. 7);
- `MealIndennityEvent`: the meal owed and not given to a non convivente on
  six or more hours a day with continuous presence (art. 14 c. 8).

One case is an open limitation, recorded on every tredicesima run:

- `<ccnl>/extra_month_hours`: no source in the bundle says whether a
  tredicesima carries contributable hours; the engine charges INPS and
  Cas.Sa.Colf on the hours the run states, and a competence year states the
  hours of a regular month.

## Advance on the TFR

The worker may ask once a year for up to 70% of the TFR accrued (art. 41 c.
2): state it as a `TfrAdvanceEvent` on the run that pays it. A second one in
the year, or one above 70%, is paid with a notice. Level B super convivente
with a fund of €1,000.00 and an advance of €700.00 on 20 January 2026: at an
end on 31 March the €300.00 left are revalued by 1.4373% and the €700.00 by
the 0.3630% of January, €6.85 instead of €14.37. See
[TFR advance](work-rules-taxed-events.md#tfr-advance-during-the-employment).

## Leaves of a domestic worker

INPS pays the workers of domestic and family services their indemnities itself
(D.L. 663/1979 art. 1 c. 6), so the family advances nothing. The file states it
as `insured_absence.inps_pays_directly`: a maternity leave, the ten days of the
father and a gender-violence leave deduct their days, post no indemnity, ask
for no `rmgg` or base pay, and still accrue the ferie, the tredicesima and the
TFR of days worked (arts. 21 and 25).

| Leave | On the payslip | Accruals |
|---|---|---|
| Maternity, ten days of the father, gender violence | The days deducted; INPS pays the worker | In full |
| Up to four months after the maternity (art. 25 c. 7) | The days deducted | None, TFR included |
| Work injury | Three days in full, then INAIL | The tredicesima for 10, 45 or 180 days by seniority (arts. 29 and 39 c. 3) |

The parental leave of the law does not reach domestic work (D.Lgs. 151/2001
art. 62): a `ParentalLeaveEvent` is the unpaid leave of art. 25 c. 7. The engine
does not check its four months, nor that it follows the maternity at once.

A sickness accrues the tredicesima while the job is kept, 10, 45 or 180 days by
seniority and half as long again for an oncological illness (arts. 27 and 39 c.
3): a year of service and a sickness from 1 March to 30 June leave nine twelfths.

The tredicesima accrues in a maternity leave or an injury "per la parte non
liquidata dagli enti preposti" (art. 39 c. 3). The clause sets no deduction, and
the run pays the ratei whole. The other reading takes off the part inside the
INPS indemnity: five months of maternity of a live-in level CS on 54 hours are
580.68 here and about 134.28 by the other. The part of INAIL is not known.

## Notice

Art. 40 sets the days by weekly hours and service. On top of them:

- `NoticeIndemnityEvent.maternity_leave_ended_on` doubles the notice of a
  dismissal received within 30 days of the end of the leave (c. 2);
- `Employment.service_lodging` states the independent dwelling of the
  employer: 30 days up to a year of service, 60 beyond it (c. 3). A worker who
  resigns owes them whole, and a run that withholds them raises
  `notice_housed_resignation_reading` with the amount if they were halved;
- the role `first_hire_other_region` in `Employment.roles` gives three days of
  notice on a dismissal within the probation (art. 12 c. 4);
- a resignation with `naspi_case` `PROTECTED_MATERNITY` owes no notice (art. 25
  c. 5) and has the notice indemnity of a dismissal, €754.89 for 15 days of
  level C super: art. 25 c. 1 applies the law on maternity, and D.Lgs. 151/2001
  art. 55 c. 1 gives it. The case is also that of a father, only after a
  paternity leave (art. 55 c. 2). It is a reading: art. 25 c. 1 applies that law
  "con le limitazioni ivi indicate", and art. 62 of the decree does not name art.
  55 for domestic work. By it nothing is owed: the run says so with both
  amounts, in the notice `notice_protected_resignation_reading`.

## A shared job

Two workers may share one job (lavoro ripartito, art. 8). The pay of a
convivente is by the month, so state `SharedWeeklyHours(value, job_hours)` as
`weekly_hours`: each worker takes the share of the hours worked. Level B at 30
of the 54 hours of the job is €546.20 a month, with no full time to state; B
super of art. 14 c. 2 at 15 of 30 is €368.70. The non convivente is paid by the
hour, and `WeeklyHours` is enough.

The run is not told who of the two lives in, and the board and lodging differ:

| Shared job | Applied | Tredicesima and monthly TFR | The other reading |
|---|---|---|---|
| Level B, 30 of 54 hours | The whole €199.80 to each | €746.00 and €55.26 | Scaled by the hours: €657.20 and €48.68 |
| B super of art. 14 c. 2, 15 of 30 | Scaled by the hours | €468.60 and €34.71 | Whole, when both live in: €568.50 and €42.11 |

A worker of the two who does not live in is owed no such value.

## Night care and relief carers

Levels of the convivente and non convivente files hold the other tables of the
CCNL:

| Levels | Work | Table | `weekly_hours` |
|---|---|---|---|
| `BS_NOTTE`, `CS_NOTTE`, `DS_NOTTE` | Night assistance between 20 and 8 (art. 10) | D, a month | 48 |
| `PRESENZA_NOTTE` | Night presence between 21 and 8 (art. 11) | E, a month | 30 |
| `CS_RIPOSI`, `DS_RIPOSI` | Cover of the rests of the full-time carers (art. 14 c. 9) | G, an hour | The hours worked |

Tables D and E are monthly values whatever the hours. State the conventional
weekly hours, eight and five a day (arts. 10 c. 3 and 11 c. 3) on six days: more
raise `InvalidInputError` and fewer change the hourly pay alone. The 20% of
night work leaves these workers out (art. 14 c. 6). A non convivente on night
assistance is owed breakfast, dinner and a place for the night, which count in
the tredicesima and in the TFR as the board and lodging of a convivente do.

The other work asked for during a night of presence is not overtime (art. 11 c.
2): an `OvertimeEvent` on `PRESENZA_NOTTE` is rejected. State a
`PresenceWorkEvent` for the hours of each day, with those between 22 and 6 and
the level of the work done. It is paid on top of Tabella E, inside the TFR (art. 41 c. 1: "sull'ammontare
delle retribuzioni percepite nell'anno"):

| Two hours of level B super | Pay |
|---|---|
| Outside 22 to 6 | 2 × €7.45 of Tabella C = €14.90 |
| Between 22 and 6 | plus 20% (art. 14 c. 6) = €17.88 |
| On a Sunday or a holiday (`rest_day_or_holiday`) | plus 60% alone (arts. 13 c. 4 and 16 c. 3) = €23.84 |

The text does not name the premiums of this work. The engine pays the 20%, the
reading favourable to the worker, and the notice `presence_work_night_premium`
gives both amounts. Add the hours to `contributable_hours`: the five a day of a
presence do not hold them (art. 11 c. 3). The unpaid rest due on the day after a
Sunday worked changes no amount and is left out.

## Holidays of the hourly worker

A worker paid by the hour is owed every holiday, on a day of work or not, at a
sixth of the weekly hours (art. 16 c. 2). The pay of the month holds those on
the days worked; one from Monday to Saturday on a day without hours in
`Employment.work_pattern` adds 1/26 of the monthly pay: level B super from
Monday to Friday is paid €49.67 more for Saturday 25 April 2026. Without the
hours of each day the run adds nothing and raises the notice
`holiday_weekdays_unknown`.

## Transfer

A `TravelAllowanceEvent` with `relocation` pays 20% of the global pay of the
first 15 days in the new comune (art. 32 c. 2): €125.32 for a B super
convivente. State the whole transfer in one event. The refund of the travel and
transport costs (c. 3) is not pay and is not computed.

## No withholding on the payslip

A household employer (*datore di lavoro domestico*) is not a withholding agent.
The withholding agents are listed by art. 23 c. 1 DPR 600/1973 (in force until
31 December 2026) and, from 1 January 2027, by art. 33 c. 1 of the testo unico
of D.Lgs. 33/2025 (art. 243, as amended by D.L. 200/2025 art. 4): entities and
companies, partnerships, individuals running a business or a profession, the
condominium. A private household is not among them. The payroll taxes and
credits of an ordinary payslip all go through the withholding agent:

| Item | Source | Domestic payslip |
|---|---|---|
| IRPEF withholding and conguaglio | art. 23 c. 1-3 DPR 600/1973 | none |
| Addizionale regionale | D.Lgs. 446/1997 art. 50 c. 4 | none |
| Addizionale comunale | D.Lgs. 360/1998 art. 1 c. 5 | none |
| Trattamento integrativo | D.L. 3/2020 art. 1 c. 3 | none |
| Somma esente, ulteriore detrazione | L. 207/2024 art. 1 c. 7 | none |
| Separate tax of the TFR | art. 23 c. 2 lett. d DPR 600/1973 | none |
| 17% on the TFR revaluations | D.Lgs. 47/2000 art. 11 c. 4 | none |

The net pay is therefore the gross less the employee INPS contributions and the
worker share of the Cas.Sa.Colf contribution (and any other non-tax deduction,
such as unpaid absences). Convivente level A, September 2026, 40 weekly hours
and 173 contributable hours: gross €908.10, employee INPS 173 × €0.31 = €53.63,
Cas.Sa.Colf 173 × €0.02 = €3.46, net €851.01.

The worker settles the 17% on the revaluations with the tax return (art. 11 c.
4). Level B super convivente with a fund of €1,000.00, employment ended on 31
January 2026: the revaluation of €3.63 is paid whole, and its 17%, €0.62, is in
the `tfr_revaluation` decision as `worker_substitute_tax`, for information. The
17% on the revaluations of the earlier years and the separate tax are not
computed.

The engine takes this from the CCNL: `CCNLMeta.withholding_agent` is false for
the `lavoro-domestico` tax sector. For such a run:

- `tax_computation` is empty (no components, no withholding, no credit) and
  the ledger has no `ordinary_tax`, `surtax`, `substitute_tax` or `credits`
  entry;
- each skipped capability (`irpef`, `family_deductions`,
  `ulteriore_detrazione_lavoro`, `trattamento_integrativo`, `somma_esente`,
  `addizionale_regionale`, `addizionale_comunale`) records a final
  `CalculationDecision` with reason `not_withholding_agent`, amount 0 and the
  article as its source, and its capability trace is `not_applicable`;
- a PdR or a pay item under a substitute regime is ordinary income: its
  decision has reason `not_withholding_agent` and no substitute tax;
- the reconciliation invariant `non_agent_untaxed` checks that no tax or
  credit is posted and that the net does not exceed the gross;
- an opening state carrying a credit recovery, a withholding shortfall or
  IRPEF or surtax withheld is rejected with `InvalidInputError`: a household
  employer cannot have produced it.

The taxable income is still accumulated in `state.cash.earnings.taxable`, since
the worker declares it.

**API reference:** [`Employment`, `PeriodFacts`](../api/ccnl_engine.md),
[`PeriodResult`](../api/ccnl_engine.md)
