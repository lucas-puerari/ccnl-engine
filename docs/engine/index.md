# Engine

The engine takes a payroll scenario (the employment, the employer, the facts
of the run and the applicable rules) and returns a fully itemised
`PeriodResult`. It is a pure
function: given the same inputs and the same knowledge base version, it always
produces the same output.

## Entry point: `PayrollEngine`

Construct the engine with `PayrollEngine.bundled()` and call
`calculate_period()` for a single pay run or `calculate_competence_year()` for a full
year:

```python
from datetime import date

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.inputs import Permanent

engine = PayrollEngine.bundled()
employment = Employment(
    ccnl_id="metalmeccanico-federmeccanica",
    level_code="C3",
    contract_type=Permanent(),
)
employer = EmployerProfile(headcount=Headcount(50))

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=employment,
        employer=employer,
    )
)
print(result.is_payable, [blocker.code.value for blocker in result.blockers])
print(result.period_gross)
print(result.period_net)
```

To add period-specific events (overtime, absences, benefits), pass them in
the `PeriodFacts` of the run:

```python
from decimal import Decimal

from ccnl_engine import PeriodFacts
from ccnl_engine.events import OvertimeEvent

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=employment,
        employer=employer,
        facts=PeriodFacts(
            events=(
                OvertimeEvent(
                    event_date=date(2026, 1, 10),
                    hours=Decimal(8),
                    hourly_rate=...,
                    # multiplier omitted: 1 + the CCNL weekday band
                ),
            ),
        ),
    )
)
```

`calculate_period()` returns a `PeriodResult` with its assurance, issues, decisions,
gross, net, pay items, the closing state and a full ledger of every
accounting entry. See [API: `ccnl_engine`](../api/ccnl_engine.md).

## Tax year and payment date

`payment_date` is required on every `PeriodInput`. It selects the tax year
of the run (TUIR art. 51 c. 1, `TaxYearPolicy`), while the run year and month
keep selecting the contractual values (salary table, seniority, allowances):

| Payment of a December 2026 run | Tax year | Rule |
|---|---|---|
| any day of December 2026 | 2026 | cash |
| 1 to 12 January 2027 | 2026 | *cassa allargata* |
| 13 January 2027 or later in 2027 | 2027 | cash |
| June 2028 | 2028 | cash |

- The 12 January extension covers only runs of the previous year: December
  2025 paid on 10 January 2027 belongs to 2027.
- A payment before the first day of the run month raises `InvalidInputError`.
- There is no upper bound on the payment date. Separate taxation of arrears
  (TUIR art. 17) is not modelled.
- The tax tables, INPS rates, surtax tables and year-to-date state are those
  of the attributed tax year. The bundle ships 2026 and provisional 2027
  tables (`ccnl_engine.catalog.supported_tax_years()`). The 2027 sources
  are not published yet: the bundle carries the 2026 values forward.
  A run using them, including a December 2026 paid after 12 January 2027,
  is not payable (`provisional_ruleset` or `provisional_inps_ruleset`).
  Any other tax year raises `UnsupportedTaxYearError`.
- A CCNL rule the run needs with no value on the competence date (the date
  precedes the first tranche of the bundle, or falls in a gap the data
  declares, such as the seniority amounts of `grafica-editoria-aieg` before
  July 2026) raises `MissingRuleError` with the CCNL (`ruleset`), the
  `feature`, the date (`as_of`), the declared `gap_kind` and a
  `remediation`. A rule is read only when it pays something: a worker with
  no seniority increment due is computed even where the increment amounts
  are missing.
- `opening_state.tax_year`, when set, must match the attributed tax year: a
  December 2026 run paid on 13 January 2027 does not close into the 2026
  state and raises `InvalidInputError`. Open the new year with
  `PayrollEngine.close_tax_year()` on the closing state of the last run of
  the previous year: it resets the tax cash state and carries the
  obligations, such as an installment recovery, and the competence runs
  already closed. See
  [Payroll state and the year change](payroll-state.md).
- `opening_state` holds the history of the employment: the zero state is
  the fact only for the first run of an employment whose start is stated,
  and the INPS base of the worker's other employments is a fact too; a run
  without them is not payable. See
  [Opening state and imported balances](opening-state.md).

## Full year: `calculate_competence_year()`

