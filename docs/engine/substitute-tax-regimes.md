# Substitute-tax regimes

Use regime decisions to check whether a supplement receives substitute tax. For example, a night supplement can use part of the annual cap.

A preferential regime replaces ordinary IRPEF and the regional and municipal
surtaxes with a flat substitute tax (*imposta sostitutiva*) on the pay items it
covers. The engine models each regime as data (`PreferentialTaxRegime`, read
from `knowledge/variable_pay/2026.json`) and checks every covered pay
item against the worker facts declared on the input before applying it.

## The regime model

A regime record defines who qualifies, which kinds of pay it covers, its
tax rate, and any annual cap. The engine reads the record for the payment's
tax year. The following fields explain each part of that record.

| Field | Meaning |
|---|---|
| `regime_id` | Stable identifier, e.g. `rinnovo` |
| `eligible_kinds` | Pay item kinds the regime covers |
| `valid_from_year`, `valid_until_year` | Tax years the regime is in force (tax year of the payment) |
| `flat_tax_rate` | Substitute rate |
| `annual_cap` | Largest amount per tax year at the substitute rate, `null` when uncapped; the excess is ordinary income |
| `income_ceiling`, `income_reference_year` | Largest employment income of the reference year that keeps the worker eligible (the ceiling itself is eligible) |
| `required_sector` | `private` or `public`, `null` when every sector qualifies |
| `waivable` | Whether the worker may renounce the regime in writing |
| `excluded_activities` | Employer activities the regime does not apply to; when not empty the employer activity is a required fact |
| `agreements_signed_from`, `agreements_signed_until` | Signing window of the agreements whose increments qualify, `null` when the regime has none |
| `source` | Normative source: document, section and verbatim quote |

## Eligibility decision

Each covered pay item gets one of three outcomes, recorded as a
`CalculationDecision` in `result.decisions` with a stable `reason_code`:

| Outcome | Reason codes | Taxation | Result status |
|---|---|---|---|
| `eligible` | `requirements_met` | substitute rate on the eligible amount, ordinary on any excess over the cap | final |
| `ineligible` | `regime_not_in_force`, `waived_by_worker`, `sector_not_eligible`, `employer_activity_excluded`, `agreement_signed_outside_window`, `prior_income_above_ceiling` | ordinary | final |
| `unknown` | `sector_unknown`, `activity_unknown`, `agreement_signing_date_unknown`, `prior_income_unknown` | ordinary | provisional |

A definite ineligibility wins over a missing fact: a public-sector worker is
ineligible whatever the prior-year income. Reason codes are checked in the
order of the table. An `unknown` outcome also adds a
`CalculationIssue` coded `<regime_id>_eligibility_unknown` whose `fact` is
the public field to set: `sector` (`Employment.sector`), `activity`
(`EmployerProfile.activity`), `agreement_signed_on`
(`BonusEvent.agreement_signed_on`) or `employment_income`
(`PriorYearTaxFacts.employment_income`), so the result
status becomes `provisional`: the substitute rate is never applied to a worker
who may turn out ineligible, and the amounts change once the missing fact is
provided.

The decision `inputs` hold the normalized facts it was taken from:
`eligibility`, `tax_year`, `prior_income` and `sector` (`unknown` when
missing), `waived`, `eligible_amount` and `ordinary_amount`; a regime with
excluded activities adds `employer_activity`, a regime with a signing window
adds `agreement_signed_on` (both `unknown` when missing). Its `amount` is the
substitute tax posted.

## Worker facts

Every regime reads the same facts, declared once on the input and never
inferred from the CCNL:

| Fact | Input | `None` means |
|---|---|---|
| Prior-year employment income (*reddito di lavoro dipendente*) | `PriorYearTaxFacts.employment_income` | unknown: every regime with an income ceiling is `unknown`, the PdR is not applied |
| Written renunciation | `PriorYearTaxFacts.waived_regimes`, a set of `SubstituteTaxRegime` | no waiver |
| Private or public sector | `Employment.sector` (`EmploymentSector`) | unknown: a regime restricted to one sector is `unknown` |
| Employer activity | `EmployerProfile.activity` (`EmployerActivity`) | unknown: the night, holiday and shift regime is `unknown` |
| Signing date of the renewal | `BonusEvent.agreement_signed_on` | unknown: the renewal regime is `unknown` |

The sector is not derived from the CCNL: a public employer may apply a
private CCNL, and it is then a public-sector employment for these regimes.
For a 2026 payment the prior year is 2025, the reference year of both
L. 199/2025 regimes.

