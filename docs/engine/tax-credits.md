# Tax credit decisions

The ulteriore detrazione (Art. 1 c. 6 L. 207/2024) and the trattamento
integrativo (Art. 1 D.L. 3/2020) each record one `CalculationDecision` per
run in `result.decisions`, with capability `ulteriore_detrazione_lavoro` or
`trattamento_integrativo`, whenever the tax year rules put the credit in
force.  The decision is `final`, its `amount` is the **annual** entitlement
(0 when the credit is not due) and its `reason_code` names the rule branch
that produced the amount:

| Capability | `reason_code` | Amount |
|---|---|---|
| `ulteriore_detrazione_lavoro` | `income_not_above_lower_threshold` | 0 |
| `ulteriore_detrazione_lavoro` | `full_amount` | full, proportioned to the days worked |
| `ulteriore_detrazione_lavoro` | `tapered_amount` | tapered, proportioned to the days worked |
| `ulteriore_detrazione_lavoro` | `income_above_upper_threshold` | 0 |
| `trattamento_integrativo` | `full_amount` | full (income up to 15,000 EUR, IRPEF above the work deduction) |
| `trattamento_integrativo` | `irpef_not_above_work_deduction` | 0 (income up to 15,000 EUR) |
| `trattamento_integrativo` | `deductions_above_irpef` | deductions minus IRPEF, capped (15,000 to 28,000 EUR) |
| `trattamento_integrativo` | `deductions_not_above_irpef` | 0 (15,000 to 28,000 EUR) |
| `trattamento_integrativo` | `income_above_upper_threshold` | 0 |

The trattamento decision also records the signed `period_amount` paid or
recovered on the run and `recovery_in_progress`, `true` while an installment
recovery (D.L. 3/2020 art. 1 c. 3) is running.  A run that recovers part of it also
records a decision with capability `trattamento_integrativo_recovery`
(`overpayment_recovered`, `overpayment_recovery_opened`,
`overpayment_recovered_at_termination`, `installment_posted`,
`last_installment_posted`, `installment_posted_adjustment_run` or
`settled_at_termination`), amount the negative amount of the run.

On the conguaglio, at the end of the year or of the employment and on an
adjustment run after it, the engine compares the annual credit with what
the year paid, net of the installments already recovered. A plan opened on
a mid-year projection runs on only while its residual equals the excess
still paid; otherwise it ends and the conguaglio settles the balance: it
pays the credit still due, or opens a new recovery of the excess.

## Pay under a substitute tax

Pay taxed apart is outside the reddito complessivo (TUIR art. 3 c. 3 lett. a),
so it is outside every threshold and deduction measured on it. One test counts
it: whether the gross tax is above the work deduction, for the trattamento
integrativo up to 15,000 EUR. The Agenzia delle Entrate wants it there "per
evitare penalizzazioni": without it a worker would lose 1,200 EUR a year
because a raise is taxed at 5%.

| Test | Renewal increments 5% | Night, holiday, shift 15% | Premio di risultato | Source |
|---|---|---|---|---|
| Trattamento integrativo, gross tax above the work deduction (up to 15,000) | in, on both sides | in, on both sides | in, on both sides | circ. 2/E/2026 pp. 7 and 12; circ. 29/E/2020 par. 1; circ. 28/E/2016 par. 1.5; circolare di liquidazione 730/2026 par. 8.2.3.3 |
| Trattamento integrativo, thresholds of 15,000 and 28,000 | out | out | out | TUIR art. 3; circ. 28/E/2016 par. 1.5; circolare 730/2026 par. 8.2.3.2 |
| Trattamento integrativo above 15,000, deductions less gross tax | out | out | out | circolare 730/2026 par. 8.2.6.2 ("Rigo 16", the ordinary tax) |
| Somma esente, threshold of 20,000 | out | out | out | TUIR art. 3; circolare 730/2026 par. 8.3.2 and 19.33 |
| Ulteriore detrazione, 20,000, 32,000 and 40,000 | out | out | out | the same; circ. 2/E/2026 p. 7 |
| Art. 12 and 13 TUIR deductions | out | out | out | circ. 2/E/2026 p. 7; circ. 28/E/2016 par. 1.5 |
| Regional and municipal surtax | out | out | out | L. 199/2025 art. 1 cc. 7 and 10; D.Lgs. 446/1997 art. 50 c. 2; D.Lgs. 360/1998 art. 1 c. 4 |

