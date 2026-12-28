# Employer funds and contribution options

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
| a code the CCNL does not declare, a choice it does not offer, or an alternative of the section in force stated by a firm of the legacy section (`legacy_section_applicable`) | `InvalidInputError` on `EmployerProfile.options` |

| Option | CCNL | Choices | Effect |
|---|---|---|---|
| `patron_permits` | Logistica Confetra, personale viaggiante, Sezione prima only (art. 60 c. 7) | `holiday` (default), `permits` | `permits`: the patron saint day is a working day, with no coincidence quota of art. 60 c. 2. The 10 hours of permits that replace it are not accrued yet: the run of the month of the patron day reports the open limitation `patron_permit_accrual` and is not payable |
| `fund_association_share` | Logistica Confetra, staff, art. 66 | `due` (default), `not_due` | `not_due`, a member of the FAI: the firm pays the FASC 2.5% and not 3.1%. Not named: 3.1% and the provisional notice `contractual_fund_association_share_unstated`, no blocker |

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

A CCNL may owe a contribution and leave its measure to agreements it does not
print (Commercio art. 259, the contributo di assistenza contrattuale,
`ascom_covelco`). The employer that pays it names the fund and states the
rate: `EmployerProfile.fund_rates={"ascom_covelco": FundRate(employer, worker,
FundRateBase.MINIMUM)}`, `MONTHLY_PAY` for a share of the gross pay. Named
without a rate, nothing is posted, with the non-blocking notice
`contractual_fund_rate_unknown`; not named, nothing is posted.

