# Payroll state and the year change

Every run opens with a `PeriodState` and returns the next one as
`result.closing_state`. Competence and cash are two clocks, so the state
has two parts with different lifetimes:

| Part | Type | Lifetime | Holds |
|---|---|---|---|
| `state.accrual` | `EmploymentAccrualState` | the employment | competence runs closed (`competence_runs`, a tuple of `PayrollRunId` in closing order): the months and extra months of each competence year already paid; the INPS base toward the IVS massimale per competence year (`inps_bases`, see [INPS base by competence](#inps-base-by-competence)); the TFR accrued with the employer per competence year (`tfr_quotas`, `TfrQuotaYtd(year, amount)`), known from `tfr_quotas_known_from` when balances were imported without them, which the [TFR settlement](pay-components.md#settlement-at-the-termination) adds to the fund of the year before |
| `state.cash` | `TaxCashState` | one tax year | payments of the tax year (`payments`, a tuple of `PaymentId`, in payment order), the payment that settled the conguaglio (`conguaglio`), YTD earnings, fringe, tax withheld (with the municipal acconto withheld), trattamento integrativo, somma esente, night/holiday/shift cap, IRPEF and surtax not yet withheld (`shortfall`) |
| `state.cash.obligations` | `EmploymentObligations` | carried from year to year | installment recoveries still running (trattamento integrativo, D.L. 3/2020 art. 1 c. 3; somma esente and ulteriore detrazione, L. 207/2024 art. 1 c. 7) surtax a conguaglio determined, still to withhold (`surtax`), and IRPEF of a conguaglio deferred on the worker's written request (`deferred_shortfall`, art. 23 c. 3 DPR 600/1973) |

`state.tax_year` is a shortcut for `state.cash.tax_year`.

## Within a tax year

Pass the `closing_state` of a run as the `opening_state` of the next run.
`PeriodState.zero()` opens only the first run of an employment whose start
is stated; any other run opened without the history of the employment has a
`missing_fact opening_state` blocker
(see [Opening state](opening-state.md#history-of-the-employment)). A run whose
payment is attributed to another tax year than the state
(see [tax year attribution](index.md)) is rejected with
`InvalidInputError`.

## Competence runs and payments

A run is the competence of a month or an extra month; a payment is the cash
event that settles it. December 2026 paid on 13 January 2027 is a 2026
competence run and a payment of tax year 2027 (TUIR art. 51 c. 1).

- `state.accrual.competence_runs` lists the runs closed over the whole
  employment. `accrual.regular_months(year)` counts the regular months of a
  competence year, at most 12 because a run closes once;
  `accrual.extra_months_paid(year)` lists its tredicesima and
  quattordicesima runs.
- `state.cash.payments` lists the payments of the tax year as `PaymentId`
  (`run_id` and `payment_date`; text form `"2026-12-regular@2027-01-13"`,
  read back with `PaymentId.parse()`). Their number has no maximum: a tax
  year with a late December holds fifteen payments on a CCNL with
  tredicesima and quattordicesima.
  `cash.prior_competence_payments` are the payments of an earlier
  competence year.
- `state.cash.withholding_payments_closed` counts the payments that took an
  IRPEF withholding slot (every run kind but adjustment), with no maximum;
  it is read from `payments`, not stored.
- `state.cash.conguaglio` is the payment that settled the conguaglio of the
  tax year, `None` until then; `cash.is_complete` is true once it is set.

A `PayrollRunId` holds the year and month of the run, its `RunKind` and a
sequence number; its text form is the `run_id` of `PayrollRun`
(`"2026-12-thirteenth"`), and `PayrollRunId.parse()` reads it back. Every
kind closes once per month except an adjustment: a second correction of
the same month is `PayrollRun.adjustment(2026, 12, sequence=2)`, with run id
`"2026-12-adjustment-2"`, and closes once like any run. A period computed
without a `run` closes the regular run of its month.

A run is rejected with `InvalidInputError` before any amount is computed
when:

- its competence run is already closed, in this tax year or an earlier
  one: the accrual state is carried across the year change (feature
  `accrual_state`);
- it is a regular month of a competence year that comes before a regular
  month of the same year already closed, or any run but an adjustment of a
  competence year whose termination run is already closed (feature
  `accrual_state`). The tredicesima and the quattordicesima are not ordered
  against the regular months: their ratei are counted from the employment
  dates, so an employer that pays in arrears may pay the December
  tredicesima before the December salary, or the quattordicesima before a
  July salary paid in August. An adjustment run, which corrects a run
  already closed, is not ordered; runs of different competence years are
  not ordered against each other;
- its payment belongs to another tax year than the state, or is dated
  before the last payment closed in it (feature `tax_cash_state` or
  `tax_year`);
- it is a tredicesima or quattordicesima run, at or after the month the
  employment ends, of an extra month whose ratei the run of that month
  liquidates (feature `payroll_run`; see below).

### Extra months at the termination

An extra month paid after the end of the employment is liquidated on the
run that pays the termination month (its regular run, or a termination run
when the regular is not closed), on the window of the next payment counted
up to the termination date: extra-month earnings `ratei at termination:
n/12`. Chained `calculate_period` runs pay what a competence year pays, and
an extra-month run of a liquidated kind in or after that month is refused.
Two cases block the run instead of settling it: an extra month of the window
already paid by an earlier run of the state is not liquidated again
(`extra_month_paid_before_termination`, the residual is not computed), and
the absences of the earlier months of the window, which can suspend the
accrual, are not in the state (`termination_window_absences_unknown`); a
`CompetenceYearPlan` settles both.

A state is persisted between runs as JSON with
`ccnl_engine.inputs.stored_state_to_json` and read back with
`stored_state_from_json`, as a `StoredState`: the state, its producer and
its migrations. The producer is bound when the state is first stored:
`stored_closing_state(result)` names this engine and the `bundle_version` of
the repository the result read (the injected one, not the installed bundle),
and `stored_imported_state(state)` names the import of another provider's
totals (`StateOrigin.OPENING_BALANCES`, no bundle version). The JSON carries
`PeriodState.SCHEMA_VERSION`, the producer and the migrations. Reading checks
only the schema version: the producer stays as written, for audit, so a
release of the engine or of the bundle does not invalidate the stored
states, and writing a state read back keeps its producer instead of
stamping the running engine and bundle. A JSON of the first envelope, with
`engine_version` and `bundle_version` at the top, reads as a state the
engine produced with those versions. A state of an earlier
schema is brought to the current one, one step per version (an internal
table of migrations), before it is decoded, and the migration is appended
to `StoredState.migrations` with the version of the engine that applied it,
separate from the producer; a schema bump ships
with its step, and a test fails the build when one is missing. Schema 15
added the TFR quotas: a state of schema 14 counted none, so its quotas are
known from the year after its last closed run. A state of a
newer schema than the engine, or older than the first one persisted, is
rejected: it is recomputed, or its totals are imported with
`OpeningBalances`. Each value is tagged with the name of its
type in an explicit internal registry, never with a module path, and
rebuilt through its constructor; any malformed or foreign payload raises
`InvalidInputError`.

Closing is idempotent by payment: the same request on the same opening
state yields the same closing state, and a state that already closed the
payment rejects it, so a retry never counts competence, gross or
withholdings twice. A state built by hand follows the same rules: a
`TaxCashState` needs a `tax_year` when it lists payments, each of that tax
year and of a different run (an extra month once per year, whatever its
month), in payment-date order, with a `conguaglio` that is the last
slot-consuming payment; a `PeriodState` rejects a payment whose
run the accrual state has not closed.

## Leave balances

The competence state carries the leave of the employment
(`EmploymentAccrualState.leave`, a `LeaveAccount`): one `LeaveBalance` per
bucket (`ferie`, `rol`, `ex_festivita`) and year of accrual, with the days
or hours accrued, taken and paid and the residual. The accrual and the
leave taken are kept in twelfths (`accrued_twelfths`, `taken_twelfths`), so
ten months of 26 days are exactly 260 twelfths: the residual is divided and
rounded only when paid. The account is carried across tax years by
`close_tax_year`; the leave of a year is taken before that of the next. The
run that closes the employment settles every balance, so no residual is
paid twice. Balances imported with `OpeningBalances.leave_balances` continue
the chain; leaving it `None` marks the account unknown and the closing run
pays no residual (`missing_fact leave_balances`). A state of schema 14,
written before the leave accrued, reads with the leave unknown.

## Withholding schedule of the tax year

The IRPEF projection and the conguaglio run on a `WithholdingSchedule`: one
slot per payment of the tax year, whatever its competence. Positions are
read by identity, never by count: a slot is paid when `cash.payments` holds
a payment of its run (an extra month matched by kind and year), and a
payment settles the conguaglio (art. 23 c. 3 DPR 600/1973) when it leaves no
other slot unpaid. Before it a payment withholds the IRPEF of its own pay
period (art. 23 c. 2; see [Fiscal](fiscal.md#withholding-of-a-run)); the
trattamento integrativo and the somma esente still divide what is due by
the slots not yet paid, the current one included.

- `calculate_tax_year` and `calculate_competence_year` build the schedule
  from the payments actually made in the tax year: those already closed in
  the opening state, then the planned ones in payment-date order. The last
  is the conguaglio.
- A standalone `calculate_period` builds it from the payments closed, its
  own and `PeriodInput.planned_payments` when given; otherwise from every
  run of the CCNL standard calendar of the tax year not yet paid, in a month
  of the employment. Pass `planned_payments=()` on the last payment of a
  year that the standard calendar does not foresee, e.g. the tredicesima of
  a year whose December salary is paid after 12 January.
- A payment made after the conguaglio (a late payment the schedule did not
  plan) settles the year again on the new totals: the conguaglio balance is
  computed on the YTD taxable and withholdings, so the second settlement
  corrects the first.

## Competence and tax year plans

`CompetenceYearPlan` lists the runs of one competence year: employment,
employer, facts per run, calendar override and when each run is paid
(`payment_day`, or a date per run in `payment_dates`, keyed like
`periods`). `TaxYearPlan` lists the competence years whose runs are paid in
one tax year; its payments are those attributed to the tax year by their
payment date, after the ones already closed in its `opening_state`.

| December 2026 paid on | Tax year 2026 | Conguaglio of 2026 | Tax year 2027 |
|---|---|---|---|
| 28 December 2026 | 14 payments | tredicesima (28 December) | 14 payments |
| 12 January 2027 (cassa allargata) | 14 payments | December salary (12 January 2027) | 14 payments |
| 13 January 2027 | 13 payments | tredicesima (28 December) | 15 payments, the late December first |

```python
from datetime import date

from ccnl_engine import CompetenceYearPlan, TaxYearPlan

plan_2026 = CompetenceYearPlan(
    year=2026, employment=employment, employer=employer,
    payment_dates={12: date(2027, 1, 13)},
)
tax_2026 = engine.calculate_tax_year(
    TaxYearPlan(tax_year=2026, competence_years=(plan_2026,))
)
tax_2026.conguaglio            # 2026-12-thirteenth@2026-12-28
tax_2027 = engine.calculate_tax_year(
    TaxYearPlan(
        tax_year=2027,
        competence_years=(plan_2026, plan_2027),
        opening_state=tax_2026.next_opening_state,
    )
)
```

`calculate_competence_year(plan)` is the common case: it computes the runs
paid in the competence year on the schedule of that tax year, closes it
with `close_tax_year`, then computes the runs paid in the next tax year on
a schedule that projects the CCNL standard runs of that year after them.
`result.next_opening_state` opens the next competence year:
`close_tax_year()` of the closing state when the last payment settled its
tax year, else the closing state itself, a state of the next tax year that
already holds the late December. `result.conguagli` lists the payments that
settled a conguaglio. Use `calculate_tax_year` instead when a run of the
year is paid after the first payment of the next tax year (a December paid
in June, for instance): a competence year computes its late payment alone,
and the earlier runs of the next year would then be dated before it. The
late run reads the tax tables of the next year: with the bundled 2026
tables only, compute 2026 with `calculate_tax_year(TaxYearPlan(tax_year=2026,
...))`, which leaves the late December to the 2027 tax year.

Ordering: the payments of a tax year close in payment-date order, because
each withholding reads the totals of the payments before it. Within a
competence year only the regular months are ordered (by month), and nothing
closes after the termination run. The tredicesima and the quattordicesima
are not ordered against the regular months, because their ratei are counted
from the employment dates: an employer that pays in arrears may pay the
tredicesima on 15 December and the December salary on 10 January, or the
quattordicesima in June and the June salary in July.

Retries are idempotent by payment id. A plan resumed on a state that
already closed some of its payments with the same `PaymentId` skips them:
resuming after k payments gives the same closing state as one pass, and a
retry on the final state computes nothing. A run closed with another
payment (another date, or in another tax year) is rejected
(`InvalidInputError`, feature `accrual_state`). A plan opening state with
YTD totals but no payments is rejected: its payments are needed to tell
which runs not to compute again.

## INPS base by competence

INPS contributions follow competence: the pay of a month is declared in the
denuncia of that month whatever day it is paid, and the IVS massimale (L.
335/1995 art. 2 c. 18) caps the base of a calendar year (INPS circ.
237/2016 par. 2.1 and 3.1). The INPS base therefore lives in the accrual
state, per competence year (`accrual.inps_bases`, one `InpsBaseYtd(year,
own, other_employers)` per year), and survives `close_tax_year`. December
2026 paid on 13 January 2027 is IRPEF income of 2027 and INPS base of 2026,
contributed at the 2026 rates under the 2026 massimale: a run reads the INPS
rules of its competence year and the IRPEF rules of its tax year. A late
December of 2025 therefore needs the 2025 INPS tables, which the bundle
does not hold (`UnsupportedTaxYearError`).

The massimale is per worker: the base of earlier or simultaneous
employments of the same year counts toward it (circ. 237/2016 par. 3.1, on
the CU of the earlier employer or the worker's declaration). State it in
`CurrentYearTaxFacts.other_employment_inps_base` or import it in
`InpsBaseYtd.other_employers` (`None` is unknown and blocks, see
[Opening state](opening-state.md#inps-base-of-other-employments)); it caps
the IVS base and the 1% additional of this employment, and is never
contributed by it. The variable elements
of December that an employer settles with January (DM 7.10.1993) follow the
January regime for rates and massimale; the engine does not model that
option and attributes every element of a run to its competence month.

## Year-to-date totals and credit accounts

Every YTD total (`earnings`, `tax`, `fringe`) is non-negative: a run can post
a negative adjustment, but no total of the year falls below zero. A state
that would break this is rejected; a run that produces one fails with
`DataIntegrityError`. No relation between totals is enforced beyond
`fringe.taxed <= fringe.value`: taxable income can exceed gross (a fringe
benefit above the threshold is taxable without cash gross).

The trattamento integrativo, the somma esente and the ulteriore detrazione
share one account schema, `CreditAccount` (`TrattamentoAccount`,
`SommaEsenteAccount`, `UlterioreDetrazioneAccount`; for the deduction,
`recognized` is the part the withholding applied, see
[Fiscal](tax-credits.md#ulteriore-detrazione-recognized-and-recovered)):

| Field | Meaning |
|---|---|
| `recognized` | credit paid this tax year |
| `recovered` | credit taken back this tax year, never above `recognized` |
| `due` | updated annual entitlement computed by the last run |
| `reason` | reason code of the last decision on the credit |
| `net` | `recognized - recovered` |
| `residual` | over-payment still to recover, `max(net - due, 0)` |

The recovery plan is not in the account: it can outlast the tax year, so
it lives in `state.cash.obligations`, one per credit and origin year
(`obligations.recovery_of(tax_year, kind)`), carried across the year
change.

## Somma esente

The somma esente (L. 207/2024 art. 1 c. 4) is paid on every run as its share
of the annual amount on the projected income, capped at what is still due.
The annual amount is a percentage of the employment income of the year; the
percentage is chosen on that income "rapportato all'intero anno" (c. 5),
`income * 365 / days`, as in circolare AdE 4/E of 16 May 2025, esempio 1
(€2,000 in 62 days: 5.3%, €106). The 20,000 EUR limit applies to the
reddito complessivo: the employment income plus the income beyond this
employment that `current_year` states (`CurrentYearTaxFacts`, net of the
main dwelling as c. 9 requires). Other income can only raise it, so only a
run with an amount due needs it: without `current_year` such a run carries
the `incomplete` issue `somma_esente_income_unknown` and a `missing_fact
current_year` blocker. With employment income of other employers the
percentage is still taken on the income of this employer, and the run
carries the `provisional` issue `somma_esente_band_assumed`.
Its entitlement is verified at the conguaglio, the last withholding slot
(art. 1 c. 7):

- the balance still due is paid, so the credits of the year add up to the
  annual amount;
- an amount paid and not due is recovered: in full up to 60 EUR, otherwise
  in ten equal installments from the conguaglio payslip. The installments
  after the last run of the year are carried into N+1.

A run before the conguaglio that finds the due below what was paid pays
nothing and recovers nothing (`overpayment_pending_conguaglio`); the excess
waits for the conguaglio. Every run records a `CalculationDecision` with
capability `somma_esente`, the signed amount of the run and one of the
reasons `share_paid`, `not_due`, `overpayment_pending_conguaglio`,
`settled_at_conguaglio`, `overpayment_recovered`,
`overpayment_recovery_opened`, `overpayment_recovered_at_termination`,
`installment_posted`, `last_installment_posted`,
`installment_posted_adjustment_run`, `settled_at_termination`. A recovery
posts the line `somma_esente_recovery_{run_id}` on account
`CREDIT_RECOVERIES`, coded 1704 like the amount paid (see
[Ledger accounts and F24 remittance](#ledger-accounts-and-f24-remittance)).

The trattamento integrativo follows its own rule: an over-payment is
recovered as soon as a run finds it, in eight installments above 60 EUR
(D.L. 3/2020 art. 1 c. 3). Every recovery of the trattamento records a
`CalculationDecision` with capability `trattamento_integrativo_recovery`,
the negative amount of the run and the residual left after it.

## Recovery at the end of the employment

No installment outlives the employment. AdE circ. 29/E/2020 par. 6
(trattamento integrativo) and circ. 4/E/2025 par. 1.2 (somma esente and
ulteriore detrazione) state that at the conguaglio di fine rapporto the
withholding agent recovers the credits not due "in un'unica soluzione,
indipendentemente dall'importo, in mancanza di ulteriori retribuzioni sulle
quali operare il recupero in maniera dilazionata". The laws themselves
(D.L. 3/2020 art. 1 c. 3, L. 207/2024 art. 1 c. 7) are silent on the
cessation.

A run is the last one of the employment when it is a `termination` run, or
when the employment period ends in the tax year and the run takes its last
withholding slot. For an employment ending on 31 December the last run is
the tredicesima, not the regular December payslip. On that run the three
credits follow one rule (`RecoveryPlan.post`):

- an excess found by the conguaglio is recovered in full, above 60 EUR too
  (`overpayment_recovered_at_termination`);
- a plan of the current year or carried from an earlier year posts its
  whole residual (`settled_at_termination`) and closes.

What the pay cannot cover is not lost: the circolari refer to art. 23 c. 3
DPR 600/1973, the amount is communicated to the worker. The withholding cap
takes the credit recoveries first, then IRPEF and surtax; the part of a
recovery the pay leaves uncovered is given back by one
`credit_recovery_shortfall_{run_id}` line on `CREDIT_RECOVERY_SHORTFALL`
(a part carried in and withheld later posts the same line on
`CREDIT_RECOVERIES`), tracked as
`shortfall.credit_recovery` apart from the IRPEF, and reported by the
provisional issue `withholding_shortfall_unrecovered`.

Example: a 2025 somma esente plan of 200 EUR in ten installments of 20,
three posted, with an employment from 1 January to 31 March 2026. January
and February post 20 EUR each; March posts 200 - 5 x 20 = 100 EUR and the
closing state carries no recovery.

## Adjustment runs after the conguaglio

An adjustment run paid after the conguaglio of year N is a payslip "alla
quale si applicano gli effetti del conguaglio", so it posts the next
installment of every plan the conguaglio opened, with reason
`installment_posted_adjustment_run`:

- trattamento integrativo and somma esente post the installment on
  `CREDIT_RECOVERIES`;
- the ulteriore detrazione plan lives inside the IRPEF of N. The adjustment
  run settles the cumulative balance again, so it withholds the balance
  less what is still deferred after its installment. When the balance falls
  below that, e.g. an adjustment that restores the deduction, the plan is
  closed and the cumulative balance settles the year
  (`recovery_absorbed_by_conguaglio`). An excess found again while the plan
  runs is recovered in full on the run, not merged into the plan.

## Opening the next tax year

`PayrollEngine.close_tax_year(closing_state)` takes the closing state of the
last run of year N and returns the opening state of N+1:

- `cash` restarts: no payment closed, every YTD account at zero, bound to
  N+1. This includes the night, holiday and shift cap account, which is
  annual.
- `accrual` is carried unchanged: a competence run closed in N cannot be
  paid again in N+1.
- `cash.obligations` is carried unchanged. A recovery keeps the tax year that
  opened it; its remaining installments are due from the first run of N+1,
  one per run, until the last one, or at once on the last run of the
  employment. The surtax the conguaglio of N determined (regional surtax
  and municipal saldo of N, municipal acconto of N+1) is withheld on the
  regular payslips of N+1, see
  [Surtax carried into the next year](#surtax-carried-into-the-next-year).
  The IRPEF the conguaglio of N deferred on the worker's written request
  is withheld from March of N+1, see
  [Deferred shortfall carried into the next year](#deferred-shortfall-carried-into-the-next-year).

The input must be a year-end state: bound to a tax year whose last payment
settled the conguaglio (`cash.is_complete`). The state after December but
before the tredicesima is rejected, and so is a hand-built state that never
ran. Closing a state already opened for N+1 is rejected too, so a retry
cannot open a year twice.

Single runs computed with `PayrollEngine.calculate_period()` project the
standard calendar after the payments closed; when the last payment of the
year is not the last of that calendar, pass `planned_payments=()` on it, or
compute the year with `calculate_tax_year`.

`PeriodState.zero()` is the state of a new employment: used at the year
change it would drop every obligation, so a run of an employment begun
earlier, or whose start is not stated, opened with it has a `missing_fact
opening_state` blocker.

```python
from datetime import date

from ccnl_engine import (
    CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine,
)
from ccnl_engine.inputs import EmploymentPeriod, Permanent

engine = PayrollEngine.bundled()
employment = Employment(  # hired on 1 January 2026: the zero state is the fact
    ccnl_id="metalmeccanico-federmeccanica", level_code="C3",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(date(2026, 1, 1)),
)
employer = EmployerProfile(headcount=Headcount(50))
year_2026 = engine.calculate_competence_year(
    CompetenceYearPlan(year=2026, employment=employment, employer=employer)
)
opening_2027 = year_2026.next_opening_state  # close_tax_year of the closing state
# engine.calculate_competence_year(
#     CompetenceYearPlan(year=2027, ..., opening_state=opening_2027))
```

## Recovery carried into the next year

The conguaglio of year N can find that trattamento integrativo, somma
esente or ulteriore detrazione was not due. Above 60 EUR the recovery runs
in equal installments from the payslip of the conguaglio (eight for the
trattamento integrativo, D.L. 3/2020 art. 1 c. 3; ten for the somma esente
and the ulteriore detrazione, L. 207/2024 art. 1 c. 7), so it often
continues into N+1. The adjustment runs of N post installments too; an
employment that ends recovers the residual in full on its last run.

- Installments posted in N enter `recovered` of the N credit account.
- Installments posted in N+1 are a `CREDIT_RECOVERIES` line on the payslip
  (`{kind}_recovery_{N}_{run_id}`). They do not enter the
  N+1 credit account, and the N+1 credit is computed as for any other year.
- The invariant `carried_recovery_advance` checks that each carried
  recovery posts its next installment and closes one installment further
  along, or posts its whole residual and closes on the last run of the
  employment.
- Each carried installment records a `CalculationDecision` with capability
  `trattamento_integrativo_recovery` (rule `dl3-2020-art1-c3`) or
  `somma_esente_recovery` (rule `l207-2024-art1-c7`), reason
  `installment_posted`, `last_installment_posted`,
  `installment_posted_adjustment_run` or `settled_at_termination`, the
  origin tax year, the installment number and the residual before it, and
  the negative amount posted.

At most one recovery per credit and origin year is held. The recovery opened
by the conguaglio of the current year runs inside the conguaglio, as before.

## Surtax carried into the next year

The conguaglio of N determines the surtax of N and the municipal acconto
of N+1 and stores them in `cash.obligations.surtax`, one `SurtaxObligation` per
component (`SurtaxComponent.REGIONAL_BALANCE`, `MUNICIPAL_BALANCE`,
`MUNICIPAL_ADVANCE`), with the tax year of the conguaglio, the region or
municipality it is due to and a `RecoveryPlan` of its installments:

- regional surtax and municipal saldo: eleven installments, January to
  November of N+1 (D.Lgs. 446/1997 art. 50 c. 4, D.Lgs. 360/1998 art. 1
  c. 5);
- municipal acconto of N+1: nine installments, March to November
  (art. 1 c. 5).

Each regular payslip of the window withholds one installment, the November
one the residual; extra-month, December and adjustment payslips withhold
none; the last run of the employment withholds every residual. The payslip
lines are `surtax_{component}_{reference year}_{run_id}` on `SURTAX`, coded
3802, 3848 or 3847. `TaxYtd.municipal_advance` counts the acconto withheld
in the year, which the conguaglio deducts from the municipal surtax; an
acconto above the surtax due is refunded on `SURTAX_REFUNDS`
(`surtax_refund_{run_id}`). A termination run after the last withholding
slot is a second conguaglio of the year: it drops the obligations the
first one deferred and withholds the surtax of the year less what an
earlier conguaglio of the year already withheld (`TaxYtd.regional_settled`,
`TaxYtd.municipal_settled`). At most one obligation per component and
conguaglio year is held. See
[Fiscal: when the surtax is withheld](surtax.md#when-the-surtax-is-withheld)
for the rules and the decisions.

## Deferred shortfall carried into the next year

When `PriorYearTaxFacts.shortfall_deferral` holds the worker's written
request, the conguaglio of N moves the IRPEF its pay cannot cover from
`cash.shortfall.irpef` to `cash.obligations.deferred_shortfall`: one
`DeferredShortfall(tax_year=N, signed_on, deferred_from, irpef)` per
conguaglio, `deferred_from` being the first day of the pay period of the
conguaglio (`obligations.deferred_of(N)`). Without the request the
shortfall stays in `cash.shortfall` and ends with the year, as before.

`close_tax_year` carries it. From the March pay period of N+1 every run
other than an adjustment withholds from its net pay, after every other
line, the largest principal whose interest (0.50% a month since
`deferred_from`) still fits, on `deferred_irpef_{N}_{run_id}` and
`deferred_irpef_{N}_interest_{run_id}` (`ORDINARY_TAX`, code 1066), and
keeps the rest. The conguaglio of N+1 and the last run of the employment
drop what is left with a provisional `deferred_shortfall_unrecovered`
issue. These lines do not enter `cash.tax.irpef` of N+1: the invariant
`irpef_withheld_continuity` leaves out the entries coded 1066, and
`irpef_annual_reconciliation` of N counts the deferred IRPEF with the
withheld one. See
[Fiscal: written deferral](fiscal.md#written-deferral-of-the-year-end-shortfall).

## Garnishments and salary assignments

`Employment.personal_withholdings` states each order or contract the
employer was notified of, as a `PersonalWithholding`: its id, kind, the
day it was notified (`notified_on`), the first payment it applies to
(`starts_on`), the amount due to the creditor (`total_due`) and, for a
salary assignment (cessione del quinto), a payment delegation or a
maintenance order, the monthly `installment`. The caller states the facts,
never the amount withheld: every run computes it from its own net pay.

| Kind | Limit on the net pay of the run | Source |
|---|---|---|
| `salary_assignment` | the installment, at most a fifth | art. 5 DPR 180/1950 |
| `payment_delegation` | the installment | art. 69-70 DPR 180/1950 |
| `maintenance` | the measure the judge set | art. 545 c. 3 c.p.c. |
| `tax`, `ordinary` | a fifth | art. 545 c. 4 c.p.c. |
| `tax_collection` | a tenth up to 2,500 EUR, a seventh up to 5,000, a fifth above | art. 72-ter DPR 602/1973, art. 171 D.Lgs. 33/2025 from 2027 |

The base is the net pay of the run before these deductions ("valutato al
netto di ritenute", art. 2 and 5 DPR 180/1950), without the TFR it settles
and its separate tax. The deductions are taken in the order of
notification: each keeps its amount, and a later one gets what its own
limit and the combined limits leave. After any earlier deduction, the
total stops at half the base (art. 545 c. 5 c.p.c., art. 68 c. 2, 69 and
70 DPR 180/1950); a salary assignment after a garnishment at two fifths
less the garnishments (art. 68 c. 1). Each limit is rounded down to the
cent. A salary assignment, a delegation and a maintenance order withhold on
the regular payslip of the month only; the garnishments of a fraction on
every run but an adjustment, the extra months and the termination run
included.

Worked examples on a net of 1,500.00:

- an ordinary garnishment: 1,500.00 / 5 = 300.00;
- a cessione of 250 notified first, then an ordinary garnishment: 250.00
  and 300.00; a maintenance order of 400 notified after both gets
  750.00 - 550.00 = 200.00;
- a maintenance order of 400 notified first, then a cessione of 250: the
  cessione gets 2 x 300.00 - 400.00 = 200.00;
- the agente della riscossione on a net of 2,000.00: 200.00; on 3,000.00:
  428.57.

Each amount is a `personal_withholding_{id}_{run}` line on the
`PERSONAL_WITHHOLDINGS` account (never remitted on the F24), with a
`personal_withholdings` decision recording the base, the legal limit, its
rule and the residual before and after. `cash.obligations.personal_withholdings`
carries, as one `WithheldToDate` per id, what the runs withheld to date;
the residual of a run is `total_due` less that amount. `close_tax_year`
carries it into the next year like the other obligations; a deduction
started on another payroll states what is left of it as `total_due`.

Two garnishments of the same kind, or two salary assignments, share the
measure of their kind in the order of notification under the open engine
limitation `personal_withholding_same_kind`: no text read says how the
measure is split. The last run of the employment withholds nothing on the
TFR: what each deduction leaves is reported by a provisional
`personal_withholding_residual` issue, with the TFR the run settles
(art. 545 c. 4 c.p.c. and art. 55 c. 2 and 43 c. 3 DPR 180/1950 extend the
deductions to it), and the state carries nothing after it.

## Ledger accounts and F24 remittance

The withholding agent remits the tax it withholds and offsets the credits
it paid on the F24, one line per codice tributo. The ledger keeps each flow
on its own account, every entry non-negative, so that the F24 lines of a
run can be read from it:

| Account | What it holds | Codice tributo |
|---|---|---|
| `ORDINARY_TAX` | IRPEF withheld, before any credit is offset | 1001 |
| `ORDINARY_TAX` | IRPEF of an earlier conguaglio deferred on written request, and its interest (`deferred_irpef_{year}_{run}`, `deferred_irpef_{year}_interest_{run}`) | 1066 |
| `TAX_REFUNDS` | IRPEF refunded by the conguaglio | none |
| `SURTAX` | regional surtax (`surtax_regional_balance_{year}_{run}`) | 3802 |
| `SURTAX` | municipal saldo (`surtax_municipal_balance_{year}_{run}`) | 3848 |
| `SURTAX` | municipal acconto (`surtax_municipal_advance_{year}_{run}`) | 3847 |
| `SURTAX` | surtax carried from an earlier run for lack of pay (`surtax_{run}`) | none |
| `SURTAX_REFUNDS` | municipal acconto refunded by the conguaglio | none |
| `SUBSTITUTE_TAX` | PdR, rinnovo, notte, festivi e turni | 1053, 1075, 1076 |
| `SEPARATE_TAX` | arrears, TFR | 1002, 1012 |
| `CREDITS` | trattamento integrativo, somma esente paid | 1701, 1704 (credit column) |
| `CREDIT_RECOVERIES` | somma esente recovered | 1704 (debit column) |
| `CREDIT_RECOVERIES` | trattamento integrativo recovered, ulteriore detrazione of an earlier year | none |
| `CREDIT_RECOVERY_SHORTFALL` | recovery the pay could not cover, given back and carried | none |

Sources: Allegato 1 to the AdE provvedimento of 31 January 2025 (1001,
1002, 1012, 1053, 1701, 1704, 3802, 3847 and 3848, the last two instituted
by ris. 368/E/2007), ris. 35/E/2020 (1701), ris. 6/E/2021 (1066), ris. 9/E/2025
(1704, "importi a credito compensati" for the amount paid and "importi a
debito versati" for the amount "già erogata e poi recuperata"), ris.
3/E/2026 (1075) and 2/E/2026 (1076). The codes live in
`ccnl_engine.ledger.remittance.models`; each entry carries its code in
`LedgerEntry.remittance_code`.

A code that cannot be verified is left out rather than guessed:

- surtax carried from an earlier run for lack of pay is not tracked by
  component;
- ris. 35/E/2020 gives 1701 for the credit column only, so a trattamento
  integrativo recovered from the worker has no code;
- the ulteriore detrazione recovered in the next tax year is IRPEF of the
  earlier year after its conguaglio;
- the national codes are used: the variants for Sicily, Sardinia and Valle
  d'Aosta are not selected.

When the pay does not cover the surtax due, the run withholds the surtax
carried in from an earlier run first (uncoded `surtax_{run}` line), then
the components in order (regional, municipal saldo, municipal acconto);
the rest is carried to the next run. The recovery shortfall is not tracked by credit, so a
somma esente recovery under 1704 can be partly given back on the uncoded
shortfall line of the same run.

`PeriodResult.remittance_summary()` returns one `RemittanceLine` per
account and code (account, code, F24 column, amount) for a run, and
`YearResult.remittance_summary()` the same totals for the year. The F24 is
filed by month of payment, so use the run summaries to fill it.

The net identity reads the accounts with their direction:

```text
period_net = CASH_EARNINGS + TFR_SETTLEMENT + CREDITS + TAX_REFUNDS
           + SURTAX_REFUNDS + CREDIT_RECOVERY_SHORTFALL - CREDIT_RECOVERIES
           - EMPLOYEE_CONTRIBUTIONS - BILATERAL_FUND_EMPLOYEE
           - PENSION_FUND_EMPLOYEE - EMPLOYEE_DEDUCTIONS
           - ORDINARY_TAX - SURTAX - SUBSTITUTE_TAX - SEPARATE_TAX
           - PERSONAL_WITHHOLDINGS
```

The invariant `credit_non_negative` rejects a negative entry on the credit
accounts, and `remittance_code_consistent` requires a code on every
`ORDINARY_TAX`, `SEPARATE_TAX` and `CREDITS` entry and rejects a code the
account does not admit.

## Opening state and balances from a previous provider

What a run must open with, the INPS base of the worker's other employments
and the import of the totals of a previous provider are described in
[Opening state and imported balances](opening-state.md).