Income other than employment, which the worker states, counts in the thresholds
and stays out of both sides of the gross tax test (circolare 730/2026 par.
8.2.3.3).

The circolare di liquidazione rules on the income of 2025, when the premio di
risultato was the only one of the three; the circulars of 2026 give the other
two the same treatment.

The trattamento integrativo speciale of the tourism sector (L. 199/2025 art. 1
c. 18) is no substitute tax: it "non concorre alla formazione del reddito", and
no test counts it.

The run records what it compared: `substitute_income`, `tested_irpef_gross` and
`tested_work_deduction` beside `irpef_gross` and `work_deduction`. The state
keeps the pay already taxed apart in `cash.earnings.renewal_taxed`,
`cash.work_time_regime.used` and `cash.fringe.pdr`; a state imported from
another provider states the first as `OpeningBalances.renewal_taxed`.

One point is written nowhere: whether the percentage of the somma esente (7.1%,
5.3% or 4.8%) applies to the pay under a substitute tax too. L. 207/2024 art. 1
c. 4 says "reddito di lavoro dipendente del contribuente". The engine leaves
that pay out. The nearest text is on another case: for the impatriati, circ.
4/E/2025 par. 1.2 applies the percentage "alla sola quota imponibile". Counted,
the pay would raise the somma esente by its percentage: 90.72 EUR a year on
1,890 EUR of increments at 4.8%.

## Ulteriore detrazione recognized and recovered

L. 207/2024 art. 1 c. 7: the employer recognizes the deduction of c. 6 "in
via automatica ... all'atto dell'erogazione delle retribuzioni e
verificano in sede di conguaglio la spettanza"; an amount not due is
recovered, and "Nel caso in cui il predetto importo sia superiore a 60
euro, il recupero dello stesso è effettuato in dieci rate di pari ammontare
a partire dalla prima retribuzione alla quale si applicano gli effetti del
conguaglio".

The deduction lowers the IRPEF withheld, so what a run recognizes is how
much lower its withholding is than the withholding without the deduction:
before the conguaglio, the share of the deduction its pay period took. It
accumulates in `state.cash.ulteriore_detrazione` (a `CreditAccount`).
Before the conguaglio a run never takes it back: a bonus that lifts the
income above the band only stops the months after it from recognizing
more, and what was recognized is found not due at the conguaglio. On the
last withholding slot:

