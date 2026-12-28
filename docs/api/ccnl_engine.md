# `ccnl_engine`

The package root holds the common path: the facade, the request and plan
types, the results the facade returns, the errors and the versions. Every
other public name lives in one of the four namespaces: see
[API reference](index.md).

## Entry point

::: ccnl_engine.PayrollEngine
    options:
      inherited_members: true

## Modes

`PayrollEngine.bundled(mode=...)` selects `simulation` or `operational`; see
[reading a result](../trust/reading-a-result.md#simulation-and-operational-modes).

## Requests and plans

Start with `calculate_period(PeriodInput(...))` for one run. For a competence year use `calculate_competence_year(CompetenceYearPlan(...))`; for payments in one tax year use `calculate_tax_year(TaxYearPlan(...))`. Import balances from a previous payroll provider with `import_opening_balances(OpeningBalances(...))`. Follow [Get started](../getting-started/index.md#calculate-one-month) for a complete period request.

The request models group facts by owner:

| Model | Holds |
|---|---|
| `Employment` | CCNL slug, level, contract type, category, `EmploymentPeriod`, weekly and full-time `WeeklyHours` (Decimal, e.g. `37.5`), `WorkPattern` (vertical or mixed part time), `SeniorityFact`, roles, `ContributionHistory` (IVS massimale eligibility), sector (`None` means unknown), `PensionFundEnrolment` or `NoPensionFund` (`None` means unknown) |
| `EmployerProfile` | `Headcount` (required, no size is assumed) and activity (`None` means unknown) |
| `PriorYearTaxFacts` | prior-year employment income and the regimes waived in writing, read by every substitute-tax regime and the PdR |
| `CurrentYearTaxFacts` | income of the tax year beyond this employment, the main dwelling excluded, with its date and `IncomeEstimateQuality`; the Art. 12 family deductions add it to the employment income (`None` means unknown, a blocker when a dependent is entitled) |
| `PeriodFacts` | events, contributable hours, region and Belfiore code, family composition, dependent children of one run |

The other facts these types take are in [`ccnl_engine.inputs`](inputs.md),
the work events in [`ccnl_engine.events`](events.md).

::: ccnl_engine.PeriodInput

::: ccnl_engine.PeriodFacts

::: ccnl_engine.PayrollRun

::: ccnl_engine.Employment

::: ccnl_engine.EmployerProfile

::: ccnl_engine.Headcount

::: ccnl_engine.CompetenceYearPlan

::: ccnl_engine.TaxYearPlan

A `TaxYearPlan.current_year` declaration supplies the cash-year tax facts.
For a late payment, the INPS base still comes from the declaration on the
competence-year plan (or its opening state); a cash-year declaration does not
replace a different competence year's base. A same-year declaration supplies
both axes. January payments use the payment month for surtax installments.

Both annual APIs require competence-month order across payment dates,
including payments from different tax years and runs already closed in the
opening state. Equal dates use run order. An inverted plan raises
`InvalidInputError` before the first payslip is calculated; see
[Annual payment order](../engine/integration.md#annual-payment-order).

## Year calendar

`CompetenceYearPlan` derives the calendar from the CCNL when `calendar_override` is
omitted. A different calendar is accepted only as a validated
`CalendarOverride`.

## Results

What a result says about its own reliability (assurance, blockers,
decisions, the capability report) is described in
[`ccnl_engine.results`](results.md).

::: ccnl_engine.PeriodResult

::: ccnl_engine.CompetenceYearResult

::: ccnl_engine.TaxYearResult

The assurance of a competence or tax year is incremental: `assurance`,
`is_payable`, `blockers` and `rulesets` assess the payments computed by the
call, listed in `coverage.assessed`. A payment the opening state already
closed (a resumed or retried plan, a late December carried in from the
previous competence year) is vouched for by the result of the call that
computed it. A call that computed no payment assessed nothing: it is not
payable, with `missing` evidence and a `rule_source_weak` blocker (and in
`operational` mode a `ruleset_not_production` blocker).

The totals (`annual_gross`, `annual_net`, `annual_employer_cost`) sum the
payments in `coverage.assessed` only, never the progressives of the
opening state. `coverage.closed` lists the payments the opening state had
already closed, `coverage.uncovered` the runs the bundle does not cover,
and `coverage.is_partial` is `True` when either is not empty or nothing was
computed: a plan resumed after May sums June onwards.

A competence or tax year does not compute a run whose effective level has
no base salary in the bundle on its competence date. Coverage reads the
same level and seniority terms as the payslip, including both levels of a
promotion inside a month. The run is listed in
`uncovered_runs` as an `UncoveredRun` (its `payment`, the fields of the
`MissingRuleError` it would raise, and that error as `error`) and adds a `run_not_computed` blocker
whose `detail` is the run id; the other runs are computed on a withholding
schedule without it, so the year is partial and not payable. The runs after
it and the conguaglio of the year have a `missing_fact opening_state`
blocker, and their closing states keep it in `PeriodState.uncomputed_runs`
(see [Opening state](../engine/opening-state.md)). A year in
which no run has a base salary raises the `MissingRuleError` of its first
run.

A key of `CompetenceYearPlan.periods` or `payment_dates` that names a run
the year does not compute (an adjustment or an extra month its calendar
lacks, a month outside the employment) raises `InvalidInputError` with
the field before any run is computed: its facts would count toward the
ratei of the year without any payslip applying their pay items.

## Errors

Every error is exported at the root: see [Errors](errors.md).

## Versions

::: ccnl_engine.engine_version

::: ccnl_engine.bundle_version