```python
from decimal import Decimal

from ccnl_engine import EmployerProfile, Employment, Headcount
from ccnl_engine.inputs import (
    EmployerActivity,
    EmploymentSector,
    Permanent,
    PriorYearTaxFacts,
    SubstituteTaxRegime,
)

employment = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
    sector=EmploymentSector.PRIVATE,
)
employer = EmployerProfile(headcount=Headcount(50), activity=EmployerActivity.OTHER)
prior_year = PriorYearTaxFacts(employment_income=Decimal(20_000))  # 2025 income
waived = PriorYearTaxFacts(
    employment_income=Decimal(20_000),
    waived_regimes=frozenset({SubstituteTaxRegime.RINNOVO}),
)
```

## Contract renewal increments (rinnovo)

L. 199/2025 art. 1 c. 7: salary increments paid in 2026 under CCNL renewals
signed from 1 January 2024 to 31 December 2026 are taxed at 5% instead of
IRPEF and surtaxes. The regime applies only to private-sector employees whose
2025 employment income (*reddito di lavoro dipendente*) does not exceed
33,000 EUR, unless the worker renounces it in writing. There is no annual cap.

The renewal is a `BonusEvent` with `kind="contract_renewal"` and the signing
date of the renewal in `agreement_signed_on`. The date is checked against the
window the data record as `agreements_signed_from` and
`agreements_signed_until`, bounds included:

```python
from datetime import date
from decimal import Decimal

from ccnl_engine.events import BonusEvent

renewal = BonusEvent(
    event_date=date(2026, 3, 10),
    amount=Decimal(2_000),
    kind="contract_renewal",
    agreement_signed_on=date(2025, 3, 1),
)
# With the private-sector employment and 2025 income of 20,000 declared
# above: substitute tax 2,000 x 5% = 100.00.
# Income 100,000 or a waiver of SubstituteTaxRegime.RINNOVO: ordinary IRPEF.
# Unknown income, sector or signing date: ordinary IRPEF, provisional result.
# Signed on 2023-12-31: agreement_signed_outside_window, ordinary IRPEF.
```

`agreement_signed_on` is accepted only on a contract renewal.

### Increments paid inside the minimo

A renewal usually raises the minimo tabellare, so its increments are paid in
the base salary of every month, not as a separate event. The 5% is posted on
the minimo of a CCNL that lists the renewal and the table before it; for the
others the engine decides what the worker facts alone decide.

A run of tax year 2026 by a withholding agent assesses the regime on its
minimo when the level has a table dated within the signing window, on or
before the competence date. A CCNL that lists its renewals
(`parameters.renewals`: signing date, first day of the first tranche, quoted
source) is assessed only once a renewal signed within the window has
started: its earlier tables in the window (e.g. the IPCA adjustments of
Metalmeccanico in June 2024 and 2025) are not renewals. The run records a
`rinnovo_substitute_tax` decision with `paid_in="minimum"` and the date of
the first table in the window in `table_from`.

Agenzia delle Entrate circ. 2/E of 24 February 2026 (par. 1) measures the
increment on the table before the renewal: every tranche of a renewal signed
in 2024-2026 and paid in 2026 is taxed, the ones started in 2024 and 2025
too, on the direct pay (twelve months, 13th, 14th) and never on the
seniority increments. The engine takes the increment of the full-time table
(the minimo of the run's date less the minimo in force the day before the
first tranche of the earliest qualifying renewal) and scales it like the
minimo of the run (part time, proration, extra month). Like a renewal
increment paid as an event, it is taxed at its gross. The circular does not
name the holidays taken: the engine reads them as ordinary pay, so their share
of the increment bears the 5% too.

In a month with absences only the part inside the pay the employer bears is
taxed at 5%. The circular counts "le assenze, per la sola parte integrata dal
datore di lavoro, che danno diritto alla conservazione del posto di lavoro
(malattia, maternità/paternità, infortunio)". So:

- unpaid days take their share of the increment away, and a month without
  pay has none;
- the indemnity of INPS or INAIL gives no share back, advanced or not;
- the top-up and the waiting days the employer pays give back their share,
  and days it pays whole (ferie, permits, holidays) never lose it;
- the part of a 13th or 14th that INPS or INAIL already paid is left out;
- the result is never above the taxable pay of the run.

No text says which euros of a top-up hold the increment. The engine spreads
it evenly: a top-up of a tenth of the pay of a day carries a tenth of its
increment. The other reading puts the whole increment in the top-up, because
the insurer pays on the wage before it. On a month of maternity of
Metalmeccanico C3 (July 2026) the engine taxes 5.55 of the 53.17 and that
reading all of it, 8.93 more net in the month; on two weeks of sickness of
Turismo level 4 it taxes 104.64 of the 145.00, 5.65 less net. The decision
keeps the increment of the whole month in `increment` and what the run taxes
in `eligible_amount`.

