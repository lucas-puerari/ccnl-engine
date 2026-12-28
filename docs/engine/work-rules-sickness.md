# Sickness: INPS base and episodes

Use these rules to inspect the daily INPS sickness base. For example, the previous month's pay determines RMGG.

The daily pay the INPS share is computed on, how a tier counts its months
and how a CCNL counts several episodes together. The events, the bands and
the top-up are in [Work rules](work-rules.md#sickness).

## Days and weekly rest

The payable days of a sickness, and of every absence the daily quota deducts,
are those of a week that ends with the weekly rest of the worker
(`Employment.weekly_rest_day`, Sunday unless stated). For a worker who rests on
another day that day is left out and the Sunday counts: a holiday on it takes
the holiday clause of the sickness or of the injury, unless the holiday quota
already pays it on its own.

## INPS daily base

RMGG (*retribuzione media globale giornaliera*) is the daily pay base used
for the INPS sickness indemnity. INPS pays its share on the RMGG of
the month immediately before the illness (INPS circ. 134368 A.G.O. 14 of 28
January 1981, point 11; circ. 55 of 4 April 2024, Allegato 1), on the days
it pays (points 7.2.1 and 7.2.2, read on the reproduction of proia.it: INPS
publishes the circular without the annex that holds them): an operaio the
weekdays, the Saturday of a short week included, not the Sundays and the
national holidays; an impiegato, and a lavoratore dello spettacolo, every day
but the holidays falling on a Sunday. The points name the Sunday and no other
rest, so these days are the same for a worker who rests on another day; without
a stated base the INPS share follows the payable days of the CCNL instead.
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

## Months of a tier

A tier counts months of 30 days. With `calendar_months` the months of one
unbroken sickness are those of the calendar from its first day (Aziende
termali art. 44: "fino a sei mesi", 181 to 184 days); the days of a relapse
and of the sickness it continues still add up to months of 30 days.

## Sickness counted over several episodes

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

A band can count months of the calendar for one illness alone, its relapses
included: `full_pay_months` ends the full pay, `comporto_months` the comporto
(Commercio), or `treatment_months` the last step where the job is kept in days
(Logistica art. 63 A: 3 and 5 months of pay, 245 days of comporto). Another
illness in the window brings the days back.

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

Commercio (art. 190) keeps the job 180 days "in un anno solare": the 365 days
that end on the sick day (Cass. 5288/2023, point 29), not the year from 1
January. The sick days of the year before are asked only when they could,
with the known ones, pass the 180. A vertical part time counts its agreed
days over the same 365 (art. 89).

A fact the engine does not know raises a `provisional` issue, a blocker,
only when it could change a day the run pays:

| Issue | When | Settled by |
|---|---|---|
| `sickness_history_unknown` | days before the recorded history could pass a threshold | `OpeningBalances.sickness_known_from` (the hire date when the imported episodes are complete), or `Employment.employment_period` |
| `sickness_seniority_unknown` | the counts pass the days of the first band | `Employment.seniority` |
| `sickness_short_absence_exemption_unknown` | a short absence could be reduced | `SicknessEpisode.short_absence_exempt` |
| `sickness_fixed_term_prior_work_unknown` | a fixed-term episode without its days of work before it | `SicknessEpisode.prior_worked_days` |
| `sickness_seniority_band_changes` | the band changes within the days paid | not modelled |
| `sickness_hospital_stays_unknown` | a reduced day of a CCNL that pays long hospital stays in full (Federmeccanica: over 10 consecutive days, up to 61 days); a day past the comporto of a CCNL that leaves the stays out of it and pays them as the other days (Unionchimica) | `SicknessEpisode.hospital_stays` of every illness counted |
| `sickness_dependants_unknown` (a notice, it does not block) | INPS pays a day of a hospital stay | `SicknessEpisode.has_dependants` |
| `inps_seasonal_payer_unknown` (a notice, it does not block) | a seasonal contract of a CCNL whose clause was not read, or a contract not stated of a CCNL that leaves the payment to INPS | `FixedTerm.peak_period`, or not modelled |
| `sickness_hospital_stay_not_modelled` | a reduced day of a CCNL whose hospital rule is not in the bundle, unless its text is declared read without one (`no_hospital_clause`) | not modelled |
| `sickness_serious_illness_unknown` | a reduced day of a CCNL that treats a particularly serious illness apart (Logistica art. 63: 18 months in full, outside the comporto; Concia art. 60 B: comporto 2, 3, 4 months longer) | `SicknessEpisode.serious_illness` |
| `sickness_fixed_term_proportion` | a fixed-term contract (periods scaled to its length) of a CCNL whose clause is not in the bundle | not modelled |
| `sickness_contract_months_unknown` | a fixed-term contract of a CCNL that scales the days in direct proportion (Federmeccanica: up to 24 months, over 24), past the days of a contract of one month | `FixedTerm.planned_months` |

An import without `sickness_known_from` lists the sickness of its tax year
only, from 1 January; the engine's own chained state lists every sick day
of the employment.

## Piecework of the days away

Federmeccanica (pp. 156 and 160) and Confapi (pp. 133 and 138) top a sickness and
an injury up to what the worker "avrebbe percepito se avesse lavorato", and give a
maternity "l'intera retribuzione globale": for a worker paid by piecework both hold
the profit. `PeriodFacts.piecework_hourly_average` states it, the hourly average of
the quarter before (the window of the ferie), zero for none. Where the CCNL keeps the
piecework out of the TFR (Chimica affini PMI art. 63) the average is in the pay alone.

| Question | What the run does |
| --- | --- |
| Hours of a day away | those the worker would have worked: `WorkPattern.weekday_hours`, else the weekly hours over five days from Monday, or over the six of `full_time_week_days`; the day of rest is `weekly_rest_day` |
| Weekday holiday | counts for the hours of the day (L. 260/1949 art. 5: "sulla media oraria") |
| Month away | 173 hours, whatever its working days; in the ratio of a part-time worker |
| Part of a month | the hours of the days, never over 173 |
| Reduced band | the average has the rate of the band |
| Compulsory paternity, gender-violence leave paid by INPS | in the TFR base alone |
| Gender-violence leave the CCNL adds | as pay too: "retribuito", no base named, so on the ordinary pay |
| Past the comporto | in the TFR base with the fixed pay; read strictly, the contracts count the time "nei limiti" of the comporto alone |

Five days at 1.50 euro are 60.00. The other reading, days over 26 as the fixed pay,
gives 49.90. A pieceworker away without the average (role `cottimista`, or piecework in
the month) raises the notice `piecework_hourly_average_unknown`, which does not block.
A `PieceworkEvent` with the guarantee `"average"` states the same average for the ferie:
another value is refused, and so are hours dated on a day away, which would count twice.
Hours of the absence dated on another day cannot be told from ferie. The day of an
injury is a day worked: the hours lost in it, owed "l'intera retribuzione", are stated
with that event on its date. The run adds no
average to a marriage leave or a permit by itself: their hours are stated with that
event too.
