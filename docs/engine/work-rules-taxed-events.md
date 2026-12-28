# Events with their own tax

Use this guide to check event-specific taxation. For example, employee INPS attributable to arrears reduces the separately taxed arrears.

Fringe benefits, the pay a substitute tax takes out of the ordinary IRPEF,
the arrears of a renewal and the TFR paid in advance. The other events are in
[Absence and termination events](work-rules-events.md).

## Fringe benefits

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

## Substitute-tax regimes

The prior-year employment income and the written waivers that decide
eligibility for the substitute-tax regimes are declared once, in
`PriorYearTaxFacts` on the input, not on each event. The sector is declared on
`Employment` and the employer activity on `EmployerProfile`. An unknown fact
means ordinary taxation; for night, holiday and shift supplements and for
renewal increments the result is then provisional. A renewal increment
(`BonusEvent` with `kind="contract_renewal"`) carries the signing date of its
renewal in `agreement_signed_on`. See
[Substitute tax regimes](substitute-tax-regimes.md).

## Renewal arrears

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
punti 511-516, p. 43). The employee INPS contributions attributable to
arrears reduce separately taxed arrears, not ordinary taxable pay. The
calculation shares contributions across arrears and other pay in proportion
to their INPS bases, including any minimum-base adjustment, extra 1% IVS
and ceiling. The decision records it as
`employee_inps`, with the `taxable`. An employer that is not a withholding
agent withholds none (`not_withholding_agent`) and is not asked for the rate.

They enter the TFR base of the run too: art. 2120 c. 2 c.c. counts every sum
paid for the employment "a titolo non occasionale", unless the CCNL says
otherwise, and the arrears of a minimo are the pay of the months they refer to.
The quota is of the year the arrears are paid in. For the arrears of an item the
CCNL leaves out of the TFR (overtime, a travel allowance, an una tantum) state
`in_tfr_base=False`; a sum of both is two events. The una tantum the engine pays
itself stays out.

---

## TFR advance during the employment

A `TfrAdvanceEvent(event_date, amount)` pays an advance on the TFR with the
run. It is paid whole, outside the INPS and TFR bases, and "viene detratta, a
tutti gli effetti, dal trattamento di fine rapporto" (art. 2120 c. 9 c.c.):
`PeriodState.accrual.tfr_quotas` keeps it with its year
and its day (`TfrQuotaYtd.advances`), and the settlement of that year takes it
off. From the next year on the caller states the fund net of it
(`TfrFundBalance.amount`), so it is not taken twice.

The TFR accrued is the fund of the year before, plus the quotas of the year,
the run's own included, less the advances of the year; the revaluation of the
year is left out.

The fund held the sum until its payment, so an advance is revalued up to its
payment, at the rate of an employment ended that day (a fraction of
15 days or more counts as a month), and not after. The `tfr_revaluation`
decision gives `advances_of_year`, `fund_left` and `revaluation_of_advances`.
Two advances stop each at its own month. An advance beyond the fund takes the
quotas of the year, which are not revalued.

| Case | Result |
|---|---|
| Within the clause of the CCNL (`work_rules.tfr_advance`) | paid, `tfr_advance_paid` |
| Above the share of the CCNL, or a second one in the year | paid, with a `tfr_advance_above_share` or `tfr_advance_second_of_year` notice that does not block: the clause bounds what the worker may demand |
| Above the TFR accrued, or after the December run that revalued the fund | `InvalidInputError` |
| Unknown fund, quotas or employment period | paid as stated, not checked, with a blocker |
| Advances paid unchecked above the TFR of the whole employment | the settlement is not computed (`advances_above_tfr`) |
| Its tax not computed: unknown revaluations or earlier advances, hire before 2001, a year without rules (from 2027) | paid, no tax withheld, with a `tfr_advance_tax_...` blocker |

An employer that withholds tax taxes the advance apart (art. 19 c. 4 TUIR,
decision `tfr_advance_taxed`, `separate_tax` account): the average rate on the
TFR accrued up to the month of the run, with the advances paid before and without
the revaluations already taxed, times all the advances paid, less the tax
withheld on the earlier ones. The advance is taxed without the share of
revaluations it holds and with no deduction (Agenzia delle Entrate circ. 29/E of
20 March 2001, par. 1.1.4-1.1.5). `TfrAdvancePaid.taxable` and `tax` keep both for
the settlement, whose conguaglio takes the tax back.

Without an `amount` the event pays the quota the run accrues, where the CCNL has
the TFR of a seasonal fixed term paid with the month (`work_rules.monthly_tfr`:
operai agricoli, art. 58 and Allegato 14). Another contract or CCNL is an
`InvalidInputError`; a fixed term not stated seasonal has a
`tfr_monthly_seasonal_only` notice. The quota enters no INPS base and does not go
to the Fondo di Tesoreria (INPS message 1493 of 5 May 2026, par. 2.2).

## Days of CISOA of a farm worker

`WeatherStopEvent`, CCNL rule `farm_stop` (Operai agricoli art. 64): each day
takes a 26th off the month, the employer advances 80% of the daily pay with the
twelfths of the extra months, less 5.84%, without a ceiling (L. 457/1972, D.Lgs.
148/2015 art. 18 c. 2), and adds 10% of the contractual wage, increments included, in the INPS base.
Whole days, 90 a year: `days_in_year` unstated is a `missing_fact` when they could
be passed. `other_cause` is a stop not of the weather. For the weather from July
to December 2026 INPS pays it, fixed-term workers and half days too (INPS msg.
2418/2026): the 10% alone is posted. INPS measures the 80% on the
pay of the month before (`daily_pay_before`, average daily pay without the
twelfths); unstated, the pay of the month of the run is used, with a `missing_fact`
`farm_stop_pay_before_unknown` in the month of a new table.

## Injury of a florovivaista

`injury_rules.february_wage` (operai florovivaisti art. 62): the top-up brings the
INAIL indemnity to the contractual daily wage of 1 February of the year, the minimo,
the provincial element and the increments of that day over 26;
`WorkInjuryEvent.contractual_wage_by_year` replaces it. With a provincial element
that starts later the wage of the month is used, with a `missing_fact`
`injury_reference_wage_unknown`.

A provincial contract may have a cassa extra legem pay the supplements of art. 62 to
the workers of its members: with `EmployerProfile.extra_legem_fund_member` true the
run posts neither the top-up of an injury nor the 25% of an illness. Unstated, the
employer pays them, as the article has it.

A fixed-term worker has the top-up from day 31 of the employment and for 45 days of
each calendar year (`injury_rules.fixed_term`). `top_up_days_in_year` states those
of earlier injuries of the year; unstated they count as none, with a `missing_fact`
`injury_top_up_days_unknown` when 45 could be passed. The clause asks thirty days
of work in a row: a top-up, or the 25% of an illness, paid less than five weeks after
the hire carries the notice `continuous_work_assumed`.

## TFR of the regular nights and holidays of a farm worker

Operai agricoli a tempo determinato, art. 58: 10% of the salario on the hours of
"lavoro non ordinario" that are not occasional, 8.63% on the others. The overtime
stated `non_occasional` has the 10%; the ordinary hours of a night or a holiday
stated `regular`, and the night of a shift unless stated occasional, are among the
hours worked and add the difference, 1.37%. The 0.50% of L. 297/1982 art. 3, taken
off the TFR of a permanent worker, is not taken off these rates, above the quota of the law.