`calculate_competence_year()` runs every payslip of a competence year. The
calendar is derived from the CCNL `additional_months`: tredicesima in
December and, when granted, quattordicesima in June. The runs follow from
that calendar; the IRPEF withholding schedule follows from the payments
actually made in each tax year, so a December paid after 12 January settles
the conguaglio of the year on its tredicesima and opens the next tax year
(see [Payroll state](payroll-state.md#competence-and-tax-year-plans)).
`calculate_tax_year(TaxYearPlan(...))` computes every payment of one tax
year instead, late payments of an earlier competence year included.

```python
from ccnl_engine import CompetenceYearPlan

commercio = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
)
year = engine.calculate_competence_year(
    CompetenceYearPlan(year=2026, employment=commercio, employer=employer)
)
print(len(year.period_results))  # 14: 12 regular runs, tredicesima, quattordicesima
```

Each run takes its `PeriodFacts` from `CompetenceYearPlan.periods`, keyed by month
(1-12, the regular run of that month) or by run id (for example
`"2026-12-thirteenth"`), and otherwise from `default_facts`. An entry replaces
`default_facts` for its run, so repeat the region and the family in it, for
example with `dataclasses.replace(default_facts, events=...)`.
`default_facts` must carry no event. Naming a run twice (by month and by run
id) raises `InvalidInputError`. `year.closing_state` is the state after the
last run; `year.next_opening_state` opens the next competence year.

A different calendar is accepted only as a `CalendarOverride` with a
`CalendarOverrideReason` and a non-blank note. The override is checked
against the CCNL calendar and raises `InvalidInputError` when a rule fails:

| Reason | Allowed | Rejected |
|---|---|---|
| `PAYMENT_MONTH` | another payment month, e.g. quattordicesima in July, where the CCNL names no accrual period; where it does (July to June), move the day with `payment_dates` | any change of the extra months or their fractions; a month other than the last of the accrual period |
| `MORE_FAVOURABLE_TREATMENT` (art. 2077 c.c.) | adding an extra month or raising a fraction | an override that grants nothing more |

No reason allows dropping or lowering an extra month the CCNL grants. Every
extra month must accrue over the 12 months ending in its payment month
(`accrual_window_start_month == payment_month % 12 + 1`, which
`WorkCalendar.from_additional_months` sets): any other window pays a
full-year worker less than the fraction, so a tredicesima stays in December. Paying
the ratei monthly (mensilizzazione) is not supported: the engine does not
pay ratei inside regular runs. The effective calendar and the override are
returned on the year result as `calendar` and `calendar_override`.

Every run is paid on `payment_day` of its own month, 28 by default; any day
from 1 to 28 is accepted, another raises `InvalidInputError`. A
quattordicesima whose day the CCNL fixes (`parameters.fourteenth_payment_day`)
is paid on that day unless the plan overrides the calendar: the Commercio
quattordicesima of June is paid on 1 July (CCNL Terziario art. 221).
`payment_dates` names the date of a run, keyed like `periods`: an employer
that pays in arrears pays each month on the 10th of the next one and may pay
the extra months before the salary of their month. A date before the first
day of its run month, or of a run the year does not compute, is rejected.

```python
tenth = engine.calculate_competence_year(
    CompetenceYearPlan(year=2026, employment=commercio, employer=employer, payment_day=10)
)
print(tenth.period_results[0].payment_date)  # 2026-01-10
```

### Changes during the year

`CompetenceYearPlan.employment_changes` lists the changes of level, weekly
hours or category of the year, each an `EmploymentChange` from the first day
of a month, in date order. The runs of a month price the employment in force
on its first day. The extra months are paid on the pay in force when they are
paid (the "retribuzione in atto" of the CCNLs), so a promotion raises the
whole rateo; a change of hours does not: each stretch of the rateo is paid at
the hours it was accrued at. A change of level is recorded on the seniority
as its last promotion, for a CCNL that reprices the earlier increments only
at the next one, and the return to the level it left takes it away
([Pay components](pay-components.md)).

```python
from datetime import date
from decimal import Decimal

from ccnl_engine.inputs import EmploymentChange, WeeklyHours

changes = (
    EmploymentChange(date(2026, 7, 1), weekly_hours=WeeklyHours(Decimal(20))),
)
```

A change on another day, outside the year or outside the employment period is
rejected; a change of the day of hire belongs on the employment itself.

### Employment period

`Employment.employment_period` selects the runs of the year and pays a month
covered in part by the daily quota of its employed days: see
[Employment period](employment-period.md).

## Computation chain

`calculate_period()` runs one fixed sequence
(`ccnl_engine.period.services.calculate_period`); the year calculations
call it once per run, in payment order:

```
1. build_context: normalise the request into the context of the run
   (CCNL ruleset and level, competence and tax year, monthly pay of the
   level after apprenticeship and part time, opening state)
   ↓
2. run_events: post every event of PeriodFacts.events and the settlements
   of the run (extra-month ratei, renewal, contractual funds, leave taken,
   Sunday holidays, ...). Each event adds a pay item and a ledger entry,
   and its share of the INPS, TFR and IRPEF bases:
     OvertimeEvent, night, holiday, shift   → CASH_EARNINGS, bases up
     AbsenceEvent (unpaid)                  → EMPLOYEE_DEDUCTIONS, bases down
     sickness, maternity, injury, leave     → the paid share of the days,
                                              INPS indemnity, CCNL top-up
     bonus, arrears, una tantum             → ordinary, substitute or
                                              separate taxation
   ↓
3. run_amounts: on the monthly pay plus the event bases, INPS minimum base
   and IVS ceiling, employee and employer contributions, TFR accrual,
   taxable income, IRPEF (bracket tax, work-income deduction, Art. 12
   family deductions, trattamento integrativo; at the conguaglio the
   income of other withholding agents and the Art. 15 deductions), surtax,
   then the contribution exemptions
   ↓
4. run_accruals, run_tfr_settlement, run_employer_charges: accruals of a
   run without hours worked, the TFR settled at the termination, the
   INAIL premium on the contribution base
   ↓
5. run_decisions, run_credits: the decisions of the run; the somma esente
   and the recoveries carried into the year
   ↓
6. post_run: withholding capped to the pay left, deferred IRPEF, the
   730-4 lines, and last the personal withholdings on the net
   ↓
7. assemble_result: period_gross (cash earnings), period_net, employer
   cost, unpaid_absence_deduction, closing state, issues, decisions,
   capability report, rulesets; every reconciliation invariant is checked
```

The events are part of the run: an overtime hour raises the gross, the
contributions, the tax and the employer cost of the same result, and an
unpaid absence lowers them, in the ledger entries and in the totals.
Steps 3 and 6 are fiscal: see [Fiscal](fiscal.md) for the IRPEF flow and
the [Art. 15 deductions](fiscal-adjustments.md#art-15-deductions-at-the-conguaglio)
the conguaglio takes (medical expenses and premiums of letter f). The
events and their treatment are in [Work rules](work-rules.md).

## Input types

| Type | What it describes |
|---|---|
| `PeriodInput` | One run: `PayrollRun`, payment date, employment, employer, facts of the run, prior-year facts, opening state |
| `CompetenceYearPlan` | Every run of a competence year: employment, employer, prior-year facts, `periods` and `default_facts`, calendar override, payment day and `payment_dates`, employment changes, opening state |
| `TaxYearPlan` | Every payment of a tax year: the competence years whose runs are paid in it and the opening state |
| `OpeningBalances` | Totals, payments, competence runs and INPS bases of another provider, imported with `engine.import_opening_balances()` |
| `Employment` | CCNL slug, level, contract type, category, `EmploymentPeriod`, `WeeklyHours`, `SeniorityFact`, roles, `ContributionHistory` and sector; impossible values are rejected on construction |
| `EmployerProfile` | The employer: its `Headcount` (required, at least 1) selects the INPS rate tier; `activity` feeds the L. 199/2025 c. 18 exclusion |
| `PriorYearTaxFacts` | Prior-year employment income and written waivers, declared once and read by every substitute-tax regime |
| `CurrentYearTaxFacts` | Income of the tax year beyond this employment (other employers, other income, main dwelling excluded), its date and quality; read by the Art. 12 family deductions on `PeriodInput.current_year`, `CompetenceYearPlan.current_year` or `TaxYearPlan.current_year` |
| `PeriodFacts` | Events, contributable hours, region and Belfiore code, family composition of one run |
| `PayrollRun` | The pay run: year, month, and run kind (regular / thirteenth / fourteenth) |
| `FamilyComposition` | Dependent spouse, children and ascendants (Art. 12 TUIR), each with its dependency interval and its conditions (`None` unknown, never met); `sole_parent` for the first-child rule |
| `OvertimeEvent` | Overtime hours for a specific date |
| `AbsenceEvent` | Unpaid absence in the period; `suspends_accrual` also stops the extra-month ratei |
| `SicknessEpisode` | Sickness episode; the engine pays its days in each month it touches |
| `MaternityLeaveEvent` | Maternity leave; the engine pays its days in each month it touches |
| `WorkInjuryEvent` | Inability after a work injury; the engine pays its days in each month it touches |
| `SickLeaveEvent` | Sick pay computed by the caller: an override, never payable |
| `FringeEvent` | Fringe-benefit value; the annual threshold follows the children of `PeriodFacts.family_composition` |
| `WelfareEvent` | Welfare benefit annual amount |
| `BonusEvent` | Bonus amount and kind (ordinary, PdR, contract renewal with its signing date) |

Full type reference: [API: `ccnl_engine`](../api/ccnl_engine.md).

## Output: `PeriodResult`

The result contains every gross, net, and cost component. Key fields:

```python
result.is_payable           # whether the amounts can be paid as computed
result.blockers             # every reason they cannot: code, feature, detail
result.assurance            # calculation, coverage, evidence, rulesets, mode, payability
result.rulesets             # rulesets read, with id, hash, kind and readiness
result.mode                 # simulation (default) or operational
result.issues               # conditions that lowered the calculation axis
result.decisions            # what each capability decided, with its inputs
result.period_gross         # gross entitlement for the period (before absence deductions)
result.period_net           # net pay for this period
result.period_employer_cost # total employer cost (gross + contributions + TFR accrual)
result.unpaid_absence_deduction  # wages withheld for unpaid absences
result.closing_state        # accrual and tax cash state: opening_state of the next run
result.pay_items            # all pay items produced
result.ledger_entries       # full accounting ledger
result.capability_report    # what the run executed against the capability registry
result.payslip_lines(voci)  # the cedolino: one line per earning or deduction
result.progressives         # progressivi: tax year, INPS base, TFR, ratei
```

`payslip_lines()` turns the ledger into the lines of the payslip: each
`PayslipLine` has the voce (the provider's code when `voci` maps the engine
code, e.g. `{"base_salary_earning": "0001"}`), its quantity, unit (hours,
days or units) and unit rate, and the amount in the competenze or the
trattenute column. The competenze less the trattenute are `period_net`, so
the payslip needs no arithmetic of the caller. A statutory line (INPS,
IRPEF, surtax) is keyed by the account it posts to and has no quantity.
Every pay item has the same voce properties (`voce_code`, `unit`,
`voce_quantity`, `rate`, `side`). `progressives` gives the gross, taxable
income, INPS employee contributions, IRPEF and surtax of the tax year and
the INPS base of the competence year, as the run closes them, the TFR the
runs of the competence year accrued with the employer (`tfr_accrued`) and,
for a regular or termination run, the ratei maturati of each extra month by
the end of its month (`extra_months`, one `ExtraMonthProgress` each: the
months of the current window and the share of a monthly pay they are
worth). They are the ratei of the window the run leaves in its closing
state, counted before a payment or the termination takes it out: the
absences that suspend accrual count whether they are in the run, in the
state's earlier runs or, in a year plan, on its other runs.

`CompetenceYearResult` and `TaxYearResult` sum the runs (`annual_gross`,
`annual_net`, `annual_employer_cost`), keep every `PeriodResult` in
`period_results` and expose the combined `assurance` (and `is_payable`,
`blockers`, `rulesets`), the `issues` and `decisions` of their runs, the
`closing_state` of the last run, the payments that settled a conguaglio
(`conguagli`) and the `next_opening_state`. `TaxYearResult` also lists the
`payments` of the tax year and its `conguaglio`. See [Trust: Assurance](../trust/reading-a-result.md) for how the assurance is
derived.

## Guides

| Page | Contents |
|---|---|
| [Employment period](employment-period.md) | Runs of the year, months covered in part |
| [Pay components](pay-components.md) | Part-time, seniority and TFR |
| [Employer funds](pay-components-funds.md) | Contribution exemptions and contractual funds |
| [Second level](second-level.md) | Second-level agreements: elements declared by the caller |
| [Home work](home-work.md) | Workers paid by piecework tariffs, with the percentages of the CCNL |
| [Fiscal](fiscal.md) | IRPEF flow and withholding |
| [Fiscal adjustments](fiscal-adjustments.md) | Family and Art. 15 deductions, contribution bases |
| [Surtax](surtax.md) | Regional and municipal surcharges, their tables and decisions |
| [Tax credits](tax-credits.md) | Ulteriore detrazione and trattamento integrativo decisions |
| [Domestic work](domestic-work.md) | Flat per-hour contributions, non-withholding employer |
| [Work rules](work-rules.md) | Overtime, absence, leave and sickness |
| [Other events](work-rules-events.md) | Maternity, injury, termination, INAIL, unpaid absences |
| [Hours of absence](work-rules-absence-hours.md) | The price of an hour, its limit at the day, and a change of the weekly hours in the month |
| [Leaves of a public employee](work-rules-public-leaves.md) | Maternity, parental leave, marriage, permits and violence leave paid by the administration |
| [Events with their own tax](work-rules-taxed-events.md) | Fringe benefits, substitute taxes, renewal arrears |
| [Next-year state](payroll-state-next-year.md) | Carryovers, garnishments and ledger |
