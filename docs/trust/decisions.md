# Decisioni e versioni { #decisions-and-versioning }

Usa le decisioni per risalire da ogni importo del cedolino alla regola applicata. Fissa la versione del pacchetto per riprodurre il calcolo.

## Decisioni e attribuzione { #decisions-and-attribution }

`result.decisions` spiega gli importi riga per riga. Ogni importo contabilizzato ha almeno una `CalculationDecision` che indica capacità, regola, versione, fonte, input normalizzati e importo; altrimenti il controllo `amount_has_decision` fa fallire l'esecuzione.

| Campo | Cosa indica | Quando serve |
|---|---|---|
| `capability` | Funzione del catalogo, per esempio `base_salary`, `irpef`, `overtime` | Identificare chi decide |
| `status` | `final`, `provisional`, `incomplete`, `rejected` | Valutare il calcolo |
| `reason_code` | Motivo, per esempio `withheld` | Capire il ramo scelto |
| `rule`, `rule_version` | Regola pagabile e versione del ruleset | Riprodurre il risultato |
| `source` | Fonte normativa, se registrata nel bundle | Verificare la regola |
| `inputs` | Input normalizzati, decimali e stringhe | Controllare i fatti |
| `amount` | Importo prodotto o `None` | Spiegare la cifra |
| `origin` | `engine` per regola del bundle o di legge, `caller_supplied` per valore fornito | Distinguere le origini |

### Fasi di base { #base-stages }

Ogni esecuzione registra una decisione per fase di base. La regola pagabile è quella indicata dal rapporto sulle capacità; la fonte è la posizione di provenienza della regola. Altre decisioni sugli stessi importi sono richiamate, non duplicate.

| Capacità | Motivi | Regola | Input principali |
|---|---|---|---|
| `base_salary` | `pay_chain_applied`, `pay_chain_prorated`, `partial_month_rule_missing`, `monthly_pay_posted_by_another_run`, `vertical_part_time_month_not_worked` | `<ccnl>:levels[<code>].base_salary[<tranche>]` | `minimum`, `seniority`, `allowances`, `allowance_codes`, `apprenticeship` |
| `inps_employee`, `inps_employer` | `rates_applied`, `minimum_base_undetermined`, `domestic_hourly_rates` | `<inps>:inps`, `<inps>:apprentice` o `<inps>:domestic_contributions`, più `<inps>:inps.minimum_base` | `base`, `ytd_base`, `ivs_ceiling`, `actual_base`, `minimum_base`, `minimum_base_bound`, `minimum_base_reason`, `rate` |
| `ivs_ceiling_eligibility` | `first_enrolment_after_1995`, `contributory_option`, `enrolled_before_1996`, `ceiling_not_reached`, `required_fact_missing` | `<inps>:inps.ceiling` | `first_enrolled_on`, `contributory_option`, `cohort_start`, `legal_basis`, `ceiling`, `ytd_base`, `period_base`, `ceiling_applies` |
| `tfr` | `accrued` | `<tax>:tfr`; se il settore lo detrae, `<tax>:tfr.additional_ivs` | `base`, `accrual_divisor`, `quota`, `additional_ivs_base`, `additional_ivs_rate`, `additional_ivs_deduction`, `treasury_fund`, `account`, `fund_share` |
| `tfr_revaluation` | `revalued`, `no_opening_fund`, `required_fact_missing`, `fund_of_another_year`, `termination_not_computed`, `price_index_not_published`, `negative_rate` | `tax/<year>/tfr-revaluation:rate` | `moment`, `fund` |
| `irpef` | `withheld`, `refunded`, `nothing_due` | `<tax>:irpef_brackets` | `projected_taxable`, componenti annuali, `withholding_due`, `withholding_slots`, `decisions` |

