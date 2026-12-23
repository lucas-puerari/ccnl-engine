# Absence and termination events

## Other events

### Maternity leave and work injury

A `MaternityLeaveEvent` or a `WorkInjuryEvent` is one absence over its
days, like a sickness episode: pass the same event to every regular run
whose month it touches. The run deducts the days at the CCNL daily quota
(a whole calendar month deducts the whole monthly pay) and posts:

- maternity (D.Lgs. 151/2001 artt. 22-23): the INPS indemnity, 80% of the
  pay of the month before the leave over thirty plus the daily rateo of the
  extra months (art. 23 cc. 2 and 4), for every calendar day
  (`maternity_item`, advanced by the employer, outside the INPS and TFR
  bases), and the CCNL top-up of the days within its limit
  (`absence_integration_item`). `MaternityLeaveEvent.maternity_base_pay`
  (`InpsSicknessBase`) states the pay of the month before; without it the
  run uses its own monthly pay and has a `missing_fact` blocker on
  `maternity_base_pay`. The base of an operaia (art. 23 c. 5) and of a month not
  worked in full is not computed yet: the run uses its own monthly pay
  under the open engine limitation `maternity_daily_base`. A leave passed in
  two events, around the birth or for an extension, states in the later one
  `first_day_of_leave`: the CCNL top-up is counted from there;
- compulsory paternity leave (D.Lgs. 151/2001 artt. 27-bis and 29): the
  father's days, ten or twenty for a multiple birth, are deducted one by
  one and the INPS indemnity, 100% of the same daily base of art. 23, is
  paid for each of them (`maternity_item`); there is no CCNL top-up.
  `PaternityLeaveEvent.paternity_base_pay` states the pay of the month
  before, with the `missing_fact` blocker on `paternity_base_pay` without
  it; the base of an operaio and of a month not worked in full falls under
  the open engine limitation `paternity_daily_base`;
- parental leave (D.Lgs. 151/2001 artt. 32 and 34): each day of the span,
  Saturdays, Sundays and holidays included (also those between two pieces
  with no work resumed in between, which belong to a piece), is deducted
  as an unpaid
  absence (`absence_deduction`: out of the INPS and TFR bases, since art.
  2120 c. 3 c.c. does not list it) and paid back by INPS on the base of
  art. 23 (`maternity_item`): 80% for the months of the couple the cohort
  gives (one for leave from 2023 when the last maternity or paternity leave
  ended, or the child was born, from 2023; two from 2024; three from 2025)
  within the parent's three months not transferable and while the child is
  under six, 30% for the rest of those months and the three further months
  of the couple (nine months for a sole parent). `ParentalLeaveTaken` states
  the INPS counters before the event, in days, thirty to a month; a calendar
  month of the span counts as one month. The days beyond the indemnified
  months are paid nothing under the open engine limitation
  `parental_income_condition`; a counter ending inside a calendar month not
  of thirty days falls under `parental_month_split`, and the base of an
  operaio or of a month not worked in full under `parental_daily_base`. An
  unstated `protection_ended_on` that could give more months at 80% is a
  `missing_fact`. The leave keeps the 13th and the leave accrual (art. 34
  c. 5), the 13th in full at the employer's charge under the open engine
  limitation `parental_extra_month_share` (the INPS base already holds its
  daily rateo); a month on leave takes no INPS minimum base, its days
  covered by figurative contributions (art. 35 cc. 1-2). The bundle holds no CCNL treatment of the leave: the run is
  `provisional` with `insured_absence_ccnl_not_modelled`. Leave by the hour
  (art. 32 c. 1-ter, `HourlyParentalLeaveEvent`) takes half the average
  daily hours the event states on each day, two such days a day of leave
  (INPS circ. 152/2015 par. 2.2): the hours are deducted at the CCNL hourly
  base as an unpaid absence and each day is paid half the daily indemnity
  at its rate. A national CCNL rule on the hours of a day of leave
  prevails (art. 32 c. 1-bis): `work_rules.parental_hourly` records it, or
  records that the CCNL sets none (the criterion applies, INPS circ.
  152/2015: it applies without a bargaining that regulates the leave
  "compiutamente"). Hours of its own (`day_hours`, from `effective_from`,
  scaled by the part-time ratio when `part_time_scaled`) make each day the
  share its hours are of a day of leave (ARAN: 6 hours); the shares must
  make whole days, and a day that falls in two days of leave takes each
  one's rate for its part. A CCNL that regulates the ways of the leave
  by the hour without setting its hours (`regulated`, e.g. Federmeccanica:
  blocks of 2 or 4 hours) is outside art. 32 c. 1-ter, which applies "In
  caso di mancata regolamentazione [...] delle modalità di fruizione": a
  day of leave is the average daily hours (INPS circ. 152/2015 par. 2.2),
  with no half-day rule and no ban on cumulation. The run records the open
  limitation `parental_hourly_ccnl_rule` while the CCNL has no record. A company or territorial agreement is a fact of the employer
  (`local_hourly_agreement`): unstated, the run is incomplete with the
  missing fact; stated true, it is incomplete with
  `parental_hourly_agreement_unmodelled`, the agreement's rules not being
  held. Under the criterion (recorded CCNL that neither regulates the
  leave nor sets its hours, no local agreement) a day of leave by the hour that is also a day of nursing
  rest (artt. 39-40) is rejected; the hours of artt. 33 c. 2 and 42 c. 1
  have no event of their own.
  Adoption is not modelled;
