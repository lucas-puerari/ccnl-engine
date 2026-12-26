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

### Hours of each day, vertical and mixed part time

`Employment.work_pattern` states how the hours are spread, as a
`WorkPattern`. Hours on every day of the full-time week (five, unless
`full_time_week_days` states six) are a horizontal part time; hours on fewer
days, or `months`, are a vertical or mixed one:

- `weekday_hours`: the hours of the seven days of the week, Monday first,
  e.g. 8 hours Monday to Wednesday. They must sum to `weekly_hours`, which
  stays the single source of the part-time ratio: 24 hours on three days
  pay the same month as 24 hours on five. `weekly_hours` left `None` is
  their sum (4, 4, 4, 4, 4, 0, 0: 20 hours); the months alone state no
  hours.
- `months`: the calendar months worked, e.g. `frozenset(range(1, 7))` for a
  vertical part time from January to June. `weekly_hours` is then the week of
  the months worked (40 for a full week), never the average of the year: the
  average with the months cuts the pay and the leave twice.

In a month outside `months` the regular or termination run posts no
monthly pay: its `base_salary` decision has the reason
`vertical_part_time_month_not_worked` and the input `month_worked=false`,
the INPS minimum reason is `month_not_worked`, no contractual fund amount
of the month is owed (a health fund still is: see
[Employer funds](pay-components-funds.md)), and the engine computes no sick
pay on the month (an
amount the caller states on a `SickLeaveEvent` is still paid). The months not worked accrue no
extra-month rateo: a worker of January to June is paid half a tredicesima,
on the pay of the payment month. The withholding projection of the
upcoming runs counts those months at zero.

A change of hours stated in a plan (`EmploymentChange`, also inside a
month and with months not worked) pays each rateo at the hours of the
month it accrued in, the ratei settled at a termination included; a month
not worked owes a health fund its amount without withholding the
worker's share (`contractual_fund_share_not_withheld`).

Not modelled: a partial month (hire, termination, unpaid absence) is
prorated on the CCNL daily quotas of the calendar, not on the days of
`weekday_hours`; hours that vary from month to month without a stated
change (an elastic clause); the art. 13 TUIR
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
allowance out and has a `missing_fact` blocker for `roles`.

The category `QUADRO` stated on `Employment.category` holds the role `quadro`
by itself: it is the same fact (L. 190/1985), stated once. The allowance is
paid with `roles=None` and with an empty set too, and the blocker stays only
when the level also asks for other roles. Two limits:

- the category a level fixes does not count, only the one stated: a level
  reserved to the quadri may hold a worker without the allowance;
- the role `quadro` with another stated category is a contradiction and raises
  `InvalidInputError`.

No other category unlocks a role allowance.

A role also selects a CCNL supplement band reserved to it (Turismo
`qualifica_notturna`; Terziario `impianto_carburante_autostradale`): with
such a band and `roles=None`, the supplement is not derived.

### Average shift premium

The premium of a shift is paid by its event. A CCNL may also put the average
of the cycle in the pay of the days not worked (`work_rules.shift_averages`;
Chimica art. 10): the monthly pay at the rate of the role in
`Employment.roles`, 18% for `turno_3x7`, enters the tredicesima, each day of
ferie taken, each holiday of Monday to Friday without a `HolidayWorkEvent`, the
holidays on a Sunday, the sickness, the injury, the maternity, the ferie left at
the end and the notice indemnity of a worker on shifts when the employment ends.
D1 at 2,420.26 has 435.65 in the tredicesima and 19.92 a day of ferie. The
permits by the hour do not hold it; the TFR of a sickness, an injury or a
maternity does. The cycle rotates evenly. A worker on shifts for part of the year states `PeriodFacts.thirteenth_shift_months`; without
it every matured month counts, with a `thirteenth_shift_months_unknown` notice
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

## Tasks entrusted to a porter (Proprietari di fabbricati)

Arts. 115 and 118 pay a porter for what the building has beyond the salary:
lifts, stairs, rooms, courtyards, boilers, mail, keys, waste.
`Employment.assigned_tasks` states the units of each task in the month, by the
codes of `parameters.task_allowances`; the CCNL gives the amount of the level:

```python
from decimal import Decimal

assigned_tasks = {
    "lifts": Decimal(2),
    "cadastral_rooms": Decimal(84),  # all of them: 50 are in the salary
    "sums_collected": Decimal("12500.00"),  # euros of the month: 0.50%
}
```

- A stated mapping is complete: a task it does not name is not entrusted.
  `None` pays none and gives the notice `assigned_tasks_unstated`.
- The on-call duty (art. 46) is part of the full-time contract: a full-time A2,
  A4, A7 or A9 is paid `on_call` (€12.52) with the notice
  `assigned_task_by_default`, unless the mapping states it as 0.
- A task the CCNL does not pay at the level, an unknown code, or two tasks that
  exclude each other raise `InvalidInputError`.
- Remove from `Employment.individual_elements` an allowance stated here, or it
  is paid twice. A run that pays both gives a notice.
- `yard_square_metres` and `green_square_metres` take the whole area: above 300
  and 100 square metres all of it is paid.
- The boilers are paid in the season only: state them run by run. 2 units are
  two boilers in the same room (+50%); on two in different rooms the text is
  silent.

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
before the plan. Two promotions with no increment between them keep the amount
of the first level: the plan records the chain, and `SeniorityPromotion.earlier`
states it. Multiservizi art. 22 keeps each increment at the level and at the pay
table of the month it matured in. Federmeccanica art. 6, Confapi art. 41 and Studi art. 134
reprice at once, as a CCNL without the clause does.

