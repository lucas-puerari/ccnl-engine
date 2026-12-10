# Perimeter and tolerance

What an adopter compares when it runs ccnl-engine next to its own payroll:
which amounts the engine owns, which it computes only when the request
states a fact, which the adopter adds, and how close two amounts must be
to count as the same. A comparison that ignores this page reports
differences that are not errors, or hides errors as rounding.

## What the engine owns

The eight totals of the definition of done (see
[Validation packets](validation-packet.md)): base salary, gross, employee
and employer contributions, tax, net, TFR accrual and employer cost, each
with the perimeter its packet output states.
`ccnl_engine.results.compare_totals` reads them from the ledger of a run:

| Total | Read from |
|---|---|
| `base_salary` | The base salary pay items of the tables |
| `gross` | `period_gross`: the cash earnings |
| `employee_contributions` | The employee contributions account |
| `employer_contributions` | The whole employer contributions account: INPS, and on the runs that post them the INAIL premium, the NASpI dismissal contribution and the solidarity share of a contractual fund, net of the exemptions |
| `tax` | IRPEF, surtax, substitute and separate tax withheld, less the IRPEF and surtax refunded |
| `net` | `period_net` |
| `tfr` | The TFR accrued in the company, to the pension fund and to the Fondo Tesoreria |
| `employer_cost` | `period_employer_cost` |

## What the engine computes on a stated fact

These amounts have an active path in the
[capability matrix](../contracts/capability-matrix.md): the engine
includes them when the request states the fact, so a comparison keeps
them in the provider's figures. Taking them out of the provider's totals
counts them twice. Each run records its decision under the capability
named.

| Item (capability) | Fact the request states | Totals it changes | Residual limit |
|---|---|---|---|
| INAIL premium (`inail`) | `EmployerProfile.inail_rate`, per mille; the operai agricoli take the rate the sector sets by law when none is stated | `employer_contributions`, `employer_cost` | Only the premium of the ordinary position, on the INPS base of the run, accrued month by month: the autoliquidazione is not computed |
| Contribution exemptions (`contribution_exemption`) | `Employment.contribution_exemption` (`young`, `women`, `zes`, `mothers` hires), `Employment.mothers_exemption` (IVS share of a mother of three or more), `Employment.type_b_disadvantaged` or `type_b_detainee` (type-B social cooperative, L. 381/1991 art. 4) | The hiring exemptions: `employer_contributions`, `employer_cost`. The mothers' exemption: `employee_contributions`, `tax`, `net`. Type B: both sides of the contributions, `tax`, `net`, `employer_cost` | Other incentives and the measures listed under [Contribution exemptions](../engine/pay-components.md#contribution-exemptions) as not sourced or not modelled |
| Contractual una tantum (`una_tantum`) | Nothing for the installments the CCNL data carry; `Employment.employment_period` settles the months owed, `Employment.una_tantum_reduced_months` where the clause reduces them, `PriorYearTaxFacts.net_income_biennio` for the rate of the share of earlier years | `gross`, both contributions, `tax`, `net`, `tfr`, `employer_cost` | Only the una tantum the data of a CCNL carry (`una_tantum` in its file); without the employment period or the reduced months the decision is incomplete |
| Personal withholdings (`personal_withholdings`) | `Employment.personal_withholdings`: each garnishment, salary assignment or payment delegation notified | `net` only | Two deductions of the same kind share their measure under the open limitation `personal_withholding_same_kind`; nothing is withheld on the TFR of the last run (see [Garnishments and salary assignments](../engine/payroll-state.md#garnishments-and-salary-assignments)) |
| 730-4 settlement (`fiscal_adjustment`) | `Employment.tax_returns`: the lines and installments of each statement, as the statement gives them | Withheld lines: `tax`, `net`. Refunds: `net` only (paid as a credit, outside the `tax` total) | The amounts are the statement's, not recomputed; a refund is paid whole on the first pay (see [Settlement of the 730-4 statement](../engine/fiscal.md#settlement-of-the-730-4-statement)) |
| Income from other withholding agents (`additional_irpef_base`) | `CurrentYearTaxFacts.prior_employers`, one per CU, with the same income also in `other_employment_income` | `tax`, `net`, on the conguaglio run | Only the earlier employments of the year the worker hands the CU of (see [Earlier employments of the year](../engine/fiscal.md#earlier-employments-of-the-year-at-the-conguaglio)) |
| Art. 15 TUIR deductions (`art15_deductions`) | `CurrentYearTaxFacts.art15_expenses`: each charge the employer withheld or paid under an agreement | `tax`, `net`, on the conguaglio run | Only medical expenses (letter c) and premiums (letter f); every other art. 15 charge, and any charge the employer did not withhold or pay, stays with the adopter (see [Art. 15 deductions at the conguaglio](../engine/fiscal.md#art-15-deductions-at-the-conguaglio)) |

A run without `inail_rate` (and without a sector rate) accrues no INAIL
premium and carries a `missing_fact` blocker on the employer cost only:
its net pay stays payable. An employer with no INAIL position states
`InailCoverage.NOT_APPLICABLE`, and its employer cost is complete without
the premium.

## What the adopter adds

The engine does not compute these, or not in the case the row names. A
comparison takes them out of the provider's figures, or adds them to the
engine's, before comparing:

| Item | Effect on the totals |
|---|---|
| INAIL premium of a run whose employer states no rate (`EmployerProfile.inail_rate`; the run has a `missing_fact` blocker on the employer cost) | Employer cost |
| Incentives and exemptions outside `contribution_exemption`, `mothers_exemption` and the type-B social cooperative | Employer contributions, employer cost |
| Supplementary health and bilateral funds of a CCNL whose data do not model them (`parameters.health_funds`; the others are computed, `contractual_funds`) | Gross or net (employee share), employer cost |
| Una tantum of a CCNL whose data do not carry it | Gross, contributions, tax, net, TFR, employer cost |
| Art. 15 TUIR charges other than the medical expenses and the premiums of letter f), and any art. 15 deduction outside the conguaglio | Tax, net |
| Rounding of the net to the euro | Net only |

Company and territorial agreements of the employer are not in that list:
state their elements as `SecondLevelElement` on the employer (see
[Second-level bargaining](../engine/second-level.md)) and the engine pays
them; their amounts rest on the adopter. The provincial tables a CCNL
bundles are read from `PeriodFacts.work_province`.

## Tolerance

| Amount | Tolerance |
|---|---|
| Base salary and fixed allowances of the tables | 0.00 EUR |
| Each line of contributions and tax | 0.01 EUR, with the rounding the packet declares (`half_up_cents`, `half_even_cents`, `truncate_cents`, `whole_euro`) |
| Totals | The sum of the tolerances of their lines |
| Net | Compared before the rounding of the net to the euro |

A difference above the tolerance is an engine bug or an error of the other
output. It is never accepted as rounding or as an "explained variance"
without a cited source and a dated review: the packet records
`explained_difference` only with its explanation, and the review that
closes it (see [Readiness](readiness.md#review-log)).
