# Fiscal adjustments and contribution bases

Use this guide to state tax facts that change the conguaglio. For example, include an earlier employer's CU income in `other_employment_income` as well as `prior_employers`.

## Adjustments

### Settlement of the 730-4 statement

The employer settles the results of the worker's 730 tax return on the
payslips (DM 164/1999 art. 19; 730/2026 instructions for the withholding
agent): `Employment.tax_returns`, one `Form730Settlement` per statement with
the day it was received, its lines (`Form730Line`: the IRPEF balance, first
and second acconto, the regional surtax, the municipal balance and acconto;
positive to withhold, negative to refund) and the installments asked (1 to
6). The amounts are the statement's, not recomputed:

- the regular pay of the month after the receipt settles it first;
- a line of 12 EUR or less is neither withheld nor refunded;
- a refund is paid whole on that pay and compensated by the employer
  (`CREDITS`, codes 1631, 3796, 3797). The engine sees one worker, not the
  withholdings of every employee the employer may compensate with (art. 19
  c. 2): it pays the refund on the first pay;
- the balances and first acconti are withheld in the installments asked,
  ending in November, each after the first with 0.33% interest for each
  month of deferral (codes 4731, 4730, 3803, 3846, 3845; interest 1630,
  3790, 3795); the second acconto is withheld whole in November;
- what the pay left after every other line cannot cover moves to the next
  pay of the year with 0.4% monthly interest (art. 19 c. 1; instructions
  p. 173); what December still leaves is communicated to the worker
  (`form730_debt_unrecovered`, c. 5).

None of it is withholding on the pay of the run: it settles the tax return,
so it stays out of the IRPEF and surtax withheld of the year and of their
continuity checks. The installments still to settle are carried in
`EmploymentObligations.form730` (state schema 18). Each run that settles any
records a `fiscal_adjustment` decision with what it withheld, refunded and
carried.

### Earlier employments of the year at the conguaglio

At the request of the worker, who hands over the CU of the other payer,
the conguaglio takes in the employment income of the earlier relationships
of the year (art. 23 c. 4 DPR 600/1973):
`CurrentYearTaxFacts.prior_employers`, one `PriorEmployerIncome` per CU with
the days of the employment (`EmploymentSpell`), the taxable income, the
IRPEF withheld and the trattamento integrativo paid. The income must be
part of `other_employment_income`: the conguaglio moves it out of the
income beyond this employment and into the tax of this one, so the
reddito complessivo counts it once. The gross tax and the deductions are
measured on the total, the art. 13 days on the union of the spells (days
in two spells once), the IRPEF of the other payers counts as withheld and
joins the IRPEF withheld of the year, as the CU totals it, and the
trattamento integrativo they paid counts as paid. The regional and
municipal surtax of the year are determined on the total income, and the
regional surtax, municipal acconto and municipal saldo the other payers
withheld (CU punti 546-548) count as withheld. The run records the final
decision `additional_irpef_base` with the income as its amount. A later
payment that settles the year again takes the withholdings in once. The
somma esente they paid (CU punto 725) joins the year's account, so the
conguaglio recovers what is not due on the total income; the ulteriore
detrazione needs no input: the conguaglio measures it on the total income,
and what the earlier payers recognised is already in the IRPEF they
withheld.

For example, the CU income of 3,000 EUR appears in both fields. The
conguaglio moves it between accounts, not into the total twice:

```python
from datetime import date
from decimal import Decimal

from ccnl_engine.inputs import (
    CurrentYearTaxFacts, EmploymentSpell, IncomeEstimateQuality,
)
from ccnl_engine.irpef.prior.inputs import PriorEmployerIncome

zero = Decimal(0)
current_year = CurrentYearTaxFacts(
    tax_year=2026,
    other_employment_income=Decimal(3000),
    other_employment_inps_base=Decimal(3000),
    other_income=zero,
    main_dwelling_income=zero,
    exempt_regime_income=zero,
    estimated_on=date(2026, 12, 1),
    quality=IncomeEstimateQuality.CERTIFIED,
    prior_employers=(
        PriorEmployerIncome(
            spell=EmploymentSpell(date(2026, 1, 1), date(2026, 2, 28), False),
            taxable=Decimal(3000),
            irpef_withheld=Decimal(500),
            trattamento_paid=zero,
            regional_surtax_withheld=zero,
            municipal_advance_withheld=zero,
            municipal_surtax_withheld=zero,
            somma_esente_paid=zero,
        ),
    ),
)
```

### Art. 15 deductions at the conguaglio

The conguaglio deducts the art. 15 TUIR charges the employer withheld, or
paid under a collective or company agreement (art. 23 c. 3 DPR 600/1973):
`CurrentYearTaxFacts.art15_expenses`, one `Art15Expense` per charge
(`Art15Kind`). The deduction is 19% (the rate of the AdE 730/2026
instructions; the Normattiva page shows 22% at every date back to 2004
with no amending act):

- medical expenses (letter c) above the 129.11 EUR franchise, never reduced
  by income;
- premiums (letter f) up to 530 EUR against death or a permanent disability
  of at least 5%, 750 EUR with those that protect a person with a severe
  disability, 1291.14 EUR against non-self-sufficiency net of the former,
  whole up to 120,000 EUR of reddito complessivo and then reduced by
  (240,000 - reddito) / 120,000 (c. 3-bis).

Art. 16-ter caps the charges above 75,000 EUR of income, but it leaves out
the medical expenses and its smallest cap (4,000 EUR) is above the letter f)
maximum: it never binds here. The deduction joins the others in the net
IRPEF of the conguaglio (component and final decision `art15_deductions`);
the runs before it take none.

### Foreign tax credit at the conguaglio

Art. 23 c. 3 DPR 600/1973, last sentences (art. 33 c. 4 D.Lgs. 33/2025 from
2027): "Se alla formazione del reddito di lavoro dipendente concorrono somme
o valori prodotti all'estero le imposte ivi pagate a titolo definitivo sono
ammesse in detrazione fino a concorrenza dell'imposta relativa ai predetti
redditi prodotti all'estero. [...] Se concorrono redditi prodotti in più
Stati esteri la detrazione si applica separatamente per ciascuno Stato." The
withholding agent applies the credit of art. 165 TUIR itself, at the
conguaglio.

The input is `PriorYearTaxFacts.foreign_taxes`: one `ForeignTaxPaid(country,
income, tax)` per State, with the foreign-source employment income as it
entered the Italian taxable income of the year (the conventional pay when
art. 51 c. 8-bis TUIR applies) and the foreign tax paid "a titolo
definitivo", within the treaty rate. When the income entered the taxable
income only in part (the conventional pay), pass the tax already reduced
as art. 165 c. 10 TUIR requires (circ. AdE 9/E/2015 par. 5). Two entries
of one State are rejected.

On the conguaglio only (the last withholding slot or the last run of the
employment; the runs before it withhold on the art. 12 and 13 deductions
alone, art. 23 c. 2), per State:

    quota  = imposta lorda × min(1, income / taxable income)   (to the cent)
    credit = min(foreign tax, quota)

and the credits of all States together at most the imposta netta (art. 165
c. 1 TUIR; circ. AdE 9/E/2015 par. 3.1, LIMITE 1 and LIMITE 2). The quota
is on the imposta lorda as in the Redditi PF 2026 instructions (fascicolo
3, quadro CE, sezione I-A): the credit "spetta fino a concorrenza della
quota d'imposta lorda italiana corrispondente al rapporto tra il reddito
prodotto all'estero ed il reddito complessivo [...] e sempre comunque nel
limite dell'imposta netta italiana", with the ratio brought back to 1. The withholding agent
knows only the income it pays, so the reddito complessivo is the annual
taxable income of the conguaglio. The credit is a `foreign_tax_credit`
component of the tax computation, deducted from the net IRPEF of the year,
and a `foreign_tax_credit` decision (`credit_applied`, or
`limited_to_net_tax` when the imposta netta caps it) with the income, tax,
quota and credit of each State in its inputs.