A worker paid by the hour has no day deducted, so the top-up of the employer
adds its increment to the one of the hours worked, in the proportion of the
monthly pay it is computed on. A month without an hour worked and with a
top-up is assessed too.

| Worker facts | Decision | Effect on the run |
|---|---|---|
| A known fact excludes the worker: public sector, 2025 income above 33,000, written waiver | `final`, the reason (e.g. `prior_income_above_ceiling`) | none |
| Sector or 2025 income unknown | `provisional`, e.g. `prior_income_unknown` | one `rinnovo_eligibility_unknown` issue per missing fact: a `missing_fact` blocker naming `sector` or `employment_income` |
| Every requirement met, the renewal and the table before it in the bundle | `final`, `renewal_increment_in_minimum_taxed`, amount the substitute tax; inputs `increment`, `eligible_amount`, `pre_renewal_minimum`; source circ. 2/E | the increment leaves the ordinary IRPEF base and its 5% is posted as `substitute_tax` (codice tributo of the regime) |
| Every requirement met, the CCNL lists no renewal or lacks the table before it | `provisional`, `renewal_increment_in_minimum_unquantified` | issue `rinnovo_minimum_increment_unquantified`: a `calculation_issue` blocker, since the ordinary IRPEF on the whole minimo may be too high |

The increment leaves the reddito complessivo, but still counts in the test of
the trattamento integrativo (see
[Pay under a substitute tax](tax-credits.md#pay-under-a-substitute-tax)). A
worker who owes little or no IRPEF pays more with the 5% than without it: the
law leaves the written waiver to the worker, and the engine applies the 5% until
`waived_regimes` states it.

The renewals are listed in the agreement file of the CCNL (`parameters.renewals`:
signing date, first tranche, quote of the table). A renewal signed before the
window, listed too, takes neither the tax nor the notice. Where the first tranche
of a renewal is dated before it was signed, or also pays a tranche of the one
before, the file lists the minimo before the renewal (`minimum_before`, and
`minimum_before_by_subsector` where a sub-sector has its own table).

A renewal can also raise the pay outside the minimo. It names those elements in
`allowances`, each with its clause and the reading of circ. 2/E/2026 it rests on:

- one the renewal **created** (`created`, the EPA of Logistica) is an increment
  whole;
- one **measured on the minimo** (the cash indemnity, 5% of it in Commercio)
  holds the share its own base holds: level 4 from November 2026, 64.62, of
  which 8.50. The circular does not name this case; the other reading keeps the
  8.50 under the ordinary IRPEF.

The increment follows the payments of the element: the cash indemnity of
Autoscuole, out of the extra months, gives none to the tredicesima. What the
circular leaves out is not named: seniority increments, sums for extra work, una
tantum. The decision states the part outside the minimo in `allowance_increment`.

A run
whose minimo has no table dated within the window (e.g. Farmacie private,
last table of 2021) takes no decision on it.

### Pay taxed apart in a month with little other pay

The increments (5%) and the supplements (15%) leave the ordinary taxable at
their gross, and the INPS of the worker on them stays on it. When the other
pay of the month does not cover that INPS, the pay taxed apart stops at the
taxable the run has with none of it taken out, so the ordinary taxable is
never below zero: 100 euro of nights in a month without pay are taxed at 15%
on 90.24.

When several share that bound the lower rate is served first: the increments
paid as an event, the one inside the minimo, then the supplements in the order
of the events. No text sets an order; this one favours the worker, and what is
left out of the 15% does not use its yearly cap. The other reading serves the
supplements first: with 100 euro of nights and 100 of a renewal increment in a
month without pay the substitute taxes are 19.02 instead of 17.07. The
decision on an event records the bound in `taxable_left`.

## Night, holiday and shift supplements

L. 199/2025 art. 1 cc. 10-11: for tax year 2026 the supplements paid for
night work, for work on public holidays and weekly rest days, and for shift
work are taxed at 15% instead of IRPEF and surtaxes, within 1,500 EUR a year.
The regime applies only to private-sector employers ("sostituti d'imposta del
settore privato") and to workers whose 2025 employment income does not exceed
40,000 EUR, unless the worker renounces it in writing. The part above the
annual cap is ordinary income.

| Letter of c. 10 | Pay | Event |
|---|---|---|
| a) | maggiorazioni and indennita for night work (D.Lgs. 66/2003 art. 1 c. 2, CCNL) | `NightShiftEvent` |
| b) | maggiorazioni and indennita for work on public holidays and weekly rest days (CCNL) | `HolidayWorkEvent` |
| c) | indennita di turno and other shift-work pay (CCNL) | `ShiftWorkEvent` |