A worker put on the duties of a higher level for some days goes back to the
level of the contract. The change that returns to a level the worker held
before takes the promotion away: the increments are again those of that level,
at its amounts, and one that matures in the meantime or after matures on its
date. During the stretch the rule of the CCNL on a promotion applies. A
promotion for good followed, in the same plan, by a return for good to the old
level is read the same way: state the amount kept, if any, in
`SeniorityFact.earned`.
A plan holds one year: when the worker is at the higher level on 1 January, state
the first day of those duties as `SeniorityFact.promotion`, or the return in the
new year keeps the amounts of the higher level. The non-blocking
`seniority_kept_from_higher_level` notice names it whenever a worker with
increments is paid at the amounts of a higher level left.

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
  `seniority` without a category, the increments that *operai* and
  *impiegati* share are paid (none is due yet, for example). When they
  differ they are left out and the run is `incomplete` with issue
  `seniority_category_unknown`, which names `Employment.category`.

## TFR

Each run accrues the TFR quota of art. 2120 c.c. (the TFR base over 13.5),
less the 0.50% additional IVS of L. 297/1982 art. 3 c. 16 where the sector
deducts it (an apprentice owes none: INPS circ. 70/2007, note 5). Two facts
of `Employment` decide where it goes and how the fund grows.

### Variable pay of the days away

In a sickness, an injury, a maternity or a compulsory paternity leave the base holds
"l'equivalente della retribuzione a cui il lavoratore avrebbe avuto diritto in caso di
normale svolgimento del rapporto di lavoro" (art. 2120 c. 3 c.c.; D.Lgs. 151/2001 art.
29 for the paternity). The fixed pay of the days stays in it, and the run adds their
share of the average commissions (`CommissionFacts.twelve_month_average`), of the
average shift premiums (`PeriodFacts.shift_premium_average`) and of the part of an
agreed diaria that is pay (`PeriodFacts.agreed_diaria_average`), by the units deducted
over the divisor of the CCNL, and the [average
piecework](work-rules-sickness.md#piecework-of-the-days-away).

| Absence | Average in the TFR base | Why |
| --- | --- | --- |
| Sickness, waiting days included, paid or not | yes | art. 2110 c.c. |
| Sickness past the comporto, the employment going on | yes | the cause is still the illness, and c. 3 sets no end; the other reading, that the protection of art. 2110 ends with the comporto, would take out the fixed pay too |
| Injury, maternity | yes | art. 2110 c.c. |
| Compulsory paternity leave | yes | "Il trattamento economico e normativo è determinato ai sensi dell'articolo 22, commi da 2 a 7, e dell'articolo 23" (D.Lgs. 151/2001 art. 29 c. 1) |
| Gender-violence leave | yes | its own law (D.Lgs. 80/2015 art. 24 c. 4) |
| Parental leave, unpaid absence, unpaid leave asked after the comporto (Commercio art. 196) | no | no cause of art. 2110 c.c., or an "aspettativa non retribuita"; the fixed pay is out too |
| Permits of L. 104/1992, recall to arms | no | no cause of art. 2110 c.c.: the permits keep the fixed pay in, the recall is of the "normale retribuzione" (Commercio art. 182) |

The monthly minimum of a worker paid by commission (`work_rules.commission_guarantee`)
counts the average commissions of the days away as paid, but not on a day whose pay
holds none: a waiting day or a day past the comporto nobody pays, a day the insurer
alone pays on the fixed pay of the run (no `inps_base`, `maternity_base_pay` or
`paternity_base_pay`). A day paid at 75% or 60% counts whole. The TFR base holds the
average of every day of a suspension, so there all of them reduce the minimum: the part
paid for the days left out is the allowance `commission_guarantee_absence`, outside the
TFR.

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
| `revalued` | Fund of the year before stated, December index bundled (at a termination, the index of the last month counted) | Revaluation; `substitute_tax` and `net_revaluation` in the inputs, `worker_substitute_tax` for a household |
| `no_opening_fund` | A zero fund, or `tfr_fund=None` on an employment that starts in the year | `0` |
| `required_fact_missing` | `tfr_fund=None` on an employment that started before the year or is not tracked | `None`, `missing_fact` `tfr_fund` |
| `fund_of_another_year` | `tfr_fund.year` is not the year before the run | `None`, `missing_fact` `tfr_fund` |
| `price_index_not_published` | The bundle has no December index of the year, or at a termination no index of the last month counted, or none of the month of an advance | `None` |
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
lett. a and 19 c. 1 TUIR, text in force until 31 December 2026). A run
states it once, dated on `EmploymentPeriod.ended_on` even when it is paid
later; a second copy, a date other than the end or an open employment are
refused, so the same TFR is never paid twice. Overtime, absences and the
other events of a day of work dated outside the employment are refused
too:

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

An employer that is not a withholding agent (a household) withholds no
separate tax: the second decision is `not_withholding_agent` with a nil
amount and asks for no fact of the tax. It charges no 17% to the
revaluations either. Art. 11 c. 4 D.Lgs. 47/2000: "Se il trattamento di fine
rapporto è corrisposto da soggetti diversi da quelli indicati nei predetti
articoli, l'imposta sostitutiva di cui al comma 3 è complessivamente
liquidata dal soggetto percettore nella dichiarazione dei redditi del periodo
d'imposta in cui viene corrisposto". The `tfr_revaluation` decision gives the
17% of its revaluation as `worker_substitute_tax`, as information. The worker
also owes that of the earlier years, which the run does not compute.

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

See [employer funds and contribution options](pay-components-funds.md) for the remaining tasks.
### Advance during the employment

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
| An employer that withholds tax | `OutOfScopeError`: the separate taxation of an advance (artt. 17 and 19 c. 4 TUIR) is not modelled |

