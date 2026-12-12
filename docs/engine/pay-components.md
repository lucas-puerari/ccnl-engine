# Pay components

This page covers the employment facts that adjust gross pay beyond the CCNL
table minimum: part-time scaling, seniority and worker category. It also
covers bilateral fund contributions, which change net pay and employer cost.

See [Domain: Components](../domain/components.md) for the legal background.

## Part-time

Pass the contracted `weekly_hours` together with the CCNL
`full_time_weekly_hours` on `Employment`, as `WeeklyHours`: a `Decimal` above
zero, at most 168, with up to two decimal places (`Decimal("37.5")` for 37
hours 30 minutes; an `int` is rejected). The engine derives the
part-time fraction from the two and scales the contractual pay by it.
`weekly_hours` must not exceed `full_time_weekly_hours`. The contracted hours
alone never count as full time: without `full_time_weekly_hours` the run
computes the full-time pay and carries a `missing_fact` blocker for it, on
a domestic CCNL too, where `weekly_hours` also selects the INPS bracket.
The bracket of up to 24 weekly hours is chosen on the paga oraria effettiva
(INPS circ. 9/2026): the monthly pay with board and lodging, spread over
`weekly_hours` x 52 / 12 hours and raised by the tredicesima. The
tredicesima run charges no INPS hours of its own.

```python
from datetime import date
from decimal import Decimal

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.inputs import Permanent, WeeklyHours

engine = PayrollEngine.bundled()


def gross(weekly_hours: WeeklyHours | None = None) -> str:
    employment = Employment(
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        contract_type=Permanent(),
        weekly_hours=weekly_hours,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=employment,
            employer=EmployerProfile(headcount=Headcount(50)),
        )
    )
    return str(result.period_gross)


print("Full time:", gross())
print("Half time:", gross(WeeklyHours(Decimal(20))))
```

### Vertical and mixed part time

`Employment.work_pattern` states how the hours are spread, as a
`WorkPattern`:

- `weekday_hours`: the hours of the seven days of the week, Monday first,
  e.g. 8 hours Monday to Wednesday. They must sum to `weekly_hours`, which
  stays the single source of the part-time ratio: 24 hours on three days
  pay the same month as 24 hours on five.
- `months`: the calendar months worked, e.g. `frozenset(range(1, 7))` for a
  vertical part time from January to June.

In a month outside `months` the regular or termination run posts no
monthly pay: its `base_salary` decision has the reason
`vertical_part_time_month_not_worked` and the input `month_worked=false`,
the INPS minimum reason is `month_not_worked`, no contractual fund amount
of the month is owed, and the engine computes no sick pay on the month (an
amount the caller states on a `SickLeaveEvent` is still paid). The months not worked accrue no
extra-month rateo: a worker of January to June is paid half a tredicesima,
on the pay of the payment month. The withholding projection of the
upcoming runs counts those months at zero.

Not modelled: a partial month (hire, termination, unpaid absence) is
prorated on the CCNL daily quotas of the calendar, not on the days of
`weekday_hours`; hours that change from month to month; the art. 13 TUIR
deduction days of the months not worked (the calendar days of the
relationship are counted); the contractual fund amount on the extra-month
ratei settled by a termination run that falls in a month not worked (it is
left out); the INPS weekly contribution minimum for pension credit, which
the engine does not model for any worker; any CCNL clause that pays a
vertical part time otherwise (e.g. an extra-month rateo on the hours of the
year).

## Role allowances

Some allowances of a level are paid only to a worker holding a role, e.g.
`IND_FUNZIONE_QUADRO` of Alimentari 1S for the role `quadro`. State the roles
on `Employment.roles`, a `frozenset` of role codes; `frozenset()` states that
the worker holds none. `roles=None`, the default, means not known: on a level
with an allowance restricted to a role in force, the run leaves the
allowance out and has a `missing_fact` blocker for `roles`. A worker
category, `QUADRO` included, does not unlock a role allowance.

A role also selects a CCNL supplement band reserved to it (Turismo
`qualifica_notturna`; Terziario `impianto_carburante_autostradale`): with
such a band and `roles=None`, the supplement is not derived.

## Hourly base