- **`base_salary`.** Se riproporziona, la regola è anche `<ccnl>:work_rules.absence_rules` e, per `by_hourly`, `<ccnl>:hourly_divisor[<tranche>]`. Un mese parziale aggiunge `employed_from`, `employed_until`, `divisor_method`, `payable_days`, `divisor`. Importo: il lordo della catena, `None` e `provisional` senza regola per il mese parziale. È 0.00 nell'esecuzione di rettifica, in un mese non lavorato nel part time verticale e nell'esecuzione di cessazione dopo quella ordinaria dello stesso mese.
- **`inps_employee` e `inps_employer`.** `base` è l'imponibile elevato al minimo. `ivs_ceiling` vale `applied`, `not_applied` o `undetermined`; `minimum_base_reason` vale `above_minimum`, `raised_to_minimum`, `apprentice_excluded`, `extra_month` o il motivo per cui è indeterminato. `rate` è del lavoratore o del datore. Massimale o minimo indeterminati: `None` e `incomplete`.
- **`ivs_ceiling_eligibility`.** Se manca il fatto, anche `employee_capped`, `employee_uncapped`, `employer_capped`, `employer_uncapped`. Importo `None`.
- **`tfr`.** `treasury_fund` vale `true`, `false` o `unknown`; `account` vale `tfr_accrual`, `tfr_treasury_fund` o `pension_fund_tfr`; `fund_share` è la quota al fondo pensione, 0 se assente. Importo: la quota TFR in azienda, nel Fondo Tesoreria o nel fondo pensione, meno 0,50% IVS aggiuntivo (art. 3 c. 16 L. 297/1982). Gli apprendisti ne sono esenti: quota intera (INPS circ. 70/2007 nota 5).
- **`tfr_revaluation`.** `moment` vale `year_end` o `termination`. Se calcolata, ci sono anche `fixed_rate`, `index_share`, `previous_december_index`, `december_index`, `link_coefficient`, `rate`, `substitute_tax_rate`, `substitute_tax`, `net_revaluation`; alla cessazione `months`, `ended_on`, `month_index` invece di `december_index`. Rivaluta il fondo al 31 dicembre (art. 2120 c. 4 c.c.) nell'esecuzione ordinaria di dicembre o in quella di cessazione. Salvo `revalued` o `no_opening_fund`, è `incomplete` e senza importo. Non si contabilizza.

`ivs_ceiling_eligibility` dice se il massimale (il tetto dei contributi pensione) vale per te (art. 2 c. 18 L. 335/1995), con valore e fonte INPS nel bundle; importo `None`. Compare dove le regole INPS prevedono un massimale, non nei CCNL domestici.

Se manca la storia contributiva, il motivo è `ceiling_not_reached` finché con e senza massimale il risultato è lo stesso. Superata la soglia diventa `required_fact_missing` (`provisional`): il motore calcola senza massimale e lascia le decisioni INPS `incomplete`, senza importo.

Con una percentuale, `apprenticeship` di `base_salary` rimanda alla decisione `apprenticeship_scaling`. `seniority` ha sempre una propria decisione: `not_applicable_by_contract`, `zero_confirmed`, `increments_applied` o `required_fact_missing`.

L'importo di `irpef` è la quota dell'esecuzione nel conguaglio progressivo (il ricalcolo sull'anno), prima del limite della paga. Se la paga non basta, `withholding_shortfall` rinvia l'imposta alle esecuzioni successive. `decisions` indica i crediti che riducono l'imposta annua: detrazioni familiari, ulteriore detrazione, trattamento integrativo e credito per imposte estere.

Se la ritenuta riproporziona ai giorni il minimo dell'art. 13 TUIR (la detrazione minima) sotto quello intero, `irpef` registra anche `minimum_proportioned_to_days` (regola `tuir-art13-c1-a-minimum`, senza importo). Gli input sono `taxable_income`, `eligible_work_days`, `contract`, `minimum` e `tax_return_balance`, quota del minimo riconosciuta dalla dichiarazione (istruzioni CU 2026, punto 367; [regole fiscali](../engine/fiscal.md)). Un datore non sostituto d'imposta conserva solo `not_withholding_agent` per `irpef`.

### Valori forniti dal chiamante { #caller-supplied-values }

Alcuni eventi riportano aliquote o importi che il motore applica come forniti dal chiamante, anche quando il bundle potrebbe contenere una regola. La decisione ha `origin` `caller_supplied`, `source` assente, regola `request:events[<index>].<Event>`, versione `request` e input `fields` con valori forniti e, se presente, il confronto col bundle.

| Evento | Capacità | Motivo | Campi forniti | Confronto |
|---|---|---|---|---|
| `OvertimeEvent` | `overtime` | `caller_supplied_rate` | `hourly_rate`, `multiplier` se presenti | Fasce del `kind`, `bundle_band[<code>]`, `caller_supplement` (moltiplicatore meno 1), `bundle_hourly_divisor` |
| `NightShiftEvent` | `night_work` | `caller_supplied_amount` | `supplement_amount` | Fasce notturne |
| `HolidayWorkEvent` | `holiday_work` | `caller_supplied_amount` | `supplement_amount` | Fasce del tipo |
| `ShiftWorkEvent` | `shift_work` | `caller_supplied_amount` | `supplement_amount` | Fasce e indennità per turno |
| `AbsenceEvent` | `absence` | `caller_supplied_rate` | `hourly_rate` | `bundle_hourly_divisor` |
| `SickLeaveEvent` | `sickness` | `caller_override` | `amount` | Nessuno |
| `ArrearsEvent` | `contract_renewal_arrears` | `caller_supplied_rate` | `separate_tax_rate` | Nessuno |
| `TerminationTFREvent` | `termination_tfr` | `caller_override` | `amount`, `separate_tax_rate` se presenti | Nessuno |
| `BilateralFundEvent` | `bilateral_funds` | `caller_supplied_amount` | `employee_amount`, `employer_amount` | Nessuno |
| `BonusEvent` | `bonus` | `caller_declared_amount` | `amount` | Nessuno |
| `WelfareEvent` | `welfare` | `caller_declared_amount` | `amount` | Nessuno |

Una fascia `percentage` indica la maggiorazione (`0.15` per 15%), non il moltiplicatore; nello straordinario leggi anche `caller_supplement`. Se nel bundle manca un valore confrontabile, compare `not_in_bundle`. Bonus e welfare sono fatti dichiarati, non regole: attribuiscono l'importo ma non vengono segnalati come regole fornite. `caller_override` per malattia sostituisce `sickness` nativa; importo o aliquota TFR sostituiscono `termination_tfr`: sono segnalati e il risultato non è mai pagabile. Il fringe benefit mantiene la decisione `fringe_benefit`.

Prevalgono sempre i valori del chiamante. Il confronto non cambia la cifra. Per lo straordinario, se il moltiplicatore non corrisponde a nessuna fascia del `kind`, l'esecuzione è `provisional` con `caller_multiplier_differs_from_ccnl`. Senza moltiplicatore si usa la fascia CCNL: il motore registra `ccnl_overtime_band_applied` con la fascia e la decisione fornita cita solo `hourly_rate` ([regole sul lavoro](../engine/work-rules.md#overtime-multiplier)).

La decisione fornita non traccia la capacità: lo fa l'evento, se ha prodotto un effetto. Il rapporto elenca i campi in `caller_supplied`, separati da `rule_sources`, senza qualificare la capacità `verified` o `derived`. Ciascuna produce un blocco `caller_supplied_rule` finché i valori non sono verificati fuori dal motore ([garanzia](reading-a-result.md#payability-rules)). La [matrice](../contracts/capability-matrix.md) le marca `caller-supplied`.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import Permanent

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
                OvertimeEvent(
                    date(2026, 3, 10), Decimal(10), Decimal("15.00"), Decimal("1.25")
                ),
            )
        ),
    )
)
for decision in result.decisions:
    print(decision.capability, decision.origin.value, decision.reason_code)