- permits to assist a disabled person (L. 104/1992 art. 33 c. 3, three
  days a month for each person assisted): the days are deducted at the
  CCNL daily quota and paid back in full as the INPS indemnity (D.Lgs.
  151/2001 art. 43: 'pari all'intero ammontare della retribuzione',
  `maternity_item`), out of the INPS base since figurative contributions
  cover them (art. 44 c. 2); the 13th and the leave accrual are kept (art.
  43 c. 2). The TFR base keeps the days, as payroll practice holds, under
  the open engine limitation `disability_permit_tfr`. Days split into hours
  (`DisabilityPermitEvent.hours`, at most the three days as hours: weekly
  hours over the working days of the week, times three, INPS msg.
  16866/2007, which the engine does not check) are deducted and paid back
  at the CCNL hourly base of their day, the one an overtime hour without
  the caller's rate is paid with; where the engine cannot derive it the
  hours post nothing, with the `incomplete` issue
  `disability_permit_hours_underived`. The two daily hours of art. 33 cc. 2
  and 6 (and art. 42 c. 1 D.Lgs. 151/2001), to which art. 33 c. 4 applies
  the same artt. 43 and 44, are passed as `DisabilityPermitEvent.hours`;
- daily rests of the first year of a child (D.Lgs. 151/2001 artt. 39-41:
  two rests of an hour a day, one under six hours of work, half an hour
  with a nursery of the employer, doubled for a multiple birth; the event
  states the hours, the engine does not check those limits): the hours
  are deducted at the CCNL hourly base and paid back in full as the INPS
  indemnity (art. 43 c. 1, `maternity_item`), out of the INPS base since
  figurative contributions cover them (art. 44 c. 1); the TFR base keeps
  them, art. 39 c. 2 counting them as hours worked for the pay. Where the
  engine cannot derive the hourly base the hours post nothing, with the
  `incomplete` issue `nursing_rest_hours_underived`;
- extraordinary leave (D.Lgs. 151/2001 art. 42 c. 5): each day of the
  span is deducted as an unpaid absence (`absence_deduction`, out of the
  INPS and TFR bases) and paid back as the INPS indemnity (`maternity_item`):
  the last monthly pay of fixed and continuous items
  (`ExtraordinaryLeaveEvent.last_fixed_pay`, a `missing_fact` without it)
  with the rateo of the extra months, over 365, at most the daily maximum of
  the year (2026: 119.14; a year the bundle does not list is paid uncapped
  with `extraordinary_leave_ceiling_unknown`). The divisor falls under the
  open engine limitation `extraordinary_leave_daily_base`. The span accrues
  no leave and no 13th (c. 5-quinquies), and a month on leave takes no INPS
  minimum base (figurative contributions, c. 5-ter);
- work injury (D.P.R. 1124/1965 artt. 68, 73, 116-117): the injury day is
  paid in full and never deducted, the three days after it at the CCNL
  waiting-period rate (60% by law), from the fourth day the INAIL
  indemnity, 60% of the daily base to the ninetieth day and 75% after it
  (`work_injury_item` when the CCNL makes the employer advance it), and the
  CCNL top-up. The daily base is the monthly pay over the hourly divisor, times
  a sixth of the full-time week: the one stated, else that of the CCNL divisor
  (Calzaturiero: 169 for 39 hours), else 40 hours. The top-up can differ by worker category, also within a
  sub-sector (`injury_rules_by_category`), and a day from which the text
  leaves it open is told by the run (`injury_top_up_open`). Where the CCNL
  withholds the part of the indemnity for the 13th
  and 14th when it pays them (`extra_months_withheld`), the caller states their
  daily pay in the INAIL base (`WorkInjuryEvent.inail_extra_months_pay`) and
  that of the ferie (`inail_ferie_pay`): the run pays those parts and records
  them. The first is withheld with the extra months, the second as the ferie
  are taken, each day an equal share of the days left, and at the end of the
  employment (`LeaveAccount.insurer_ferie`). The engine never derives them:
  without them the run has a `missing_fact` notice and withholds nothing.

A top-up on the net pay grosses the insurer share up by the worker's INPS
rate. A month whose employed days are all indemnified (after the injury
day) has no INPS minimum base: the days are credited with figurative
contributions. A month partly indemnified has an undetermined minimum when
its base is below the bound, as for any other absence.

A CCNL states how long the maternity top-up lasts in one of three ways:
`integration_days`, `integration_months` (months of the calendar from the
first day of the leave) or `integration_whole_leave`, when the clause covers
the compulsory leave with no length of its own. With the last one the top-up
follows the dates of the event, so a late birth is topped up to its end. The
run cannot tell why a leave is longer: an extension ordered under
D.Lgs. 151/2001 art. 17 is topped up too when the event includes it.

