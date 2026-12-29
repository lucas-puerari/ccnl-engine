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

| Capacità | Motivi | Regola | Input principali e importo |
|---|---|---|---|
| `base_salary` | `pay_chain_applied`, `pay_chain_prorated`, `partial_month_rule_missing`, `monthly_pay_posted_by_another_run`, `vertical_part_time_month_not_worked` | `<ccnl>:levels[<code>].base_salary[<tranche>]`; con riproporzionamento anche `<ccnl>:work_rules.absence_rules` e, per `by_hourly`, `<ccnl>:hourly_divisor[<tranche>]` | `minimum`, `seniority`, `allowances`, `allowance_codes`, `apprenticeship`; per mese parziale `employed_from`, `employed_until`, `divisor_method`, `payable_days`, `divisor`. Lordo della catena; `None` e `provisional` se manca la regola per mese parziale; 0.00 nell'esecuzione di cessazione dopo quella ordinaria dello stesso mese, nell'esecuzione di rettifica o in un mese non lavorato nel part time verticale |
| `inps_employee` | `rates_applied`, `minimum_base_undetermined`, `domestic_hourly_rates` | `<inps>:inps`, `<inps>:apprentice` o `<inps>:domestic_contributions`, più `<inps>:inps.minimum_base` | `base` elevato al minimo, `ytd_base`, `ivs_ceiling` (`applied`, `not_applied`, `undetermined`), `actual_base`, `minimum_base`, `minimum_base_bound`, `minimum_base_reason` (`above_minimum`, `raised_to_minimum`, `apprentice_excluded`, `category_excluded`, `extra_month` o il motivo per cui è indeterminato), `rate`. Contributi lavoratore; `None` e `incomplete` se massimale indeterminato o minimo indeterminato |
| `inps_employer` | Come sopra | Come sopra | Stessi input con `rate` del datore; contributi del datore, stessa gestione dell'incertezza |
| `ivs_ceiling_eligibility` | `first_enrolment_after_1995`, `contributory_option`, `enrolled_before_1996`, `ceiling_not_reached`, `required_fact_missing` | `<inps>:inps.ceiling` | `first_enrolled_on`, `contributory_option`, `cohort_start`, `legal_basis`, `ceiling`, `ytd_base`, `period_base`, `ceiling_applies`; se manca il fatto anche `employee_capped`, `employee_uncapped`, `employer_capped`, `employer_uncapped`. Importo `None` |
| `tfr` | `accrued` | `<tax>:tfr`; se il settore lo detrae, `<tax>:tfr.additional_ivs` | `base`, `accrual_divisor`, `quota`, `additional_ivs_base`, `additional_ivs_rate`, `additional_ivs_deduction`, `treasury_fund` (`true`, `false`, `unknown`), `account` (`tfr_accrual`, `tfr_treasury_fund`, `pension_fund_tfr`), `fund_share` (quota al fondo pensione, 0 se assente). Quota TFR in azienda, Fondo Tesoreria o fondo pensione, meno 0,50% IVS aggiuntivo (art. 3 c. 16 L. 297/1982); apprendisti esenti dallo 0,50% e quota intera (INPS circ. 70/2007 nota 5) |
| `tfr_revaluation` | `revalued`, `no_opening_fund`, `required_fact_missing`, `fund_of_another_year`, `termination_not_computed`, `price_index_not_published`, `negative_rate` | `tax/<year>/tfr-revaluation:rate` | `moment` (`year_end`, `termination`), `fund`; se calcolato `fixed_rate`, `index_share`, `previous_december_index`, `december_index`, `link_coefficient`, `rate`, `substitute_tax_rate`, `substitute_tax`, `net_revaluation`; alla cessazione `months`, `ended_on`, `month_index` invece di `december_index`. Rivalutazione del fondo al 31 dicembre (art. 2120 c. 4 c.c.) nell'esecuzione ordinaria di dicembre o in quella di cessazione; `incomplete` e senza importo salvo `revalued` o `no_opening_fund`. Non contabilizzata |
| `irpef` | `withheld`, `refunded`, `nothing_due` | `<tax>:irpef_brackets` | `projected_taxable`, componenti annuali, `withholding_due`, `withholding_slots`, `decisions`. IRPEF dell'esecuzione prima del limite della retribuzione |

`ivs_ceiling_eligibility` compare in ogni esecuzione le cui regole INPS prevedono un massimale, non nei CCNL domestici. Spiega l'applicabilità del massimale (art. 2 c. 18 L. 335/1995), indicando il valore del massimale e la sua fonte INPS nel bundle; l'importo della decisione è `None`. Senza storia contributiva usa `ceiling_not_reached` finché i due rami coincidono; superata la soglia usa `required_fact_missing` (`provisional`), simula il ramo senza massimale e lascia le decisioni INPS `incomplete` senza importo.

L'input `apprenticeship` di `base_salary` indica la decisione `apprenticeship_scaling` quando si applica una percentuale. `seniority` ha sempre una propria decisione: `not_applicable_by_contract`, `zero_confirmed`, `increments_applied` o `required_fact_missing`. L'IRPEF è la quota del conguaglio progressivo prima del limite della paga. Se non c'è capienza, `withholding_shortfall` registra il rinvio alle esecuzioni successive. `decisions` indica i crediti che riducono l'imposta annua: detrazioni familiari, ulteriore detrazione, trattamento integrativo e credito per imposte estere.

Se la ritenuta riproporziona ai giorni il minimo dell'art. 13 TUIR al di sotto del minimo intero, `irpef` registra anche `minimum_proportioned_to_days`, regola `tuir-art13-c1-a-minimum`, senza importo. Gli input sono `taxable_income`, `eligible_work_days`, `contract`, `minimum` e `tax_return_balance`, quota del minimo riconosciuta dalla dichiarazione (istruzioni CU 2026, punto 367; [regole fiscali](../engine/fiscal.md)). Un datore non sostituto d'imposta conserva solo `not_withholding_agent` per `irpef`.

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