print(result.capability_report.caller_supplied)
# {'overtime': ('hourly_rate', 'multiplier')}
print([(b.code.value, b.feature) for b in result.blockers if b.feature == "overtime"])
# [('caller_supplied_rule', 'overtime')]
```

Qui `1.25` (`caller_supplement` `0.25`) corrisponde alla fascia feriale metalmeccanica `OT_DIURNO` `0.25`; l'altra, `OT_DIURNO_EXTRA`, vale `0.30`. Lo straordinario è 10 * 15.00 * 1.25 = 187.50. Non compare `caller_multiplier_differs_from_ccnl`; comparirebbe con `1.40`.

### Controllo dell'attribuzione { #attribution-invariant }

`amount_has_decision` associa ogni movimento non nullo del libro contabile alle capacità autorizzate e richiede almeno una loro decisione.

- `CASH_EARNINGS`, `NON_CASH_BENEFITS`, `EMPLOYEE_DEDUCTIONS` seguono il tipo di voce: paga base, indennità e ratei di mensilità aggiuntive a `base_salary`; straordinario a `overtime`; trattenuta per assenza a `absence` o `sickness`.
- Gli altri movimenti seguono il conto: `EMPLOYEE_CONTRIBUTIONS` a `inps_employee`; `ORDINARY_TAX` a `irpef`, `withholding_shortfall` o `shortfall_deferral`; `SURTAX` alle addizionali regionale e comunale o a `withholding_shortfall` per addizionali rinviate da un'esecuzione precedente; `TFR_ACCRUAL`, `TFR_TREASURY_FUND`, `PENSION_FUND_TFR` a `tfr`.

Anche una voce o un conto senza capacità associata viola il controllo. Per una nuova registrazione indica la capacità che la decide in `italian_payroll_engine.reconciliation.attribution.validators`.

## Versioni {#versioning}

Ogni calcolo conserva le versioni esatte dei ruleset. Con il `result` dell'esempio precedente:

```python
from italian_payroll_engine import engine_version

print(result.bundle_version)  # knowledge-base version of the calculation
print(engine_version)  # engine package version
for decision in result.decisions:
    print(decision.capability, decision.rule, decision.rule_version)
```

Ogni decisione indica `rule` e `rule_version`, per esempio `tax/variable-pay-rules/2026` alla versione `2026.1`. Per riprodurre il risultato fissa la stessa versione di `italian-payroll-engine`: contiene anche il bundle.