The shares are per capita: a fixed share is due in full whatever the part
time, a share in percent follows the minimo of the run. A health fund is
owed for every month of the employment, the months of a vertical part time
not worked included (Fondo Est, FAQ "part time verticale": "sia per i mesi
di effettivo svolgimento dell'attività lavorativa, sia per i mesi non
lavorati"): such a month posts the employer share and its solidarity, and
does not withhold the worker share from a payslip without pay; the
non-blocking notice `contractual_fund_share_not_withheld` names the funds.
The texts do not say what becomes of that share: not withholding it is our
reading, and in the other one it stays a debt of the worker, which the
employer recovers as agreed with the worker. A month whose events leave no
pay, a work injury INAIL covers by itself included, is read alike.

A fund whose regulation suspends the contribution in an unpaid leave
(`suspended_in_unpaid_leave`: Fondo Est, Regolamento delle attività art. 3)
posts no share, neither of the employer nor of the worker, in a month wholly
in one. The kind of leave decides, not the pay:

| Month wholly in | Fondo Est |
|---|---|
| an absence no pay is due for (`no_pay_due`) | suspended |
| a parental leave, with the INPS indemnity or without | suspended (circular 2/2010, FAQ "maternità facoltativa") |
| a sickness past the comporto | suspended (circular 2/2010, "aspettativa non retribuita per malattia"); that the days past the comporto are such a leave is our reading |
| a sickness within the comporto, paid or not | due |
| a disciplinary suspension, an unjustified absence or a strike | due: none is a leave; our reading |
| a maternity leave, compulsory or anticipated | due (FAQ) |
| another leave INPS or INAIL indemnifies | due: the fund does not list it; our reading |

FONTUR (Terme) has the same clause (regulation art. 4 c. 4), so its shares of
10.00 and 2.00 EUR stop too, with the same leaves as our reading. The year is
paid by 31 January and no clause gives an instalment back: a firm that has paid
it bears 11.00 EUR for the month, the solidarity contribution included.

ASTER (Terziario Confesercenti) suspends its 13.00 and 2.00 EUR too: the FAQ
of the fund says so of its Regolamento, which is not published. Which leaves
count is the reading of the table above.

### The year of the enrolment in Qu.A.S.

The fund charges a year at once (regulation art. 3), so
`ContractualFund.first_year_whole_from` changes the year a quadro is enrolled:

| Run | Worker | Employer |
|---|---|---|
| the month of the enrolment | the whole yearly share, 56.00 or 50.00 EUR | the months left of the year, the month itself up to its 15th day: hired on 10 March 2026, 390 x 10 / 12 = 325.00 |
| the other months of that year | nothing | nothing |
| from the 1 January after it | a twelfth a month | a twelfth a month |

The enrolment is the hiring, or the passage from a level the fund does not
cover when the plan has the change of level (`SeniorityFact.promotion` for a
single run). Nothing is given back when the employment ends in the year.

The first employer of the year pays the year, so a later one owes nothing,
neither the shares nor the fee of the enrolment: name the fund in
`Employment.funds_paid_this_year`, also for a quadro the same firm hires again
in the year. Not stated, the run of a worker hired after 1 January charges the
year, with the non-blocking notice `fund_year_paid_before_unknown`; an empty
set confirms that nobody paid it.

A month of the enrolment without pay withholds nothing: the whole share stays
to recover, as the notice `contractual_fund_share_not_withheld` says.

The payslip of the withholding is our reading: no text names it, and the firm
pays the whole sum to the fund at the enrolment. The rule starts in 2025, the
first regulation read. It is not in Terziario Confesercenti, whose fund is
Hygeia and which the regulation of Qu.A.S. does not list.

### Enrolment fee of a health fund (*quota una tantum*)

Some funds charge the employer a fee once (`ContractualFund.enrolment_fee`).
It is a cost of the firm, with the 10% solidarity contribution on it, and never
touches the pay of the worker. A run charges it only for a fund the employer
pays, also when the first month is wholly in an unpaid leave, which suspends
the monthly shares alone. Who owes it depends on the clause:

| Clause | Example | The run charges it | Not stated |
|---|---|---|---|
| at the enrolment, no word on an earlier one | Qu.A.S. in Commercio, 285.90 | in the month of hiring | |
| at the first enrolment of the worker (`first_only`) | Fontur in Terme, 15.00; Fondo Est in Pubblici esercizi and FIAVET, 15.00 (8.00 part time); Qu.A.S. in Turismo, 340.00 | in the month of hiring, unless `Employment.funds_joined_before` names the fund | charged, with the non-blocking notice `fund_first_enrolment_unknown` and the amount |
| when the firm first joins (`firm_joining`) | Fondo Est in Commercio and Autoscuole, 30.00 | in the month `EmployerProfile.funds_joined_on` gives for the fund, for each worker in force and not enrolled before | not charged, with the non-blocking notice `fund_firm_joining_unknown` and the amount, in the month of hiring |

A worker in service when a fund starts (Terme, 1 January 2025) is not charged
by any run.

A month partly in a leave owes the whole contribution: the month "non può essere
frazionato" (FAQ, on the month of leaving). The regulation leaves the employer free to go on paying at its own cost: the non-blocking notice
`contractual_fund_suspended_in_unpaid_leave` says so, with the monthly amount
and the leaves it covers.

A month whose absences without pay or unpaid sickness leave nothing to pay
has a payslip at zero:

- a fund not suspended is read like a month of vertical part time not worked:
  the fixed employer share is owed, the worker share is not withheld;
- a share in percent (the bilateral bodies, Co.Ve.L.Co. "sulle retribuzioni
  corrisposte", the contractual contribution to a pension fund) and the
  elements in place of a fund are zero with the pay.

The element is pay: part time, a partial month and the ratei of an extra month
scale it. D.Lgs. 81/2015 art. 7 c. 2 is the rule for a clause that says nothing
of the part time ("riproporzionato in ragione della ridotta entità della
prestazione lavorativa"); a part-timer has it whole only where the text says so
(`alternative_scaled: false`: CED art. 221 and Studi professionali art. 13, "non
è riproporzionabile").

Where the clause puts it in the pay ("incide su tutti gli istituti", "rientra
nella retribuzione di fatto"), `alternative_in_pay` makes it an allowance of the
month: the hour of overtime, the day of sickness, the ratei, the leave left and
the notice hold it. An element due on thirteen payments of a CCNL with fourteen
is then in the 13th. Without those words it is a sum apart. An element out of
the TFR ("escluso il TFR") stays out of it in what is measured on the pay too:
the leave paid, the notice, a holiday on a Sunday, the hours and the premiums.

A yearly amount (`annual`, e.g. Qu.A.S. after the first year) is charged a twelfth a month.
Funds that are alternative ways to meet one obligation share a `group` (the E.B.M. of
Confapi: 5 EUR for a firm with an internal RLS, 6 EUR without): the employer
names the one it pays, and naming none owes the element once. Funds paid
together with a single element share it through `alternative_in` (CADIPROF and
EBIPRO of the Studi professionali: 43 EUR for 14 months for both): the fund
that names another's element is a choice too, and not naming either owes the
element once. A fund may set
a reduced employer share for a part-timer up to a number of weekly hours
(`reduced_employer`, `reduced_up_to_weekly_hours`). A yearly amount charged
whole in one month (`charged_in_month`) is posted only on the regular run of
that month; a `welfare` fund (the flexible benefits of Federmeccanica, Confapi
and Unimatica) posts the employer amount as a non-cash benefit, an employer
cost outside the pay, its bases and the TFR. With `late_entry_whole` who is
hired, or ends the probation, later in the year has it whole in that month;
with `leaver_whole` (Confapi and Unimatica) who leaves earlier in the year has it
whole in the month of the end. Who leaves during the probation has none. A
worker in an unpaid leave for the whole month is charged it with the notice
`welfare_charged_in_unpaid_leave`: it is not due when the leave lasts the whole
period of the clause, and `Employment.funds_paid_this_year` leaves it out. A CCNL whose funds are not modelled
yet keeps its open limitation; for those, pass the amounts due in the period
as a `BilateralFundEvent`.

A provincial fund rate may have a least employer share for each worker and
month (`floor`: the A.P.E. on 160 hours, whole for a part time, not owed for a
hire after the 13th, an end before the 19th or 60 hours of absence), and a
provincial table may count an allowance of the CCNL in its hourly percentages
(`counted_allowances`: the EDR in the 4.95% and the 18.5% of Vicenza).

The employee portion of an event
reduces net pay; the employer portion increases employer cost. Under a CCNL
with a Cassa Edile, 15% of both portions of an operaio's event joins the INPS
base and the employee portion, withheld from a pay already in it, leaves it
in full (L. 153/1969 art. 12 c. 6: the worker's sums paid to the Cassa enter
at 15% only); state the quote di adesione contrattuale, and
any line the provincial Cassa leaves out of its 15%, in an event of their own
with `in_cassa_edile_share=False`. When the run pays that fund too (one of the
CCNL or of the provincial table), name it in `fund` (`"quota_nazionale"`,
`"sanedil"`, `"ape"`): the event then replaces what the run would charge. An
event without a name raises the notice `bilateral_fund_event_unnamed` when the
run pays funds, and a quota out of the 15% without a name is refused while the
run withholds one by default. For the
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
12.82, 13 EUR. An operaio hired from 1 October 2025
pays nothing for three months and four in the fourth, each on its own hours:
the closing state of each run keeps them (`state.accrual.closed_months`), so
a chain of runs needs nothing more. State
`PeriodFacts.earlier_ordinary_hours` when another provider closed those
months; what you state wins. A month that is missing, or closed without its
hours, is named by the issue `contractual_fund_earlier_hours_unknown` and the
contribution is left out. Without the hours of its own month the run has the
issue `contractual_fund_hours_unknown`; a level the table has no row for,
`contractual_fund_not_computed`; a level that leaves the category open,
`contractual_fund_category_unknown`, or `pay_category_unknown` where the CCNL
sets the pay itself by category.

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

A fund can charge a fee once at the enrolment (`EmployerFund.enrolment_fee`,
an employer and a worker share), with the first contribution. The engine posts
the contributions of every run that states the enrolment: leave
`pension_fund` out of the runs before the first contribution the fund
collects (Fonchim the month after the joining, Cometa the window below).
State the day
the worker joined in `PensionFundEnrolment.enrolled_on`; a member who joined
before the hiring owes none. Left `None`, the run that would carry the fee of
a worker who joined at the hiring has the issue
`pension_fund_enrolled_on_unknown`.

| Fund | Employer | Worker | Month of the pay |
|---|---|---|---|
| Fon.Te. | 11.88 | 3.62 | the month of joining |
| Fon.Te. (farmacie private) | 8.00 | 2.00 | the month of joining, not before the seventh month of service |
| Previmoda (pelli, calzature, concia, tessile) | 5.00 | 5.00 | the month of joining |
| Previmoda (occhialeria) | none | 2.58 | the month of joining |
| Cometa (orafi) | 5.16 | 5.16 | as Cometa below |
| Previmoda (lavanderie industriali) | none | 2.58 | the month after |
| Priamo | 5.16 | 5.16 | the month of joining |
| Previambiente (multiservizi) | 5.16 | 5.16 | the month after |
| Fondo Gomma Plastica | none | 3.62 | the month after |
| Arco | none | 10.33 | the month of joining; none for a worker who confers the TFR alone |
| Fonchim | 12.00 | 4.00 | the month after |
| Cometa | 5.16 | 5.16 | the month after for a worker who joins in the month of the hiring; else April, July, October or January, at least two months later |

A fund can owe its contributions after months of continuous service with the
employer (`EmployerFund.minimum_service_months`): Fon.Te. on the farmacie
private after six (art. 81). Before them the run confers the TFR alone; the
month in which they are completed is owed whole, with the fee of a worker who
had already joined. The service starts at
`EmploymentPeriod.uninterrupted_service_started_on`, else at the hiring; an
employment that states neither has the issue `pension_fund_service_unknown`.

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
February 2021 (orafi: after 31 December 2021) before turning 35 has an employer rate of 2.2%: state it in
`PensionFundEnrolment.young_member`. Left `None`, the run uses 2% and has
the issue `pension_fund_young_member_unknown`. The 40% TFR quota of a worker
employed before 28 April 1993 is `tfr_share` 0.4.

```python
--8<-- "docs/examples/pension_fund/example.py"
```

**API reference:** [`Employment`](../api/ccnl_engine.md),
[`WorkerCategory`](../api/inputs.md)
