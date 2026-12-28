# Bilateral fund reference

Use this reference when a contract declares a bilateral fund. For example, a fund without an alternative is posted whether or not the employer names it.

Use [Employer funds](pay-components-funds.md#bilateral-funds-fondi-bilaterali)
to decide what to declare. This page details the fund rules and examples.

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
[Pension funds](pay-components-funds.md#pension-funds-previdenza-complementare) instead.  A CCNL that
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