- the account settles on the annual due;
- an excess is set against the somma esente the run pays, and a somma esente
  not due against the deduction the run gives (AdE circ. 4/E/2025 par. 1.2, pp.
  17-18: "effettuando la compensazione tra le somme a debito e quelle a
  credito"). Both amounts are on the payslip whole; only the rest can be put
  off;
- a rest up to 60 EUR stays in the conguaglio IRPEF. The 60 EUR are of the two
  credits together ("anche complessivamente considerato", p. 17): 40 EUR of one
  and 50 EUR of the other, both not due, go in installments;
- above 60 EUR the conguaglio IRPEF keeps the first of ten equal
  installments of the rest and the other nine are deferred: they open a recovery
  obligation of kind `ulteriore_detrazione_lavoro`, posted by the
  adjustment runs of the year and from the first run of the next tax year
  as a credit recovery line
  (`ulteriore_detrazione_lavoro_recovery_{N}_{run_id}`, account
  `CREDIT_RECOVERIES`), like the other c. 7 recoveries. The line is
  uncoded: it recovers IRPEF of year N after its conguaglio, and no
  codice tributo for it is verified;
- the nine installments are at most the net IRPEF of the year, surtaxes apart.
  No source has the case: the engine reads that an agent gives back no more IRPEF
  than it withheld. A year of long illness whose tax is nil defers nothing.

The run records a decision with capability
`ulteriore_detrazione_lavoro_recovery` (`overpayment_recovered`,
`overpayment_recovery_opened` or `overpayment_recovered_at_termination`,
amount the negative excess, `inputs["deferred"]`
the part left to the installments and `inputs["compensated"]` the part set
against the somma esente), and the invariant
`irpef_annual_reconciliation` counts the deferred installments with the
IRPEF withheld.

The deduction is recognized on the pay of each month, like the art. 13
deduction (art. 23 c. 2 lett. a) DPR 600/1973; c. 6: "rapportata al
periodo di lavoro"): the annual amount times the days of the month over the
days of employment in the year. A tredicesima or quattordicesima takes no
deduction (lett. b).

Metalmeccanico C3 at 33 of 40 hours in 2026 is projected at about 20,950 EUR
of taxable income, so the twelve months recognize 1,000 EUR times their
days over 365 (84.93 for 31 days, 82.19 for 30, 76.71 for February),
999.98 EUR before the conguaglio. 144 absence hours on the tredicesima
bring the final income to 19,829.55 EUR: the deduction is not due and a somma
esente of 951.82 EUR (4.8%) is. The conguaglio pays the 951.82 and recovers the
999.98: the difference, 48.16 EUR, is under 60 and nothing is deferred. The same
worker full time with a bonus of 20,000 EUR ends at 44,113.10: no somma esente
is due, 100.00 EUR are recovered on the conguaglio and nine installments
(899.98 EUR) are deferred to 2027.

When the employment ends in the tax year no payslip follows the
conguaglio at the cessation: the whole excess stays in its IRPEF
(`overpayment_recovered_at_termination`), and what the pay cannot cover is
a shortfall left to the worker (see
[Pay that does not cover the tax](fiscal.md#pay-that-does-not-cover-the-tax)). AdE
circ. 4/E/2025 par. 1.2: "In caso di cessazione del rapporto di lavoro, si
precisa che il sostituto d'imposta, in sede di conguaglio di fine rapporto,
è tenuto a recuperare i benefici fiscali non spettanti in un'unica
soluzione, indipendentemente dall'importo". The same rule settles the
somma esente and the trattamento integrativo (circ. 29/E/2020 par. 6) and
any plan still running, of this or an earlier year
(see [Payroll state](payroll-state.md#recovery-at-the-end-of-the-employment)).

An adjustment run of year N after the conguaglio posts the next
installment: it settles the cumulative balance again and withholds it less
what is still deferred after the installment (decision reason
`installment_posted_adjustment_run`). If the balance falls below that, the
plan closes and the balance settles the year
(`recovery_absorbed_by_conguaglio`).

The other decisions a run can record are `worker_category` (the category
used and its origin: `declared` on the employment or `fixed_by_level`),
`seniority` (on every run: `not_applicable_by_contract`, `zero_confirmed`,
`increments_applied`, or `required_fact_missing` when the level needs the
recognised seniority and none is given, see
[Pay components](pay-components.md)), `apprenticeship_scaling` (`percentage_applied`
with the percentage and the scaled and unscaled components, only for a
percentage apprenticeship track), `family_deductions` (`deductions_applied`,
`no_deduction_due`, `required_fact_missing` when the reddito complessivo or
a condition of a dependant is unknown, or
`estimated_income_at_conguaglio`, only with a family composition, see
[Family deductions](fiscal-adjustments.md#family-deductions-art-12-tuir)), `bonus_pdr`
(`substitute_tax_applied` or `annual_limit_reached`, only for a bonus routed
to the PdR substitute tax), `fringe_benefit` (`within_threshold`,
`above_threshold` or `above_threshold_retroactive`, one per `FringeEvent`,
see [Fringe benefits](work-rules-taxed-events.md#fringe-benefits)) and the substitute tax
regimes described in [Substitute tax regimes](substitute-tax-regimes.md).