The bundle holds the CCNL treatment of turismo Federalberghi (art. 179:
100% of the net pay for five months; art. 172: INAIL advanced to permanent
workers only) and chimica Federchimica (art. 41: 100% of the gross pay for
five months; art. 40 C: waiting period in full, INAIL advanced and topped
up to the net pay). Elsewhere the run pays the statutory amounts and is
`provisional` with the issue `insured_absence_ccnl_not_modelled`; without a
CCNL daily quota it posts nothing and is `incomplete`
(`insured_absence_without_daily_quota`). The pay of the month before is the
monthly pay of the run: its variable pay is not known.

### Notice of termination

Art. 2118 c.c. leaves the notice of an open-ended employment to the
collective agreement. A CCNL states it in `work_rules.notice`: bands by
level, cause (`dismissal`, `resignation`) and the longest service in months
each covers, with the months and days of notice and the indemnity owed in
its place, in monthly pays. The notice runs from the day after the act is
received (or, where the CCNL says so, from the next 1st or 16th of a month,
`starts: first_or_sixteenth`, or the next 1st or 15th, `first_or_fifteenth`; with `first_or_sixteenth_with_gap` it runs from the day after the act and the days up to the next 1st or 16th add to the band, and to the indemnity, as ANIEM art. 71 says; with `fifteenth_or_month_end_with_gap` the band runs from the 15th or the month's last day on or after the start, the days before it added, as Energia e petrolio art. 50 says of a dismissal) and ends as art. 1187 c.c. reads art. 2963 c.c.: on the day of
the last month corresponding to the day of receipt (one month on an act of
28 February ends on 28 March; of 31 January, on 28 February), then the
days of the band. A start a renewal introduced applies from `starts_from`:
an act received earlier starts the day after (RSA AIOP art. 66, from 11
December 2026).

The service is measured to the day on the day the act is received: a
service of five years and ten days is beyond a band "up to 5 years"
("oltre i cinque anni"). A band with `completed_months` counts completed
months only, a part of a month dropped, for the ladders that grow by
completed years (BCC art. 84, ANIA art. 69, the two ARAN dirigenza sanitaria
texts).

A band in working days (`working_days`, Acconciatura art. 38: "20 giorni
lavorativi") ends on the day that completes them, Sundays and national
holidays excluded (Saturdays too on a five-day week). Its indemnity is the
working days over those of a month, 26 on a six-day week and 22 on a
five-day one: the same act pays the same amount whatever the weekday it
arrives on. A notice partly worked pays the working days left over the
working days of the notice, in the same unit: on ten working days of a
five-day week from 11 March 2026, leaving on Friday 13 or on Sunday 15 leaves
the same seven (16 to 24 March) and pays 7/10 of the indemnity. A documented
absence that suspends the notice moves its end by the working days it takes.

The absences that suspend a notice are the CCNL's `suspended_by`: `sickness`
(the documented sickness episodes), `injury` (the work injuries), `ferie`
(the ferie taken) and `unpaid` (the `AbsenceEvent`s of the run: Confimi art.
68, "le giornate di mancata prestazione"), for the
causes in `suspended_on` (both by default). AGIDAE art. 87 c. 2 names
sickness alone, so a work injury does not move its notice; a clause "nel caso
di licenziamento" leaves a resignation notice alone.

A CCNL may lengthen a resignation notice after the training the employer
gave (`training_extensions`; CED art. 194: by level, the hours of training in
the 36 months before the resignation, up to 16 or beyond, and the service).
The hours are `EmploymentPeriod.training_hours` (0 for none, or when the
employer waives the longer notice); without them a resignation at a level
the training lengthens raises `notice_training_unknown`. An extension may name
the categories it is for (Tessile PMI art. 12: at the second level the
impiegati alone).

A band may be for some contractual weekly hours (`weekly_hours_from`,
`weekly_hours_below`; Lavoro domestico art. 40: 15 and 30 days from 25
weekly hours, 8 and 15 below them): it applies to the worker whose
`Employment.weekly_hours` fall within them, and without the hours the run
raises `notice_weekly_hours_unknown`.

A band may be for the acts received within some days (`acts_from`,
`acts_until`, both inclusive; Pulizia artigianato art. 50: the operai days
of the 2025 renewal apply to acts from 1 February 2026, the earlier ones
before): a renewal that changes the notice from a date keeps both ladders.

A clause may count the Saturday of a short week as a working day
(`saturday_counts` on the band; Cineaudiovisivo art. 2: "il sabato [...] non
lavorati saranno considerati giorni lavorativi"): the days run Monday to
Saturday and are paid in twenty-sixths on every week. A band may state on its
own whether its indemnity is in the TFR base (`tfr_base` on the band, before
the one of the CCNL; Metalmeccanico artigianato art. 67: the impiegati alone).

At the end of an apprenticeship the notice starts from the day after the
training: with `apprentice_end_days` where the CCNL names the days, or with
the band of the level where it sends to the ordinary terms
(`apprentice_end_by_level`; ANCE annex on the apprenticeship). A worker on a
fixed term who may resign early (`fixed_term_resignation`) owes no day past
the agreed term where the clause says so (`within_term`; Alimentari PMI art.
58): without `FixedTerm.term_ends_on` the run raises `notice_term_unknown`.

| CCNL | Bands | Source |
|---|---|---|
| Metalmeccanico Federmeccanica | B2, B3, A1: 2, 3, 4 months; C2, C3, B1: 1 month 15 days, 2 months, 2 months 15 days; D1, D2, C1: 10 days, 20 days, 1 month; up to 5, 10, over 10 years of service; the same for dismissal and resignation | CCNL 5 February 2021, Sez. Quarta, Tit. VIII, Art. 1 |
| Terziario Confcommercio | dismissal (art. 247) Q and I: 60, 90, 120 days; II and III: 30, 45, 60; IV and V: 20, 30, 45; VI and VII: 15, 20, 20; resignation (art. 254) Q and I: 45, 60, 90; II and III: 20, 30, 45; IV and V: 15, 20, 30; VI and VII: 10, 15, 15; calendar days from the next 1st or 16th; the indemnity is the pay of those days with the ratei of the 13th and 14th (art. 248), out of the TFR base (art. 249) | CCNL Terziario 30 July 2019, artt. 247-249, 254 |
| Metalmeccanico Confapi | 9, 8, 7: 2, 3, 4 months; 6, 5, 4: 1 month 15 days, 2 months, 2 months 15 days; 3, 2: 10, 20, 30 days; 1: 7, 15, 20 days; the indemnity in the monthly pays of its table (0.33, 0.67, 1; 0.24, 0.5, 0.67 for the days); up to 5, 10, over 10 years of service; the same for dismissal and resignation | CCNL 3 July 2017, Art. 75 |
| Terziario Confesercenti | the tables, start and indemnity of Terziario Confcommercio on the levels Q, I to VII | CCNL Terziario Confesercenti 12 December 2019, artt. 247-249, 254 |
| Cooperative sociali | A1, A2, B, C1: 15, 30 days; C2: 30, 45; C3, D1 to E1: 45, 60; E2, F1, F2 and their quadri: 90, 120; up to 3, over 3 years of service; the same for dismissal and resignation | CCNL Cooperative sociali 2023-2025, Art. 33 |
| Turismo Federalberghi | A and B: 4, 5, 6 months; 1: 2, 3, 4 months; 2 and 3: 1 month, 45 days, 2 months; 4 and 5: 20, 30, 45 days; 6S, 6 and 7: 15, 20, 20 days; up to 5, 10, over 10 years of service; the same for dismissal and resignation; the indemnity is the normal pay of the notice (art. 188) | CCNL Turismo 20 February 2010, Art. 187 |
| Pubblici esercizi FIPE | the table of Turismo, A and B on the quadri Qa and Qb; the indemnity is the normal pay of the notice (art. 209) | CCNL Pubblici esercizi 8 February 2018, Art. 208 |

The table shows examples, not the list: 125 CCNLs state a notice, each on
its contract page. A CCNL that states none raises the `incomplete` rule
issue `notice_rule_missing` on a `NoticeIndemnityEvent`.

`NoticeIndemnityEvent(received_on)`, passed to the run of the month of the
last day of the employment, pays the indemnity of the notice not worked
when the employer owes it, by how the employment ends
(`EmploymentPeriod.ended_by` and `just_cause`; a `missing_fact` when
not stated): a dismissal without just cause
or a death (art. 2118 c.c.), a resignation for just cause (art. 2119 c. 1).
A dismissal for just cause and a mutual agreement owe none; a resignation
without just cause makes the worker owe the unworked days at the measure of
the indemnity, or at the monthly pay without the ratei of the extra months
where the clause names that pay alone (`worker_debt_without_ratei`; Farmacie
private art. 75): the employer states whether it withholds them
(`NoticeIndemnityEvent.withheld_from_worker`, else `notice_owed_by_worker`
names the fact), and the run then takes them off the net pay left after every
other line, the TFR settled included, without moving the INPS base, the
IRPEF taxable income or the TFR accrued (a provisional decision: no INPS or
Agenzia delle Entrate text rules on it); what the net does not cover is
reported (`notice_worker_debt_residual`); when the employer ended the notice of
the resignation early by its own choice
(`NoticeIndemnityEvent.ended_by_employer`), the worker owes nothing and the
employer owes the days left where the CCNL says so (`early_end_indemnity`;
Commercio art. 256), else the run raises `notice_early_end_rule_missing`; a
resignation's resignation band needs the
same facts as a dismissal (a CCNL notice, the service, the role when a band
of the level is for roles), else the issue of the missing fact and no debt
stated. Where the CCNL makes the worker who leaves a fixed-term contract
early, or is dismissed for his own fault, owe the pay left to the term
(`fixed_term_end.worker_owes`; Turismo arts. 211 and 262 cc. 2-3), the same
statement decides whether the run withholds it; a dismissal for just cause
makes that debt only with `EmploymentPeriod.disciplinary_dismissal=True`. A level whose every band is for some categories (Tabacco art. 39:
level 3B holds impiegati and operai), those of a role the worker does not
hold left out (Vetro art. 73: the qualifica speciale), needs the category
(`Employment.category`); without it the run raises
`notice_category_unknown`. A band in working days on an unstated week
(`Employment.full_time_week_days`) counts six days and adds
`notice_week_days_assumed` to every outcome, `notice_worked` included. The band is that of the service on the
day of the act; the indemnity is its monthly pays on the monthly pay of
art. 2121 c.c., times the share of the notice not worked, counted in the
unit of the band (calendar days, or working days for a band in working
days), with the decision `notice_indemnity_due` (inputs `notice_days`,
`unworked_days`, `indemnity_months`, `monthly_pay`); a notice worked to its
end gives `notice_worked` and no item. It is in the INPS base
(art. 12 c. 4 lett. b L. 153/1969: "fatta salva l'imponibilità
dell'indennità sostitutiva del preavviso") and out of the TFR base unless
the CCNL puts it in (`tfr_base`): "L'indennità di mancato preavviso non
rientra nella base di computo del T.f.r." (Cass. 19 January 2023 n. 1581,
after Cass. 21216/2009 and 17248/2015). The monthly pay counts the ratei of
the extra months, as art. 2121 c.c. includes every continuing element: each
element of the monthly pay times the payments a year that pay it, over
twelve. An allowance paid twelve times a year adds no rateo, an EDR paid in
the 13th and not in the 14th adds one, and the seniority none for an extra
month it does not enter. It is taxed apart (art. 17 c. 1 lett. a
TUIR), net of its employee INPS, at the rate of the TFR settlement of the
run (art. 19 c. 2); its INPS is no deduction of the ordinary taxable. That
INPS is the share of the employee INPS of the run in proportion to the
indemnity, not a second computation: an indemnity that is all the pay of the
run takes the whole of it, and the ordinary taxable is zero.
Without a TFR settlement taxed in the run, nothing is withheld on it and the
run raises `notice_indemnity_tax_rate_unknown`. An employer that is not a
withholding agent (a household, for the domestic CCNLs) withholds nothing on
it: the decision is `not_withholding_agent` and no rate is asked.

A CCNL may count, for the notice alone, a conventional seniority of the
worker's titles (`NoticeRules.conventional_seniority_max_months`; Commercio,
Allegato 6: war disabled, decorated, years of campaign, together at most 36
months). The caller states the months of the titles proved
(`NoticeIndemnityEvent.conventional_seniority_months`): they lengthen the
service in the band of the notice the employer owes, not of a resignation. A
CCNL without the clause refuses them.

### Interest on a TFR paid late

A CCNL may owe an interest on the TFR paid past a term from the end of the
employment (`WorkRules.late_tfr_interest`; Commercio art. 255: 45 days, the
official rate plus two points, for a delay that is not of the worker). When the
payment date of the run is past it, `TerminationTFREvent.official_rate` posts the
interest on the TFR paid from the day after the term, on a year of 365 days, taxed
at the rate of the TFR; without the rate the run has the notice
`tfr_late_interest_rate_unstated`, which does not block.

### NASpI contribution on the end of the employment

The run that closes an open-ended employment or an apprenticeship (the
regular run of the month of `EmploymentPeriod.ended_on`, or a termination
run) posts the contribution of L. 92/2012 art. 2 cc. 31-32 as an employer
contribution (`naspi_dismissal`): 41% of the monthly NASpI maximum of the
year of the last day (1584.70 EUR in 2026, INPS circ. 4/2026) for each
twelve months of service in the last three years. A month of at least 15
calendar days counts whole, and the yearly amount is divided by 12 and
multiplied by the months, the cent cut off (INPS circ. 44/2013 par. 2 and
note 6): 1949.19 EUR for 36 months in 2026. It is owed on a dismissal and
on a resignation for just cause; a resignation without just cause, a mutual
agreement, a death and the end of a fixed-term contract owe none (circ.
44/2013 par. 1). A domestic employment never owes it (INPS circ. 25/2013 p.
3: "non sia applicabile al rapporto di lavoro domestico"); the household
funds the NASpI within its hourly contributions. An unstated `ended_by`, or `just_cause` of a resignation,
is a `missing_fact`; a year without a maximum in the bundle raises
`naspi_dismissal_rule_missing`. A run of the same employment that closed it
before keeps the contribution. The cases the request cannot state (the
maternity protection, the conciliation, the collective dismissal of c. 35,
the exclusions of c. 34) are the limitation `naspi_dismissal_exceptions`,
on the employer cost only.

### INAIL premium

A run whose employer states `EmployerProfile.inail_rate`, the rate INAIL
applies to its position per mille (art. 29 DPR 1124/1965, the INAIL basi di
calcolo of the year), accrues the premium on the INPS contribution base of
the run, the same base for both (art. 12 L. 153/1969 as D.Lgs. 314/1997
art. 6 rewrote it): `base × rate / 1000`, to the cent, an employer
contribution (`inail`). The yearly self-assessment settles the premium on
the pay of the year, the sum of the months. Where the sector sets one rate
by law for a category (the operai agricoli), that rate applies when the
employer states none. The three cases:

| `EmployerProfile.inail_rate` | Premium | Assurance |
|---|---|---|
| A rate per mille, or `None` with a sector rate for the category | `base × rate / 1000`, in the employer cost | `inail_premium_accrued` decision |
| `InailCoverage.NOT_APPLICABLE`: no premium is owed on the worker (outside the compulsory insurance, or settled outside the payroll); it prevails over a sector rate | None | `inail_not_applicable` decision; the employer cost is complete |
| `None` without a sector rate | None | `inail_rate_unknown` issue and a `missing_fact` `inail_rate` blocker on the employer cost only: `is_employer_cost_complete` and `is_payable` are false, `is_net_pay_payable` is not affected |

The INAIL minimum daily pay, the special premiums and the employer's
own reductions (OT23) are not modelled: they are in the applied rate or
outside the ordinary position.

### Unpaid absences and the pay of the month

A daily quota divides the month by a fixed number (22, 25, 26, 30, or
hours), and the calendar rarely agrees with it. The engine reads all the
unpaid absences of the run together, those without `hourly_rate`:

- **No work and no pay in the whole month.** Absences with
  `no_pay_due=True` that together cover every payable day of the employed
  month deduct the whole pay of the month: no divisor is needed, so the rule
  also holds for a part-time worker and for a CCNL without a verified daily
  quota.
  For a worker hired or leaving in the month it is the pay of the days
  employed. It includes the elements no daily quota counts
  (`absence_relevant` false, the Logistica EDR of 2021), which one day worked
  keeps whole; so does a holiday of the month paid by itself, on a Sunday or
  a day off. An element a clause owes all the same (`owed_without_pay`, the
  Assaeroporti EDR) stays. A territorial element that has lost its days by
  its own divisor loses only the rest. An absence the employer
  pays in part (`AbsenceRules.reasons`) never counts. The decision is
  `whole_month_without_pay`. The payable days are those the divisor counts:
  an absence from Monday 2 to 28 February 2026 leaves out a Sunday, on which
  nothing is due, and is a whole month. A Saturday counts with 26 and with a
  stated week of six days (`Employment.full_time_week_days`), every calendar
  day with 30, and a holiday on a weekday always. Without a verified divisor
  the days are the Mondays to Saturdays, so an absence of August 2026 starts on
  Saturday 1 also when that Saturday is not worked. Work on a day left out, or the pay of
  a holiday on a Sunday or a free Saturday, is paid by itself. The board and
  lodging in kind of a domestic worker leaves the TFR base whole.
- **In a month almost empty the days worked are paid their quota.** An
  absence up to half of the payable days deducts one quota a day. Past half
  the absences deduct at most the pay less one quota for each payable day not
  covered, and never less than half of the month deducts. Logistica, 3rd
  Super, July 2026, 23 Mondays to Fridays, 2,124.32 a month at 1/22: 22 days of
  absence deduct 2,027.76, not 2,124.32. A CCNL that deducts by the hour has
  only the pay as a limit.
- **A clause of one quota for each day of absence comes first**
  (`quota_per_absent_day`: Commercio, Turismo Federalberghi and its small
  hotels, Pubblici esercizi and Ristorazione collettiva, Terziario and Turismo
  Confesercenti). A month with a day worked, or one the employer owes (the day
  of an injury), keeps one quota: the clause prices a day of absence and leaves
  no work unpaid. Commercio, July 2026, 27 Mondays to Saturdays, 1,843.66 a
  month: 17 days of absence deduct 17/26, 1,205.47, and
  26 days 1,772.75, one quota of 70.91 being left. The other reading deducts
  26/26 and pays nothing for the day worked.
- **`working_days` are the days the divisor counts.** With 26 they are the
  Mondays to Saturdays, a holiday on a weekday included: a whole week is six
  days also for a worker on five. A week stated as five days is deducted as
  stated, with the non-blocking notice `absence_week_of_five_twenty_sixths`,
  once per run, which gives both amounts and their difference. Five is right
  when the Saturday was worked or paid; otherwise end the absence on the
  Saturday and state six. A payroll that withholds the hours states their rate
  (`hourly_rate`).
- **The divisor can depend on the section of the employer.** In the CCNL
  Logistica a day is 1/22 of the month (art. 61 c. 3) and 1/26 for the firms of
  Sezione seconda (art. 73 c. 5). When the run needs it and
  `EmployerProfile.legacy_section_applicable` is not stated, the run divides by
  22 and is `incomplete` with the missing fact. A month without pay in both
  sections does not ask it.

The second rule is the reading of the engine, modelled on one signed text
(Attività minerarie operai art. 9 c. 5, the days of presence paid when they do
not reach half of the month). Turismo art. 150 c. 2 states the opposite: the
twenty-sixth holds "ivi compresi i casi di trattenuta per assenze non
retribuite". So does Commercio: art. 214 applies the divisor "in tutti i casi",
with "l'equivalenza di trattamento sia per le trattenute sia per il pagamento",
and art. 239 deducts "tante quote giornaliere [...] quante sono le giornate di
assenza" for the unjustified ones, extended here to the others. The week of six
days is stated by Commercio art. 162 and FIPE art. 134 for the ferie: on
absences the texts are silent, so the engine only gives the notice.

Limits:

- in a month with fewer payable days than the divisor the days worked are
  paid more than their quota. February 2026 has 24 Mondays to Saturdays: 23
  days of absence leave 3/26 for the one day worked, 24 leave nothing;
- a CCNL that deducts by the hour can leave a worked day unpaid in a month
  with more hours than its divisor (184 against 173); so can a part-time
  worker deducted by the hour;
- with a week of six days at 1/22 (Logistica, travelling staff), in a month of
  24 payable days or more and between half and about two thirds of it, the
  days worked are paid a little less than one quota each: in July 2026 14 days
  of absence of 27 leave nine quotas for 13 days worked. They are never paid
  less than the quotas alone would leave (eight);
- the pay of a holiday on a Sunday or a free Saturday stays in a month without
  pay: Logistica, 3rd Super, August 2026, 96.56 for Saturday 15 (art. 60),
  beside the 10.00 of the EDR of 2021. In which absences that holiday is due is
  a rule of its own (L. 260/1949, L. 90/1954 and the lists of the CCNLs) that
  the engine does not apply here;
- the allowances no daily quota counts (the Logistica EDR of 2021, 10.00) stay
  in a month shared with a sickness or another suspension, as in a month wholly
  in one parental leave: only absences without pay on every day lose them;
- a sickness and the suspensions the employer pays (maternity, paternity,
  injury, recall) keep their own quotas, because their top-up is of the same
  quota: when those alone deduct more than the pay, the run is refused.

The same rules hold beside a sickness or another suspension. Its days deduct
first, at their quota; the leaves the employer does not pay (parental and
extraordinary) come next, the unpaid absences last, whatever the order of the
events. Together they never deduct more than the pay less one quota for each
day paid, and when the leaves cover every payable day, those without employer
pay take the rest: the pay of the month ends at 0, the INPS and employer
amounts of the suspension apart. Commercio, July 2026, 1,843.66 a month: a
parental leave from 1 to 15 deducts 13/26, 921.83, and an absence from 16 to 31
the other 921.83, not 14/26. Logistica, the 31st worked: the leave deducts
11/22, 1,062.16, the absence 965.60, and one quota of 96.56 is left. In February 2026, 24 working days, two such leaves
deduct 850.93 and 992.73. The decision of the absence that takes the rest is
`rest_of_month_without_pay`. A strike does not take the rest: beside a
sickness the pay left in a month nobody worked is the issue
`sickness_month_quota_mismatch`. A day held by one of these leaves and by another
absence is refused, the hours and the day of an injury apart.

### Absences are bounded by the pay of the run

Unpaid absences that deduct more than the monthly pay of the run raise
`InvalidInputError` before any amount is computed: check the hours and the
hourly rate. The amounts the engine derives for unpaid absences are already
[within the pay](#unpaid-absences-and-the-pay-of-the-month). The sick days of `SicknessEpisode` are capped at the monthly
pay by construction ([Sickness](work-rules.md#sickness)). An `AbsenceEvent` on a day of
an episode raises `InvalidInputError`; on another day of the month one with
the caller's rate, or in a CCNL that divides the month of a sickness by a quota
of its own, does not count the days as the sickness does, with
the `provisional` issue `sickness_with_unpaid_absence`, and when the two
exceed the pay the run raises `OutOfScopeError` with reason
`sickness_with_unpaid_absence`. Absences below the pay can still leave less than the IRPEF and
surtax due on the run (the withholding follows the projected annual income).
The taxes are then withheld up to the pay left and the rest is carried to
the next runs of the tax year
([Fiscal](fiscal.md#pay-that-does-not-cover-the-tax)). A run whose other
deductions (INPS, substitute tax, recovery installments) exceed the pay
left still raises `OutOfScopeError` with reason `withholding_shortfall`.

### Fringe benefits

For tax years 2025 to 2027 goods and services granted to the worker are
exempt from IRPEF and INPS up to 1,000 EUR in the year, or 2,000 EUR when the
worker has children "che si trovano nelle condizioni previste dall'articolo
12, comma 2" TUIR and declares them to the employer with their tax codes
(L. 207/2024 art. 1 cc. 390-391, derogating TUIR art. 51 c. 3). The engine
derives the condition from `PeriodFacts.family_composition`: declare every
child, a minor too, as a `Dependent` once the worker has made the
declaration. A child counts when its dependency interval touches the tax
year and its `own_income` is within the limit of art. 12 c. 2 (2,840.51
EUR, 4,000 EUR for a child who turns at most 24 in the year); the age band
and the residency condition of the art. 12 deduction do not apply. When the
condition is unknown (no family composition, or a child's `own_income` left
`None` and no other child within the limit) the 1,000 EUR threshold is
applied and, if the 2,000 EUR one would tax another amount, the decision is
`provisional` with an `incomplete` issue `fringe_threshold_undetermined`
(`fact="own_income"` when a composition is given), so the run is not
payable.

The threshold is all or nothing (AdE circ. 4/E of 16 May 2025, par. 2.7): an
amount equal to the threshold is still exempt, but once the year total
exceeds it the whole amount of the year is taxable, not only the excess. The
year total comes from `opening_state.cash.fringe`, so chain the closing state
of each run into the next. The benefit that crosses the threshold makes the
earlier exempt amounts of the year taxable in its run. For example, 600 EUR
in February is exempt; another 600 EUR in March brings the year to 1,200 EUR
and makes 1,200 EUR taxable in March; a further 300 EUR in April is taxable
on its own.

Each `FringeEvent` reports:

- on its `FringeBenefitItem`: `threshold_annual`, `ytd_total` (year total
  including the benefit) and `taxable_amount` (which can exceed `amount` on
  the crossing benefit);
- a `fringe_benefit` decision in `result.decisions`, with reason
  `within_threshold`, `above_threshold` or `above_threshold_retroactive`,
  the threshold and the children condition, the year totals, the
  `retroactive_amount` and the taxable amount as `amount`.

### Substitute-tax regimes

The prior-year employment income and the written waivers that decide
eligibility for the substitute-tax regimes are declared once, in
`PriorYearTaxFacts` on the input, not on each event. The sector is declared on
`Employment` and the employer activity on `EmployerProfile`. An unknown fact
means ordinary taxation; for night, holiday and shift supplements and for
renewal increments the result is then provisional. A renewal increment
(`BonusEvent` with `kind="contract_renewal"`) carries the signing date of its
renewal in `agreement_signed_on`. See
[Substitute tax regimes](substitute-tax-regimes.md).

### Renewal arrears

Art. 17 c. 1 lett. b TUIR taxes separately the "emolumenti arretrati per
prestazioni di lavoro dipendente riferibili ad anni precedenti" received
by effect of a collective agreement; art. 21 c. 1 sets the rate on half
the income of the two years before the year of receipt. The caller may
state it as `separate_tax_rate`; otherwise the engine computes it from
`PriorYearTaxFacts.net_income_biennio` (the reddito complessivo netto of the
two years): the average rate of the brackets of the tax year on half their
sum, half the other year when one has no income, the first bracket when
neither has (c. 3). The tax is reduced by the deductions of art. 21 c. 4
the worker declares not used in the years of the arrears
(`ArrearsEvent.unused_deductions`; for the una tantum the engine pays,
`PriorYearTaxFacts.arrears_unused_deductions`): unstated, the tax is not
reduced and the run carries `arrears_unused_deductions_unknown`, a
`missing_fact unused_deductions` blocker. Without
either, the separate tax is not computed: an `arrears_separate_rate_unknown`
issue and a `missing_fact net_income_biennio` blocker.
`reference_period` is compared with the tax year of the run (a December
paid by 12 January belongs to its year):

| `reference_period` | Taxation | `contract_renewal_arrears` decision |
|---|---|---|
| An earlier tax year | Separate, `(amount - INPS) x rate` on `separate_tax` (code 1002) | `separate_taxation`, final |
| The tax year of the run | Ordinary IRPEF with the run; the rate is not used | `ordinary_taxation`, final |
| `None` | Separate, as a simulation, with an `arrears_reference_period_unknown` issue and a `missing_fact reference_period` blocker | `reference_period_unknown`, incomplete |
| A later year | `InvalidInputError` | |

The arrears enter the INPS base of the run in every case, and their employee
contributions follow them. Those of the arrears taxed separately reduce the
separate taxable and not the ordinary one: art. 51 c. 2 lett. a TUIR leaves
the contributions paid by law out of the income, and the Certificazione Unica
states the arrears "al netto dei contributi previdenziali e assistenziali a
carico del dipendente" (AdE, [istruzioni CU 2026](https://www.agenziaentrate.gov.it/portale/documents/20143/9602395/CU_istr_2026_agg+24+02.pdf/4184818b-05a3-acce-5956-70811c7d2233),
punti 511-516, p. 43). Their part is that of the arrears in the INPS base of
the run, so the additional 1%, the IVS ceiling and a base raised to the
minimum are shared with the other pay. The decision records it as
`employee_inps`, with the `taxable`. An employer that is not a withholding
agent withholds none (`not_withholding_agent`) and is not asked for the rate.

---

## Reading the result

Each event produces pay items and ledger entries on the period result. A
condition that lowers the reliability of the result (for example an unknown
prior-year income) is reported in `result.issues` and blocks
`result.is_payable`. See [Assurance and payability](../api/results.md#assurance-and-payability).