Metalmeccanico C3 2026, 10,000 EUR earned in France and 500 EUR of French
tax: taxable income 25,779.81 EUR, imposta lorda 23% of it, quota
5,929.36 × 10,000 / 25,779.81 = 2,300.00 EUR, credit 500 EUR; the IRPEF of
the year is 2,751.23 − 500 = 2,251.23 EUR. With the whole income taxed in
France at 20,000 EUR the quota is the whole imposta lorda, the credit the
imposta netta: no IRPEF and no surtax is due, and the conguaglio refunds
what was withheld.

Foreign income taxed in Italy in an earlier year (art. 165 c. 7 TUIR, which
the art. 23 rule allows at the conguaglio "anche in precedenti periodi
d'imposta"): the entry states `earlier`, an `EarlierYearTax` with the year
and the tax of that year as its CU certifies it (imposta lorda, punto 361;
imposta netta, punto 375; reddito complessivo; the credit already used,
punto 376). Its quota is that year's imposta lorda times the foreign income
over that year's income, its credit at most the foreign tax and that year's
imposta netta less the credit already used; it is deducted from the tax of
the conguaglio with the others (circ. AdE 9/E/2015 par. 3.3). One State may
have one entry per year. Left to the tax return, as the norms give them to
it: the carry-over of the excess foreign tax (art. 165 c. 6) and a credit
above the imposta netta (art. 11 c. 4 TUIR).

## Employers that are not withholding agents

Everything above is done by the employer as *sostituto d'imposta*. A
household employer is not one (art. 23 c. 1 DPR 600/1973; art. 33 c. 1
D.Lgs. 33/2025 from 2027), so for the domestic CCNLs the engine withholds no
IRPEF or surcharge, runs no conguaglio, pays no trattamento integrativo, somma
esente or ulteriore detrazione and applies no substitute tax. Each of these
capabilities records a `not_withholding_agent` decision. See
[Domestic work](domestic-work.md#no-withholding-on-the-payslip).

## Family deductions (Art. 12 TUIR)

The deductions of art. 12 TUIR (text in force read on
[Normattiva](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1986-12-22;917~art12!vig=)
on 3 October 2026) are computed on the **reddito complessivo** of the year:
the employment income the run projects for the year plus the income of
`CurrentYearTaxFacts` (other employers, other income), less the income of the
main dwelling (c. 4-bis). Amounts and limits are data of
`family/<year>.json`, each block with its provenance:

| Dependent | Full-year amount, with R the reddito complessivo |
|---|---|
| Spouse (lett. a) | `800 − 110 × R/15,000` up to 15,000; 690 up to 40,000; `690 × (80,000 − R)/40,000` up to 80,000 |
| Spouse increase (lett. b) | +10 above 29,000 up to 29,200; +20 up to 34,700; +30 up to 35,000; +20 up to 35,100; +10 up to 35,200 |
| Child (lett. c) | `950 × (C − R)/C`, C = 95,000 + 15,000 for each entitled child after the first; from 21 to 29, from 30 only with a disability (art. 3 L. 104/1992) |
| Ascendant (lett. d) | `750 × (80,000 − R)/80,000`, only if living with the worker |

- **Truncation (c. 4).** Each ratio is taken to four decimals, the rest
  discarded, before it multiplies the amount; a ratio of zero or less, or
  of one (no income) for children and ascendants, gives no deduction.
- **Months (c. 3).** A deduction is due from the month its conditions start
  to the month they end, both included: `Dependent.dependent_from` and
  `dependent_until` date the dependency (marriage, separation,
  cohabitation), and a child counts from the month it turns 21 to the
  month it turns 30. The full-year amount is multiplied by the months over
  twelve and by `allocation_pct`, then rounded to the cent once.
- **Own income (c. 2).** 2,840.51, or 4,000 for a child who turns at most
  24 in the year (the whole year, as the Agenzia delle Entrate 730
  instructions read "non superiore a ventiquattro anni").
- **Sole parent (lett. c, last period).** With `FamilyComposition.sole_parent`
  the eldest entitled child takes the spouse deduction when it is higher.
- **Conditions are stated, never assumed.** The engine cannot verify the
  conditions of a dependant; the caller states them on `Dependent`, and a
  condition left `None` is unknown, not met:

  | Field | Read for | Rule |
  |---|---|---|
  | `own_income` | every dependant | c. 2: "Le detrazioni di cui al comma 1 spettano a condizione che le persone alle quali si riferiscono possiedano un reddito complessivo [...] non superiore a 2.840,51 euro" (4,000 for a child up to 24) |
  | `residency_eligibility` | every dependant | c. 2-bis: "Le detrazioni di cui al comma 1 non spettano ai contribuenti che non sono cittadini italiani o di uno Stato membro dell'Unione europea o di uno Stato aderente all'Accordo sullo Spazio economico europeo in relazione ai familiari residenti all'estero"; `True` when the worker is such a citizen or the dependant does not reside abroad |
  | `cohabiting` | ascendant | lett. d: "per ciascun ascendente che conviva con il contribuente" |
  | `allocation_pct` | child, ascendant | lett. c: "La detrazione è ripartita nella misura del 50 per cento tra i genitori non legalmente ed effettivamente separati ovvero, previo accordo tra gli stessi, spetta al genitore che possiede un reddito complessivo di ammontare più elevato", with the rules for separated parents and "In caso di coniuge fiscalmente a carico dell'altro, la detrazione compete a quest'ultimo per l'intero importo"; lett. d: "da ripartire pro quota tra coloro che hanno diritto alla detrazione". The share depends on facts the engine does not know (marriage, separation, agreement, the other parent's income), so no share is assumed. The spouse deduction of lett. a is not shared: only `None` or `100` is accepted for a spouse |

  A dependant that may qualify in some month (no stated condition excludes
  it, a child within its age band) with an unknown condition takes no
  deduction: the decision is `required_fact_missing` with
  `inputs["missing_facts"]`, and an `incomplete` issue
  `dependent_condition_unknown` per field (`fact` the field name) gives a
  `missing_fact` blocker. An unknown condition of a dependant that cannot
  qualify (a child under 21 all year, an ascendant stated not cohabiting)
  blocks nothing. The dependency interval has no default:
  `dependent_from=None` and `dependent_until=None` state an open end and
  must be passed.

The decision `family_deductions` records the income, the months of each
dependent and the amount per relationship. Its reason:

| Reason | Status | When |
|---|---|---|
| `deductions_applied` / `no_deduction_due` | `final` | The reddito complessivo is known; or no income is needed: no dependent gives right to a deduction in any month, or this employment alone takes every deduction past its phase-out (zero whatever the other income) |
| `no_dependant_declared` | `final` | `family_composition` is `None`: no dependant; notice `family_undeclared` |
| `no_other_income_declared` | `final` | A dependent gives right to a deduction and `current_year` is missing or of another tax year: the income beyond this employment is zero; notice `family_income_undeclared` |
| `required_fact_missing` | `provisional` | A declared dependant may qualify and leaves a condition unknown (see above): blocker `missing_fact`, the result is not payable |
| `estimated_income_at_conguaglio` | `provisional` | The conguaglio rests on a `current_year` of quality `estimated`: state `declared` or `certified` figures to settle the year |

A `TaxYearPlan.current_year` replaces the facts of its
competence years, so a December paid in January reads the facts of the year
it is paid in.

## What the worker did not declare

The employer counts dependants once the worker declares them (art. 23 c. 2 DPR
600/1973), other income once the worker asks for it (c. 2 and c. 4), and the pay of
other employers once shown (INPS circ. 48/2024). So a field left `None` is not a gap
in the calculation: the run takes none, stays payable and says so with a notice
(`CalculationIssue.blocks` is `False`). `engine.required_facts(request)` lists the
field with status `assumed`.

| Field left `None` | The run takes | Notice |
|---|---|---|
| `PeriodFacts.family_composition` | no dependant | `family_undeclared` |
| `PeriodInput.current_year` | no income beyond this employment | `family_income_undeclared`, `ulteriore_income_undeclared`, `somma_esente_income_undeclared`, each only where an amount depends on it |
| `InpsBaseYtd.other_employers` | no INPS base with other employers | `other_employment_inps_base_undeclared` |

Ask the worker when you see the notice: income declared late is recovered at the
conguaglio or in the tax return. A dependant declared without one of the conditions of
art. 12 TUIR still blocks the payment, because the declaration is incomplete.

## IVS ceiling

The *massimale IVS* caps the IVS contribution base (and the 1% addizionale)
of workers without contributions before 1 January 1996 and of those who
opted for the contributory system (L. 335/1995 art. 2 c. 18 and art. 1
c. 23). Its value is data of the INPS rules of the year with their provenance
(EUR 122,295 for 2026, INPS Circ. 6/2026). The engine derives the
eligibility from `Employment.contribution_history`
(`ContributionHistory`): the date of the first contribution credited to a
mandatory pension scheme and the contributory option. The history is the one
in force for the run: pre-1996 periods credited on request lift the
massimale only from the month after the request (L. 208/2015 art. 1 c. 280)
and the option from when it is exercised, so for earlier runs supply the
history as it stood then. The engine models no effective date of a change.

Every run whose INPS rules carry a massimale records an
`ivs_ceiling_eligibility` decision:

| Reason | When | Massimale |
|---|---|---|
| `first_enrolment_after_1995` | first contribution on or after 1 January 1996 | applied |
| `contributory_option` | the worker opted for the contributory system | applied |
| `enrolled_before_1996` | earlier contributions, no option | not applied |
| `ceiling_not_reached` | no history, and the YTD INPS base plus the run stays within the massimale: both branches give the same contributions | irrelevant |
| `required_fact_missing` | no history, and the run crosses the massimale | undetermined |

With `required_fact_missing` the decision is `provisional` and lists the
employee and employer contributions of both branches in its inputs; the
`inps_employee` and `inps_employer` decisions are `incomplete` with no
amount; an `ivs_ceiling_eligibility_unknown` issue names the fact
`contribution_history`, so the result has a `missing_fact` blocker and is not
payable. The breakdown, the ledger and the net carry the uncapped branch as
a simulation, never as a payable amount. The massimale runs across all the
employers of the year (INPS circ. 237/2016 par. 3.1): import the base of
the others as `InpsBaseYtd.other_employers` with
`engine.import_opening_balances`. The base and the massimale are those of
the competence year of the run: a December paid in January counts toward
the massimale of its own year (see
[INPS base by competence](payroll-state.md#inps-base-by-competence)).
Conditions that lower the reliability of a result are reported in
`result.issues`, never as free text.

## Additional 1% IVS

D.L. 384/1992 art. 3-ter charges the worker 1% on the pay above the first
pensionable band of the year (EUR 56,224 for 2026), within the massimale
when it applies. INPS applies it by the *mensilizzazione* (INPS circ.
6/2026 par. 5, circ. 7/2010 par. 3, msg. 5327/2015 par. 2.1): each month
the 1% is charged on the INPS base of the month above the band "rapportato
a dodici mesi" (EUR 4,685 for 2026), whatever the base of the year. The
runs of one competence month share its threshold; the state keeps the base
of the latest month only, so an adjustment run of an earlier month and a
later run of the current one each count from zero, a difference the
settlement corrects. The rule, with both
thresholds as INPS publishes them, is the `employee_additional` block of
the INPS rules of the year.

The runs of competence December, of the month the employment ends and the
termination run settle the year (msg. 5327/2015 par. 2.3; circ. 156/2025
par. 5): 1% of the base of the year within the massimale above the annual
band, less the 1% already withheld on the year. A December run that follows
another one of the same month settles only what the first left. The
settlement can be a credit to the worker: the component
`addizionale_1pct_conguaglio` then carries a negative amount, and the
employee contributions of the run may be negative by as much. The monthly
component is `addizionale_1pct`.

The 1% withheld is kept per competence year on `InpsBaseYtd.additional_ivs`.
The bases of other employers count toward the band; import them with what
those employers withheld, `InpsBaseYtd.other_employers_additional_ivs`, from
their CU. Left `None` with a base of other employers, a settling run cannot
deduct it: it reports the issue `other_employers_additional_ivs_unknown`
(`incomplete`, `fact="other_employers_additional_ivs"`), so the result has a
`missing_fact` blocker and is not payable.

## Minimum INPS base

The base INPS contributions are computed on has two floors (INPS circ.
6/2026 par. 1):

- the pay of the collective agreement (D.L. 338/1989 art. 1 c. 1), read in
  the comparatively most representative CCNL of the category (L. 549/1995
  art. 2 c. 25). The engine computes the pay of the CCNL of the request
  from its tables, so this floor is the pay chain itself. Whether that
  CCNL is the most representative of the category is not a fact the engine
  holds: a run on a CCNL that is not has to be checked outside the engine;
- the minimum daily pay of D.L. 463/1983 art. 7 c. 1, 9.5% of the minimum
  FPLD pension: EUR 58.13 a day for 2026. A fully paid month of a
  full-time, monthly-paid worker counts 26 days (six days of the normal
  week over 52 weeks and 12 months; the 26 days INPS counts in a full
  month in the Uniemens technical document), EUR 1,511.38. A part-time
  worker has the hourly minimum of D.Lgs. 81/2015 art. 11 c. 1, EUR 8.72
  for a 40-hour week (circ. 6/2026 par. 4, "58,13 euro x 6/40"), times the
  contracted weekly hours over the same 26 days. A qualifica above EUR
  58.13 in Tabella A of allegato 1 keeps its amount (`daily_by_category`,
  with no published hourly minimum).

The run that posts the monthly pay raises its INPS base to that minimum
(`minimum_base_reason` `raised_to_minimum`); the pay itself, the gross and
the TFR quota are unchanged, while the contributions, the 0.50% IVS taken
from the TFR, the IRPEF taxable and the year-to-date base follow the raised
base. Art. 7 c. 5 excludes apprentices and the operai agricoli
(`apprentice_excluded`, `category_excluded`); domestic work has its own
hourly contributions. Whether the EUR 51.70 Tabella A lists for the operai
agricoli is a floor is not settled (limitation
`inps_minimum_base_exempt_category`).

### The days of a month not paid in full

The minimum of the month is the daily one times the days to pay (INAIL circ.
25/2026 p. 7). INPS counts six days for a week whatever the days worked
(UniEmens technical document pp. 55-56) and gives no example of a month paid
in part. Our reading:

| Month | Days or hours of the minimum |
|---|---|
| Begun or ended | Its days from Monday to Saturday, at most 26 |
| With unpaid days | 26 less one for each day, less six for a week absent on all its working days |
| With no day to pay | None: no minimum |
| Part time with unpaid hours | Its hours of the month less the unpaid ones |
| Paid by the hour, counted from the calendar | The Mondays to Saturdays of the month, 24 to 27; part time, the hours paid |
| With a benefit of INPS or INAIL | None: the base is the pay (`insurer_benefit_paid`, circ. 6/2026 par. 1), also with a hire or an unpaid day in the month |

A sickness or a leave the employer pays alone, in whole or in part, is time
paid. The working days are those of `Employment.work_pattern` or
`full_time_week_days`, five from Monday when neither is stated.

#### How the minimum is counted for a partial month

Some absences leave more than one possible count:

- three or four days of a week of five are one day each, or their share of
  six (1.20 each, INPS circ. 64/1998);
- the Saturdays the `working_days` of a CCNL with 26 daily quotas count are
  days of the week only for a worker on six days: `full_time_week_days` or
  `work_pattern` settles it (`week_days_unknown`);
- hours that do not say which whole days they take, and an absence the CCNL
  pays in part, take between none and all of their days; hours stated in one
  total on fewer dates than they take can take any day of the month.

When the pay is above the minimum of every possible count, the base is the
pay whatever the count: the run is payable and has no notice. When the counts
give different bases the run is refused (`week_partly_absent`,
`week_days_unknown`, `absence_in_month`) and the issue shows the base of the most and of the
fewest days. When the only count gives a base above the pay, the base is
raised and the notice `inps_minimum_base_days`, which does not block, states
the days or the hours counted.

#### When the result cannot be paid

The minimum also stays open, below the highest one the month can have, when:

- nobody pays some days of a sickness or a leave (`days_paid_by_nobody`);
- a part-timer is hired or leaves inside the month (`partial_month`);
- the worker is paid by the hour (`paid_by_the_hour`), unless the hours are
  counted from the calendar or are not fewer than those;
- the CCNL gives no rule for the pay of the month (`month_pay_unknown`);
- the run adds pay to a month another run posted (`pay_added_to_month`);
- the contributions of the worker on the minimum are more than the pay left
  (`contributions_above_pay`): a stated `hourly_rate` or ferie in excess take
  almost all of it, and the issue shows the amounts;
- no source gives the hourly minimum of the part-time week (only 40 and, for
  the Gestione pubblica, 36 hours are published) or the days of a month of
  the Gestione pubblica, or the category of an agricultural level is not
  stated.

The highest minimum is that of 26 days, or 27 where the day count is not
sourced, scaled to the part-time hours. The `inps_employee` and
`inps_employer` decisions of a refused run are `incomplete` with reason
`minimum_base_undetermined` and no amount, and the issue
`inps_minimum_base_undetermined` names the reason. See
[Reading a result](../trust/reading-a-result.md) for issue codes. A base above the highest
minimum needs no day count and is final.

### The extra months and the end of the employment

An extra month paid by a run of its own has no minimum
(`minimum_base_reason` `extra_month`): its contributions are on its pay. The
ratei paid with a month, by consent or at the end of the employment, the
leave left and the notice indemnity are treated the same way: the pay of the
month is raised by itself and they are added to it. Ferie taken in excess
and withheld at the end are set against that pay first; what is left of them
lowers the pay the minimum is compared with.

No source found says for every employee whether that pay counts toward the
minimum of its month, as INPS circ. 196/1995 says for the Fondo Volo. Two
texts lean toward it for the ratei paid every month and do not settle it: the
UniEmens technical document (pp. 46 and 54) lets `<RetribTeorica>`, brought up to the
minimum, hold the extra months already in the monthly pay, for the
unemployment benefits; INAIL circ. 25/2026 (p. 14) counts them in the
contractual hourly pay of a part-timer, compared with the hourly minimum, for
the INAIL premium. If it does, all or part of the raise is not due: the notice
`inps_minimum_base_extra_month` states the raise and, for a run that pays
both, the base of the other reading (limitation `inps_minimum_extra_month`).
The rule is the `minimum_base` block of the INPS rules of the year.

**API reference:** [`CalculationDecision`](../api/results.md),
[`REGION_CODES`](surtax.md),
[`FamilyComposition`](../api/inputs.md)
