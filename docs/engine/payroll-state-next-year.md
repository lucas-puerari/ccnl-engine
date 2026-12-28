# Next-year state and ledger

Use the closing state to carry obligations into the next tax year. For example, a recovery installment can continue on the next year's first run.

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
year_2027 = engine.calculate_competence_year(
    CompetenceYearPlan(
        year=2027, employment=employment, employer=employer,
        opening_state=opening_2027,
    )
)
```

`next_opening_state` is available even if a run is blocked or left
uncomputed. It derives from the last computed closing state, or the opening
state when no run ran. It does not certify that the year is complete.
Check `year_2026.is_payable` and `year_2026.uncovered_runs` before carrying
it into another plan. Resolve blockers and uncomputed runs first.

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
  `somma_esente_recovery` or `ulteriore_detrazione_lavoro_recovery`
(rule `l207-2024-art1-c7`), reason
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
| `employer_advance` | the installment, from the net the others leave | the CCNL or the agreement, art. 1252 c.c. |

An `employer_advance` is a sum the employer advanced or lent and takes back
from the pay (an INAIL advance not refunded, Turismo art. 172 cc. 3-4; a
loan, Terme art. 66). It is taken after the deductions for third parties and
lowers none of them. With `whole_at_end=True` the last run of the employment
withholds all that is left, from the net pay and the TFR it settles; not
stated, it withholds the installment and reports the rest
(`employer_advance_residual`). The engine gives back no tax or contribution
paid on the advance.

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