The three events post the pay item kind `night_holiday_shift_earning`, which
is the one kind the regime covers. The worker facts are those of the input:
2025 income and waivers in `PriorYearTaxFacts`, the sector on `Employment`,
the activity on `EmployerProfile`.

c. 11 excludes the activities of c. 18, whose workers receive the
*trattamento integrativo speciale* instead: "esercizi di somministrazione di
alimenti e bevande, di cui all'articolo 5 della legge 25 agosto 1991, n. 287"
and "comparto del turismo, ivi inclusi gli stabilimenti termali". An employer
declared as `FOOD_AND_BEVERAGE_SERVICE`, `TOURISM` or `THERMAL_ESTABLISHMENT`
is `ineligible` (`employer_activity_excluded`); `OTHER` passes the check; an
activity left `None` is `unknown` (`activity_unknown`), because the law makes
the exclusion depend on it.

These are event constructor snippets, not a payroll calculation. Pass them in
`PeriodFacts.events` with `PeriodInput.employment`, `employer` and
`prior_year`, then inspect `result.decisions` for eligibility.

```python
from datetime import date
from decimal import Decimal

from ccnl_engine.events import HolidayWorkEvent, NightShiftEvent

night = NightShiftEvent(
    event_date=date(2026, 3, 10), supplement_amount=Decimal(2_000)
)
# Eligible worker: substitute tax 1,500 x 15% = 225.00; the other 500 is
# ordinary income.
holiday = HolidayWorkEvent(event_date=date(2026, 3, 1), supplement_amount=Decimal(500))
# Alone: 500 x 15% = 75.00.  After the night supplement above, in the same
# run or a later run of 2026: the cap is used up and the 500 is ordinary.
```

### Annual cap account

The used part of the cap is a year-to-date account of the tax year state,
`PeriodState.cash.work_time_regime` (`RegimeCapAccount.used`). It restarts
at zero when `close_tax_year()` opens the next tax year. Each supplement
gets the substitute rate only on `min(amount, cap - used)`; the rest is
ordinary. The account grows by the eligible amount after every supplement,
within a run and across runs through the closing state, so the cap is shared
by all night, holiday and shift supplements of the tax year. Ineligible and
unknown supplements do not consume the cap. Premi di risultato do not count
toward it (c. 11), since they are a separate pay item kind.

The account rejects a negative used amount. Each decision of a capped regime
records `annual_cap` and `cap_available` (the part of the cap left before
that supplement) among its inputs. The reconciliation invariant
`substitute_tax_plafond` checks that the closing account equals the opening
one plus the eligible amounts of the run and never exceeds the annual cap,
that each decision sees the cap the earlier ones left and takes no more than
it, and that the PdR eligible YTD advances by the `bonus_pdr` decision and
stays within the PdR annual limit. The invariant `substitute_tax_eligibility`
checks that the `SUBSTITUTE_TAX` posted equals the substitute tax of the
decisions, and that a decision that is not `eligible` taxes nothing at the
substitute rate.

### Not modelled

- Pay that, although called a supplement, replaces ordinary salary is excluded
  by c. 11; declaring it as a night, holiday or shift event is the caller's
  responsibility.
- The written statement of 2025 income owed when another employer issued the
  2025 certificazione unica is a caller obligation; the engine reads the
  declared `PriorYearTaxFacts.employment_income`.
- The trattamento integrativo speciale of c. 18 itself.

## Other regimes

The PdR regime (productivity bonus) still uses its dedicated rules
(`PdRRules`) and reads the same `PriorYearTaxFacts.employment_income`; it
fails closed to ordinary IRPEF when the income is not provided. Its cap
and its 1% tax take the premium net of the employee INPS ("al lordo della
ritenuta fiscale [...] e al netto delle trattenute previdenziali
obbligatorie", AdE circ. 28/E/2016 par. 1.4): 1,000 EUR at a 9.757%
employee rate leaves 902.43 EUR at the substitute rate (9.02 EUR), and that
INPS is no deduction of the ordinary taxable. It is the share of the employee
INPS of the run in proportion to the premium: the additional 1%, the IVS
ceiling and an exemption of the worker's share (working mothers, social
cooperatives) are divided in the same way. The renewal and the night,
holiday and shift regimes tax the gross amount: AdE circ. 2/E and 3/E of
2026 do not say whether their base and the 1,500 EUR cap are net of the
employee INPS.