The hourly rate a work event is paid with, when the caller does not state
it, is the CCNL hourly base: the full-time monthly pay elements named by
`work_rules.time_supplements.hourly_base_method` divided by
`parameters.hourly_divisor`. A part-time worker's hourly base is the
full-time one (the part-time chain over the full-time divisor would
understate it); an apprentice's is reduced by the apprenticeship
percentage. Only CCNLs whose `hourly_base_provenance` is verified are
derived (the 8 pilots); individual elements such as superminimi are never
in it. See [Work rules](work-rules.md#hourly-rate-supplements-and-absence-quota-from-the-ccnl).

## Individual elements (*superminimo*, *assegno ad personam*)

Amounts agreed with the worker above the CCNL tables go in
`Employment.individual_elements`, one `IndividualElement` each with its own
code. The engine pays each as a fixed allowance of the level: part time, a
partial month and the ratei of an extra month scale it like the minimo, an
apprentice gets it whole, and its flags decide whether it is paid on the
extra months (`extra_months`, default true) and enters the TFR base
(`tfr_relevant`, default true). An absorbable element (`absorbable=True`)
needs the day its amount is stated (`as_of`): the increases of the minimo
tabellare of the level from that day to the run reduce it, never below zero,
and a cut of the minimo does not raise it. Each run records a `base_salary`
decision per element, `individual_element_paid` or
`individual_element_absorbed`, with the full-time monthly amount paid.

```python
from datetime import date
from decimal import Decimal

from ccnl_engine.inputs import IndividualElement

superminimo = IndividualElement(
    "superminimo", Decimal(200), absorbable=True, as_of=date(2026, 1, 1)
)
```

The elements enter the CCNL hourly base of overtime, supplements and
absences as the CCNL says ([Hourly base](#hourly-base)): included in the
hour and its maggiorazioni, excluded, or in the hour only.

## Seniority increments (*scatti di anzianità*)

Pass the recognised seniority as `Employment.seniority`, a `SeniorityFact`:
the completed months of service on a date (`as_of`) and where they were read
from (`SenioritySource`). `SeniorityFact.since(date, source)` states the date
the recognised service starts instead. The engine ages the fact to each run:
a run counts the months completed by the first day of its competence month,
so an increment matured during a month is paid from the next one; service
that starts within the month (a hire on the 15th recognised from that day)
counts zero months, and a run of a month before the recognised service
raises `InvalidInputError`. It derives
the number of matured increments from the CCNL cadence and adds the amount
the level earns.

The table of the run prices every increment, so a promotion reprices them
(Federmeccanica art. 6: "ragguagliato agli importi previsti per la categoria
di arrivo"). Increments whose amount stays as matured (the norme transitorie
of that article, or increments kept on a transfer from another CCNL) go in
`SeniorityFact.earned`, an `EarnedIncrements(count, monthly)` as the payslip
of `as_of` prints them: the runs pay that amount and add only the increments
matured after `as_of`, priced by the table, up to the maximum count.

Some CCNLs reprice the increments matured before a promotion only when the
next one matures (`seniority_increments.on_promotion.at_next_increment`):
Turismo art. 158 c. 6, FIPE art. 182 c. 5, Commercio and Terziario art. 205.
Until then the runs pay them at the amount of the level before the
promotion; from the next increment every increment takes the amount of the
new level. The promotion is `SeniorityFact.promotion`, a
`SeniorityPromotion(effective_on, from_level)`: a `CompetenceYearPlan`
records it from an `EmploymentChange` of level; state it for a promotion
before the plan. Federmeccanica art. 6, Confapi art. 41 and Studi art. 134
reprice at once, as a CCNL without the clause does.

Every run records a `seniority` decision with one of four reasons:

| Reason | When | Amount |
|---|---|---|
| `not_applicable_by_contract` | The level pays no increment to the worker: no amount for the level, a zero maximum or an excluded category (e.g. operai edili, paid through the Cassa Edile) | `0` |
| `zero_confirmed` | The seniority is known and no increment has matured | `0` |
| `increments_applied` | The seniority is known and increments are paid | the increments |
| `required_fact_missing` | `seniority=None` on a level that pays increments, or an allowance gated by months of service | `None` |

The fact is required only when the level pays increments to the worker's
category (an unknown category counts when any category is paid) or holds an
allowance gated by months of service for the worker's roles. Without it the
decision is `provisional`, the `seniority_unknown` issue names the fact, the
result has a `missing_fact` blocker for `seniority` and is not payable. The
amounts of such a run leave the increments and the gated allowances out:
they are what a worker without seniority would earn, not the answer.

```python
--8<-- "docs/examples/seniority/example.py"
```

### Worker category

Some CCNLs price seniority by legal category (art. 2095 c.c.): in Servizi
Postali in Appalto FISE an *operaio* and an *impiegato* on the same level earn
different increments. Pass the category as `Employment.category`, a
`WorkerCategory` (`operaio`, `impiegato`, `quadro`, `dirigente`). The same
value selects category-specific INPS employer rates (e.g. *impiegati* in
artigianato).

- A level reserved to one category (e.g. a `quadro` level) supplies it when
  you omit it; declaring a different category raises `InvalidInputError`.
- When increments for the level exist only per category and you pass
  `seniority` without a category, the calculation raises
  `InvalidInputError` instead of silently dropping the increment.

## TFR

Each run accrues the TFR quota of art. 2120 c.c. (the TFR base over 13.5),
less the 0.50% additional IVS of L. 297/1982 art. 3 c. 16 where the sector
deducts it (an apprentice owes none: INPS circ. 70/2007, note 5). Two facts
of `Employment` decide where it goes and how the fund grows.

### Fondo Tesoreria

`tfr_treasury_fund` says whether the TFR not paid to a pension fund goes to
the Fondo Tesoreria INPS (L. 296/2006 art. 1 cc. 755-756). The obligation
does not follow the headcount of the run: it is the yearly average of 2006,
or of the year the activity started (DM 30 gennaio 2007 art. 1 c. 6), and
from 2026 also the average of the year before for an employer that grows
past 50, with at least 60 employees in 2026 and 2027 (c. 756 as in force
from 12 August 2026). Some workers are excluded whatever the size (DM art. 1
c. 8: fixed-term contracts under three months, home workers, agricultural
white collars insured with ENPAIA). State the outcome:

| `tfr_treasury_fund` | Account of the TFR | Blocker |
|---|---|---|
| `True` | `tfr_treasury_fund` | none |
| `False` | `tfr_accrual` | none |
| `None` | `tfr_accrual` | `missing_fact` `tfr_treasury_fund` on a run with a non-zero TFR outside a pension fund |

The amount is the same on both accounts. Domestic employers and public
administrations are outside the Fondo: `None` and `False` keep the TFR in
the company, `True` raises `InvalidInputError`. The TFR a worker pays to a
pension fund goes to `pension_fund_tfr` whatever the fact says.

### Compensations of the TFR conferred

When the TFR of a run goes to a pension fund or to the Fondo Tesoreria, the
employer contributions of the run fall by two exemptions on the INPS base,
in the same percentage as the TFR conferred (`TfrAccrual.conferred_share`):

| Component | Rate | Source |
|---|---|---|
| `tfr_guarantee_fund_exemption` | 0.20%, 0.40% for a dirigente of industria or edilizia | D.Lgs. 252/2005 art. 10 c. 2; INPS circ. 70/2007 par. 6 |
| `tfr_relief_exemption` | 0.28 points | D.L. 203/2005 art. 8 and Tabella A; INPS circ. 4/2008 |

Both are negative employer components of the contribution breakdown and
never take the employer contributions below zero. They apply in industria,
terziario, artigianato, credito and edilizia; domestic work and public
administrations are outside the Fondo di garanzia, and agricoltura, whose
rates by contract are not modelled, takes none. While the Fondo Tesoreria
destination is unknown (`None`) no exemption applies. An apprentice takes
the 0.28 points only: whether the apprentice rate holds a Fondo di garanzia
share to exempt is not sourced, and the run records the open limitation
`tfr_compensation_apprentice_guarantee_fund`.

### Revaluation at 31 December

`tfr_fund` is a `TfrFundBalance(year, amount)`: the TFR the worker has with
the employer at 31 December of `year`, after that day's revaluation and
substitute tax and less the advances paid, including the part at the Fondo
Tesoreria and excluding the part at a pension fund. The December regular
run revalues it (art. 2120 c. 4 c.c.): the quota accrued in the year is
excluded, the rate is 1.5% plus 75% of the increase of the ISTAT FOI index
without tobacco from December to December (L. 81/1992 art. 4 c. 1; across a
change of index base the ratio is multiplied by ISTAT's link coefficient,
1.214 from base 2015 to base 2025). The revaluation bears a 17% substitute
tax charged to the fund (D.Lgs. 47/2000 art. 11 cc. 3-4).

The run records a `tfr_revaluation` decision:

| Reason | When | Amount |
|---|---|---|
| `revalued` | Fund of the year before stated, December index bundled (at a termination, the index of the last month counted) | Revaluation; `substitute_tax` and `net_revaluation` in the inputs |
| `no_opening_fund` | A zero fund, or `tfr_fund=None` on an employment that starts in the year | `0` |
| `required_fact_missing` | `tfr_fund=None` on an employment that started before the year or is not tracked | `None`, `missing_fact` `tfr_fund` |
| `fund_of_another_year` | `tfr_fund.year` is not the year before the run | `None`, `missing_fact` `tfr_fund` |
| `price_index_not_published` | The bundle has no December index of the year, or at a termination no index of the last month counted | `None` |
| `termination_not_computed` | A termination run of an employment without its last day | `None` |
| `negative_rate` | The index fell enough to make the rate negative: no source says how it applies | `None` |

Every reason but the first two leaves the decision `incomplete` and the run
not payable. ISTAT publishes the December 2026 index in mid-January 2027:
until the bundle carries it, every December 2026 run with a fund to revalue
is blocked. The decision is not posted to the ledger: the revaluation
changes the fund, not the pay, the net or the employer cost of the run.

An employment that starts in the year is taken to have no fund. When it
carries a TFR over (a transfer of undertaking under art. 2112 c.c., or a
rehire whose TFR moved with the worker), state `tfr_fund` anyway.

The engine never outputs the fund. Carry it to the next year yourself:
`tfr_fund` of the next year = `tfr_fund` + `net_revaluation` + the
`tfr_accrual` and `tfr_treasury_fund` postings of the year - the advances
paid.

Not computed: the revaluation for a fraction of the year at termination
(the TFR settlement leaves it out, see below), the acconto of the substitute tax (90% by 16 December) and its saldo (16
February), the share of the revaluation the Fondo Tesoreria bears and the
employer recovers, and the TFR of public employees, which INPS manages:
`tfr_fund` is still required on their December runs.

```python
from datetime import date
from decimal import Decimal

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.inputs import EmploymentPeriod, Permanent, TfrFundBalance

engine = PayrollEngine.bundled()
result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=12),
        payment_date=date(2026, 12, 23),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
            tfr_fund=TfrFundBalance(2025, Decimal("15000.00")),
            tfr_treasury_fund=True,
        ),
        employer=EmployerProfile(headcount=Headcount(60)),
    )
)
(revaluation,) = (d for d in result.decisions if d.capability == "tfr_revaluation")
print(revaluation.reason_code)  # price_index_not_published until January 2027
```

### Settlement at the termination

A `TerminationTFREvent(event_date)` on the run that ends the employment
asks the engine for the TFR it pays and its separate tax (artt. 17 c. 1
lett. a and 19 c. 1 TUIR, text in force until 31 December 2026):

- **TFR due** = `tfr_fund` of the year before + the quotas the runs of the
  termination year accrued with the employer (counted per competence year
  in `PeriodState.accrual.tfr_quotas`, the run's own quota included) + the
  revaluation of the year net of its 17% tax. An employment that starts in
  the year has no fund.
- **Taxable** = TFR due - `tfr_fund.revaluations` (the revaluations of the
  past years, already taxed at the substitute rate) - the revaluation of the
  year.
- **Reference income** = taxable x 12 / (months of service / 12), the
  months counted from the employment period, a fraction of at least 15 days
  being a whole month (art. 2120 c. 1 c.c.).
- **Average rate** = gross IRPEF on the reference income at the brackets of
  the termination year / reference income, not rounded. **Tax** = taxable x
  rate, posted on `separate_tax` with the severance remittance code. The
  offices reliquidate it later on the average rate of the five years
  before: that is not a payroll amount.
- **Advances** (art. 19 c. 4 TUIR): the rate is the one of the whole TFR,
  "l'importo accantonato, aumentato delle anticipazioni": the taxable of
  the advances (`tfr_fund.advances_taxable`, their amount less the
  revaluations they held) joins the taxable for the reference income and
  the tax, and the tax already withheld on them (`tfr_fund.advances_tax`)
  is taken back: tax = (taxable + advances taxable) x rate - deduction -
  tax withheld. The inputs add `advances_taxable` and `advances_tax`.

The run records two `termination_tfr` decisions, the payout (`tfr_due`)
and the tax (`average_rate`), with the inputs above (`fund`,
`quotas_before_run`, `run_quota`, `revaluation`, `months_of_service`,
`years_of_service`, `taxable`, `reference_income`, `average_rate`,
`brackets_year`). A
termination before 31 December revalues the fund for the fraction of the
year (art. 2120 c. 5): 1.5% times the months of service of the year over
12 (a fraction of 15 days or more is a whole month) plus 75% of the
increase of the FOI index of the last month counted over December of the
year before, the coefficient ISTAT publishes for a termination from the
15th of that month to the 14th of the next; the inputs add `months`,
`ended_on` and `month_index`. Until ISTAT publishes the index of that
month (mid of the next month) the payout leaves the revaluation out: the
decision is `revaluation_pending` and incomplete, with a
`tfr_settlement_revaluation_pending` issue. The tax does not depend on it
and stays final.

| Gap | Payout | Tax |
|---|---|---|
| Public TFS or TFR at INPS (`tfr_at_inps`), pension fund TFR (`pension_fund_tfr`) | not computed | not computed |
| No `employment_period`, no `tfr_fund` of the year before (an employment of the year without one has an empty fund), unknown quotas of the year (balances of that year imported without `tfr_quotas`, or a regular month of the year not closed) | not computed, `missing_fact` | not computed |
| `tfr_fund.revaluations` not stated on a non-empty fund | posted | `missing_fact` `revaluations` |
| `tfr_fund.advances` not stated, or advances paid without `advances_taxable` and `advances_tax` | posted | `missing_fact` `advances` or `advances_taxable` |
| Tax withheld on the advances above the tax of the whole TFR: the refund is not computed (`advances_refund_not_modelled`) | posted | not computed |
| Employment started before 1 January 2001: the TFR accrued up to 2000 keeps the earlier rules (D.Lgs. 47/2000 art. 11 c. 1, `tfr_before_2001_not_modelled`) | posted | not computed |
| A year without settlement rules (from 2027, D.Lgs. 117/2026), or a run paid in another tax year than the termination's (`rule_not_in_bundle`) | posted | not computed |

Each gap leaves its decision `incomplete` and the run not payable.

The tax of a fixed term of no more than two years of effective duration
is lowered by 61.97 EUR a year, by the month (lire 120,000, art. 19 c. 1-ter
TUIR), in proportion to the hours of a part time, down to zero at most; the
tax decision records it as `fixed_term_deduction`.

Every settlement then takes the deduction of D.M. 20 March 2008 (L. 244/2007
art. 2 c. 514, still in force in 2026): 70 EUR up to a reference income of
7,500, falling to 50 at 28,000 and to zero at 30,000, the shares taken to
four decimals, recorded as `cessation_deduction`. The decree grants it for
one cessation a tax year: a worker with a second cessation in the year has
it from one employer only, a fact the run does not know.

The average rate is applied unrounded. No source read prescribes rounding
it: the Certificazione Unica 2026 field of the rate (punto 896, technical
specifications p. 11, format "PC") holds at most three decimals of a
percentage, a format of the data sent, not a rule of the withholding; the
CU, 730 and Redditi 2026 instructions state none.

A TFR at the Fondo Tesoreria INPS is no gap: "La liquidazione delle
prestazioni viene effettuata integralmente dal datore di lavoro, anche per
la quota parte di competenza del Fondo" (INPS circ. 70/2007 par. 7.1, PDF
sha256 7def4bc121c204925ac5e8a20b640afc9e157243b6e6903c7c1942aab275d49a),
which the employer then recovers in the conguaglio of the monthly return,
on the contributions due to the Fondo first: the settlement is the one of a
TFR the employer holds, whether `tfr_treasury_fund` is set or not.

`separate_tax_rate` alone overrides the average rate on the taxable the
engine computes (reason `caller_rate`). `amount` with `separate_tax_rate`
posts the caller's payout and `amount x separate_tax_rate`, as before; an
`amount` without its rate is rejected, since the engine cannot split a
payout it did not compute into quotas and revaluations. Every value the
caller gives is a `caller_override` decision.

## Contribution exemptions

`Employment.contribution_exemption` states the exemption of the employer
contributions INPS admitted the hire to; whether a hire qualifies is the
employer's to know. The engine owns the caps, durations and exclusions:

| `measure` | Law | Share | Monthly cap | Months | UniEmens |
|---|---|---|---|---|---|
| `young` | DL 60/2024 art. 22, hires to 30 April 2026 | 0.7, or 1 with a net headcount growth (`share`) | 500; 650 with `territorial` | 24 | `EG35`, `ES35` |
| `women` | DL 60/2024 art. 23, hires to 31 December 2026 | 1 | 650 | 24 | `ED25`, `EDZE` with `territorial` |
| `zes` | DL 60/2024 art. 24, hires to 30 April 2026 | 0.7 or 1 | 650 | 24 | `EZES` |
| `mothers` | L. 199/2025 art. 1 cc. 210-213, hires in 2026 | 1 | 666.66 | 12 fixed term, 18 with `made_permanent`, 24 | `ELM3` |

The exemption cuts the employer contributions of the run less what no
exemption cuts (INPS circ. 82/2026 p. 5): the 0.30% of continuing training
and the FIS or solidarity fund share, read from the tier as
`relief_excluded`, and a solidarity fund on top of the sector rates. It
applies after the compensations of the TFR conferred (circ. 90/2025 and
91/2025), up to the cap of the month: 1/31 of it a day, cut to the cent
(500/31 = 16.12), for the days covered when the employment or the
exemption starts or ends in the month, and in proportion for a part-time
worker. It posts the negative employer component `contribution_exemption`
and the decision `contribution_exemption` with the code. An apprentice, a
domestic or public employment, a dirigente of `young` or `zes` and a hire
after the last day are rejected. A category whose rate the tables do not
break down (the dirigenti of industria, artigianato and terziario, the
staff of agricoltura) takes no exemption, with the issue
`contribution_exemption_exclusion_unknown`; a separate extra-month or
adjustment run leaves the cap to the regular run of its month, with the
issue `contribution_exemption_other_run`.

Not sourced: whether the cap a month leaves unused carries over, and
whether the NASpI addizionale of a fixed-term mother is in the base. Not
modelled: the partial exemption of L. 199/2025 cc. 153-154 and the parents'
reduced hours of cc. 214-218 (their decrees are not published).

`Employment.mothers_exemption` states that the worker is a mother of three
or more children, with the birth day of the youngest (L. 213/2023 art. 1 c.
180, INPS circ. 27/2024). On a permanent contract, to the pay period of
December 2026 and the month the youngest turns eighteen, her IVS share
(`ivs_employee`) is exempted up to 250.00 a month, 8.06 a day when the
employment starts or ends in the month, not cut for part time: the
negative employee component `mothers_ivs_exemption` lowers the employee
contributions, so the taxable income rises; the decision carries the code
`ELA3`. A fixed-term contract or domestic work is rejected. The additional
1% IVS is left out: the circular does not name it.

## Residual leave at the termination

The ferie and permits left when the employment ends are paid on the run
that closes it as `leave_settlement_item` earnings (policy
`it/leave/settlement`: ordinary IRPEF, INPS and TFR base), one per bucket,
each rounded once: residual days times the monthly pay over the CCNL
divisor (Commercio: 26), residual hours times the full-time monthly pay
over the hourly divisor. The monthly pay is the CCNL pay chain of the level;
an individual superminimo is not an input. Only the CCNLs whose basis is
sourced pay it; see [Work rules](work-rules.md#paid-leave-ferie-rol-and-ex-festivita).

## Employer options

A CCNL may leave the employer a choice between two treatments of the same
institute. The CCNL declares each option in `parameters.employer_options`,
with its choices and, when the text or a maintainer decision fixes one, its
default; the employer states its choice in `EmployerProfile.options`, by
option code. The engine reads an option only on the CCNL that declares it,
so the caller states only the options of its own CCNL, and only to depart
from the default.

| Employer fact | Effect on the run |
|---|---|
| the option is not named, the CCNL fixes a default | the default applies: it is the fact, no blocker |
| the option is not named, no default | `missing_fact options` blocker on the runs that read it |
| a code the CCNL does not declare, or a choice it does not offer | `InvalidInputError` on `EmployerProfile.options` |

| Option | CCNL | Choices | Effect |
|---|---|---|---|
| `patron_permits` | Logistica Confetra, personale viaggiante (art. 60 c. 7) | `holiday` (default), `permits` | `permits`: the patron saint day is a working day, with no coincidence quota of art. 60 c. 2. The 10 hours of permits that replace it are not accrued yet: the run of the month of the patron day reports the open limitation `patron_permit_accrual` and is not payable |

## Bilateral funds (*fondi bilaterali*)

Many CCNLs require contributions to sector bilateral bodies (health funds,
training funds) for every worker, and owe the worker of an employer that does
not pay them an *elemento distinto* instead. A CCNL that models them lists
them in `parameters.health_funds`; the employer states the codes of the funds
it pays in `EmployerProfile.contractual_funds` (an empty set for none):

A fund the CCNL owes with no alternative element and no group (mètaSalute,
EBM Salute, Qu.A.S., Quadrifor, the flexible benefits) is posted whatever the
employer states: there is nothing to choose. The fact decides the funds with
an element or a group:

| Employer fact | Effect on the run (capability `contractual_funds`) |
|---|---|
| `None` | the owed funds posted, the others not, `missing_fact contractual_funds` blocker |
| the fund is named | employer share to `bilateral_fund_employer`, INPS solidarity on it (10% for a health fund) to `employer_contributions`, worker share withheld to `bilateral_fund_employee` and, for a health fund, taken out of the IRPEF base (TUIR art. 51 c. 2 lett. a); on the extra months only when the CCNL says so |
| the fund is not named | the elemento distinto as an earning in the INPS and IRPEF bases (and the TFR base when the CCNL says so), on the extra months when it is due "per 14 mensilità" |

The shares are per capita: a fixed share is due in full whatever the part
time, a share in percent follows the minimo of the run. The element is pay:
part time, a partial month and the ratei of an extra month scale it, unless
the CCNL owes it in full (`alternative_scaled: false`). A yearly amount
(`annual`, e.g. Qu.A.S.) is charged a twelfth a month. Funds that are
alternative ways to meet one obligation share a `group` (the E.B.M. of
Confapi: 5 EUR for a firm with an internal RLS, 6 EUR without): the employer
names the one it pays, and naming none owes the element once. Funds paid
together with a single element share it through `alternative_in` (CADIPROF and
EBIPRO of the Studi professionali: 43 EUR for 14 months for both): the fund
that names another's element is a choice too, and not naming either owes the
element once. A fund may set
a reduced employer share for a part-timer up to a number of weekly hours
(`reduced_employer`, `reduced_up_to_weekly_hours`). A yearly amount charged
whole in one month (`charged_in_month`) is posted only on the regular run of
that month; a `welfare` fund (the flexible benefits of Federmeccanica) posts
the employer amount as a non-cash benefit, an employer cost outside the pay,
its bases and the TFR. A CCNL whose funds are not modelled
yet keeps its open limitation; for those, pass the amounts due in the period
as a `BilateralFundEvent`. The employee portion
reduces net pay; the employer portion increases employer cost. Under a CCNL
with a Cassa Edile, 15% of both portions of an operaio's event joins the INPS
base and the employee portion, withheld from a pay already in it, leaves it
in full (L. 153/1969 art. 12 c. 6: the worker's sums paid to the Cassa enter
at 15% only); state the quote di adesione contrattuale, and
any line the provincial Cassa leaves out of its 15%, in an event of their own
with `in_cassa_edile_share=False`. For the
pension fund of the CCNL use the enrolment described in
[Pension funds](#pension-funds-previdenza-complementare) instead.  A CCNL that
fixes its contribution per paid hour in the bundle (the Cas.Sa.Colf of the
CCNL lavoro domestico, see [Domestic work](domestic-work.md)) is charged by the
engine itself, on the same accounts, under the `assistance_contribution`
capability.

```python
from datetime import date
from decimal import Decimal

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.events import BilateralFundEvent
from ccnl_engine.inputs import Permanent

engine = PayrollEngine.bundled()

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(
            events=(
                BilateralFundEvent(
                    event_date=date(2026, 3, 1),
                    employee_amount=Decimal("2.00"),
                    employer_amount=Decimal("13.00"),
                ),
            ),
        ),
    )
)
print(result.period_net, result.period_employer_cost)
```

## Pension funds (*previdenza complementare*)

Enrolment in a complementary pension fund is voluntary (D.Lgs. 252/2005
art. 1 c. 2), so the engine never assumes it. Declare it on the employment
as `Employment.pension_fund`, a `PensionFundEnrolment`:

- `fund_code`: a fund of the CCNL, e.g. `"ALIFOND"` for Tabacco,
  `"FONCHIM"` for Vetro meccanizzato or `"FONTE"` for Commercio. A code the CCNL does not declare
  raises `InvalidInputError`.
- `employee_rate`: the contribution the worker chose. It cannot be below
  the CCNL minimum when the bundle records one (ALIFOND: 1%, Fon.Te.:
  0.55%).
- `tfr_to_fund`: whether the TFR accrued is paid to the fund. Required,
  with no default.

`pension_fund=NoPensionFund()` states that the worker is not enrolled: no
fund line is posted. On a CCNL that has a fund, the
`pension_fund_contribution` decision records the reason `not_enrolled` and
the capability is not applicable. `pension_fund=None`, the default, means
not known: on every CCNL but domestic work, whether or not the bundle holds
its negotiated fund, the decision is `incomplete` with the reason
`required_fact_missing`, no fund line is posted and the run has a
`missing_fact` blocker for `pension_fund`. The bundle holds the fund data of
thirteen CCNLs (Cometa for metalmeccanico Federmeccanica, Alifond for
tabacco and alimentari Federalimentare, Fondapi
for alimentari PMI, Fonchim for chimica farmaceutica and vetro
meccanizzato, Prevedi for edilizia industria and artigianato, and Fon.Te. for
commercio, turismo Confcommercio and Federalberghi, pubblici esercizi FIPE
and agenzie di viaggio FIAVET): an enrolment in the
fund of another CCNL raises `InvalidInputError`, since its rates are not in
the bundle. Whether the TFR of a worker who
expressed no choice goes to the fund (silent consent, D.Lgs. 252/2005 art.
8 c. 7) is for the caller to establish: the engine does not infer it.

When enrolled, each run posts:

| Line | Account | Amount | Effect |
|---|---|---|---|
| Employer contribution | `pension_fund_employer` | CCNL rate x fund base of the run | employer cost |
| Solidarity contribution | `employer_contributions` | 10% of the employer contribution | employer cost |
| Employee contribution | `pension_fund_employee` | chosen rate x fund base | withheld from net |
| TFR to the fund | `pension_fund_tfr` instead of `tfr_accrual` or `tfr_treasury_fund` | TFR of the run, net of the 0.50% additional IVS (L. 297/1982 art. 3 c. 16) | none: the cost does not change |

The rules behind it:

- **Base.** Each fund of `CCNL.parameters.employer_funds` names the base
  its rates apply to in `contribution_base`: `inps_base`, the default, is
  the INPS contribution base of the run, events included; `tfr_base` is
  the pay that enters the TFR of the run (the monthly pay, the benefits in
  kind and the events the TFR includes), the base of every fund in the
  bundle (Fon.Te., Alifond, Fondapi on the food PMI, Fonchim).
  Fonchim's employer rate includes the 0.25% the employer pays to the
  fund for the insurance of premorienza and invalidity.
  Overtime and bonuses enter the INPS base and not the TFR base.
- **Rates by contract.** A fund can charge apprentices another employer
  rate (`apprentice_rate`, used when `contract_type` is an `Apprentice`).
  Fon.Te. takes the rates of each CCNL from Allegato 1 of its nota
  informativa: 1.55% employer on Commercio (1.05% for apprentices), 0.55%
  on Turismo, Pubblici esercizi and Agenzie di viaggio; the worker pays at
  least 0.55% everywhere.
- **Deduction.** Employee and employer contributions are deductible from
  the taxable income up to 5 300.00 EUR a year from tax year 2026
  (D.Lgs. 252/2005 art. 8 c. 4 as amended by L. 199/2025; TUIR art. 10
  c. 1 lett. e-bis and art. 51 c. 2 lett. h). Within the cap the taxable
  falls by the employee part; beyond it the employer part is taxable
  income. The TFR paid to the fund does not count. The amount already
  deducted is tracked in `closing_state.cash.earnings.pension_deducted`
  (`OpeningBalances.pension_deducted` when importing a year in progress).
- **Solidarity.** The employer contributions, the TFR excluded, stay
  outside the INPS base and bear the 10% solidarity contribution to INPS
  (D.Lgs. 252/2005 art. 16 c. 1; art. 9-bis D.L. 103/1991, conv. L.
  166/1991). It is posted to `employer_contributions` in the ledger but
  is not a component of `contribution_breakdown`, which holds the INPS
  contributions on the pay only.

A CCNL can also owe its fund a fixed contribution a month for every
worker, enrolled or not (`CCNL.parameters.contractual_fund_contribution`,
an amount per level). The Materiali da costruzione CCNL (lapidei) owes
Fondapi 5 EUR "riparametrati su base 100": 6.80 EUR for level 5. It is an
employer contribution to the fund: posted to `pension_fund_employer` with
its 10% solidarity, within the deduction cap, on every run that pays the
month and on no extra-month run. A worker not enrolled has the decision
reason `contractual_only`; an enrolled one has it in the `contractual`
input, on top of the ordinary rates. The sources give no rule for a partial
month or part time: the run pays the full amount and has the open
limitation `contractual_fund_partial`.

The clause can carry the rules of its fund. Prevedi, on Edilizia industria
and artigianato, pays the impiegati and quadri 10 to 20.50 EUR a month by
level (apprentices 10), only for a month of at least 15 calendar days worked
(sickness and days without pay left out), in proportion to part time, on
the tredicesima and quattordicesima in proportion to their ratei, and not
for a fixed term of three months or less unless the worker pays voluntary
contributions (CNCE vademecum; accordo of 4 July 2025). The operai pay the
hourly amount of their level (0.0685 to 0.1027 EUR, apprentices 0.0700)
times `PeriodFacts.ordinary_hours_worked`, the ordinary hours actually
worked in the month, rounded to the euro, and nothing on an extra month:
an operaio qualificato of the industria with 160 hours owes 0.0801 x 160 =
12.82, 13 EUR. Without the hours the run has the issue
`contractual_fund_hours_unknown`; a level the table has no row for,
`contractual_fund_not_computed`; a level that leaves the category open,
`contractual_fund_category_unknown`.

A worker enrolled in a compulsory scheme before 29 April 1993 may pay the
fund only part of the TFR maturando (D.Lgs. 252/2005 art. 8 c. 7 lett. c),
c. 9-bis): state the share in `PensionFundEnrolment.tfr_share` (default 1,
all of it). The run posts the fund share to `pension_fund_tfr` and the rest
on a second line, `tfr_kept`, to `tfr_accrual` or, with
`Employment.tfr_treasury_fund`, to `tfr_treasury_fund`; the art. 10
compensations scale by the share that leaves the company, and a termination
settles the kept part.

Declared residual `pension_extra_deduction_first_employed`: the extra
deduction of workers first employed from 2007 (art. 8 c. 6, the room left
by the first five years, up to half the annual cap from 1 July 2026) is left
to the worker's tax return: the sources searched set no rule for the
withholding agent, so the run deducts within the ordinary cap alone. The
membership conditions a CCNL sets on its fund are CCNL data, recorded per
CCNL until encoded (e.g. `multiservizi_pension_membership_eligibility`). Fondapi on tessile PMI and metalmeccanico PMI computes on the contractual
minimum too; its base also counts the EDR (and, for the metalmeccanico, the
indennita di funzione of the quadri and the elemento of the 8th and 9th
categories), which the bundle pay lacks: an enrolled run has the open
limitation `fondapi_base_elements` and is not payable.

A fund can raise the employer rate with the rate the worker chooses
(`EmployerFund.employer_rate_tiers`): Fondapi on the chemical PMI pays
1.66% on the TFR base, 2.00% once the worker contributes at least 1.60%
(minimum 1.06%).

A fund due on the twelve monthly payments alone has
`EmployerFund.extra_months` false: an extra-month run of an enrolled worker
has a zero base. Byblos on the CCNL Esercizi cinematografici (art. 43: 1%
employer and 1% employee "per 12 mensilità annue") is one.

Byblos on the CCNL grafici editoriali pays the employer 1.9% of the TFR base
(the retribuzione contrattuale annua), 1.4% for a holder of the Elemento di
Raccordo Contrattuale (`EmployerFund.erc_holder_rate`), whose employer rate
the renewal of 19 January 2021 did not raise. State the annual ERC in
`Employment.erc_amount`, zero when the worker has none; an employment
started after December 2020 has none. Left `None` otherwise, an enrolled run
uses 1.9% and has the issue `pension_fund_erc_unknown`. The
same amount is paid with the tredicesima (see the extra months in the
engine overview).

Previambiente, on the CCNL Servizi Ambientali (art. 65 lett. A), computes
2.033% employer and at least 1.30% employee on a conventional base
(`contribution_base` `conventional`): the base pay of the level at 1
January 1997, its contingenza and one scatto. The CCNL tables give it for
the levels before the classification of 1 February 2026 only, so the
enrolment states it in `PensionFundEnrolment.conventional_base`; left
`None`, the rates are left out with the issue
`pension_fund_conventional_base_unknown`. A higher employee rate goes on the
TFR base. An enrolled worker adds 22 EUR a month (30.50 EUR from January
2027, `EmployerFund.enrolled_monthly`); every member owes the 5 EUR
insurance, and a worker not enrolled on a permanent contract or an
apprenticeship 10 EUR more (`ContractualFundContribution.not_enrolled_monthly`,
`permanent_only`), on 12 monthly payments. A month without pay owes nothing
of c. 5 (`paid_month_only`); a month paid in part has the open limitation
`fund_paid_month`. A new hire may convert the seniority increments into
contributions (lett. A) bis, `PensionFundEnrolment.seniority_to_fund`): the
pay holds no increment, and the employer pays the fund the amount of each
increment matured, at most 10 (`EmployerFund.seniority_conversion`: the
increment x 1.10 x 14 / 12, 50.27 EUR for a quadro), on 12 monthly
payments. A worker already in service states the date of the request in
`PensionFundEnrolment.seniority_converted_on`: the increments matured by
then stay in the pay, frozen, and only the later ones are converted (c. 6).

A worker who confers the TFR alone states `employee_rate` zero (with
`tfr_to_fund`): neither side contributes, the TFR goes to the fund, and a
contractual contribution owed to a worker not enrolled voluntarily is owed
(Previambiente art. 65 c. 12: 15 EUR). A public employee cannot: Perseo
Sirio and Espero allow it to the private employees alone.

Perseo Sirio, on the CCNLs of the public administrations, pays 1% employer
and at least 1% employee of the TFR base. The TFR a public employee confers
is not paid to the fund: INPS Gestione Dipendenti Pubblici accrues it
notionally and pays it at the termination: with
`Employment.public_end_of_service` `tfr_inps` the run posts no TFR, and the
pension decision records `tfr_to_fund` as `notional`. The 1.5%
of an optant is notional too and not computed. Fondo Scuola Espero, on the
school CCNL and for the dirigenti scolastici, works the same way (1% + 1%,
the 1.2% of an optant notional); the dirigenza Istruzione e Ricerca holds
both funds and the enrolment names one.

Cometa computes on the contractual minimum of the level
(`contribution_base` `contractual_minimum`, the base salary of the pay
chain): employer 2%, employee at least 1.2%. A higher employee rate goes on
the TFR base (`employee_base_above_minimum`). A member enrolled after 5
February 2021 before turning 35 has an employer rate of 2.2%: state it in
`PensionFundEnrolment.young_member`. Left `None`, the run uses 2% and has
the issue `pension_fund_young_member_unknown`. The 40% TFR quota of a worker
employed before 28 April 1993 is `tfr_share` 0.4.

```python
--8<-- "docs/examples/pension_fund/example.py"
```

**API reference:** [`Employment`](../api/ccnl_engine.md),
[`WorkerCategory`](../api/inputs.md)
