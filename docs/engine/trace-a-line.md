# Segui una voce del cedolino { #tracing-a-payslip-line }

Usa questa pagina quando un importo del cedolino non torna e vuoi trovare la regola nel codice. Per una voce INPS, parti da `run_contributions`; puoi fermarti a ogni funzione qui indicata e leggere in `result.decisions` la regola e i dati usati.

## Il percorso comune a ogni calcolo { #the-common-path-of-every-run }

1. `api.py`: `PayrollEngine.calculate_period` controlla l'input e apre il contesto decimale della chiamata.
2. `period/input/services.py`: `period_request` converte il `PeriodInput` pubblico in `PeriodCalculationRequest` interno.
3. `period/services.py`: `calculate_period` esegue contesto, eventi, importi, registrazione e risultato.
4. `period/context/request/services.py`: `build_context` carica CCNL, livello e regole dell'anno in `RunContext`.
5. `period/step/services.py`: `run_events` valorizza gli eventi; `run_amounts` calcola gli importi.
6. `period/step/input/services.py`: `amounts_input` raccoglie in `_AmountsInput` retribuzione, giorni, stato e dati necessari.
7. `period/amount/services.py`: `_compute_amounts` calcola nell'ordine contributi, TFR, imponibile, IRPEF e addizionali.

## Trova la regola per ogni totale { #from-there-by-total }

| Totale | Funzione | Regole |
|---|---|---|
| Lordo e voci retributive | `period/step/services.py` `run_events`, poi le voci di `compensation/` | Tabelle CCNL del livello (`agreement/`), scatti (`seniority/`), mensilità aggiuntive (`extra_month/`) |
| Contributi INPS | `contribution/services.py` `run_contributions` | `contribution/rules.py`, aliquote annuali in `YearRules.inps` (fascia per numero di dipendenti in `contribution/headcount/rules.py`) |
| Rateo TFR | `contribution/tfr/services.py` `tfr_accrual` | `severance/`: divisore, trattenuta IVS dello 0.50%, compensazione in `severance/relief/services.py` |
| Imponibile | `irpef/taxable/services.py` | Importi esenti in `withholding/agent/services.py` |
| IRPEF | `irpef/services.py` `withhold_irpef`, poi `irpef/computation/services.py` `compute_tax` | Scaglioni (`irpef/rules.py`), detrazione art. 13 (`irpef/deduction/rules.py`), IRPEF netta (`irpef/net/rules.py`), crediti (`tax_credit/`) |
| Addizionali | `surtax/rules.py` `run_surtax` | Tabelle in `surtax/stage/rules.py`, conguaglio e acconto in `surtax/conguaglio/rules.py` |
| Netto | `withholding/cap/services.py` `run_net` | Registrazioni contabili scritte da `period/posting/services.py` |
| Costo del datore di lavoro | `period/result/services.py` `assemble_result` | Contributi del datore di lavoro (incluso il premio INAIL), TFR, fondi e altre voci a suo carico nelle registrazioni, meno gli anticipi recuperati da un istituto (`period/result/rules.py` `recovered_advances`) |

## Leggi una decisione { #reading-a-decision }

Il risultato contiene una `CalculationDecision` per ogni funzionalità valutata. `capability`, `rule` e `rule_version` identificano la regola; `inputs` indica i valori letti; `reason_code` spiega l'importo. Trova la decisione del totale errato, poi apri la regola nella tabella. Se manca la decisione, guarda le registrazioni e ferma `run_events` o `run_amounts` sul totale.

Per esempio, seleziona la decisione sugli scatti di un cedolino ordinario:

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()
result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
matches = [d for d in result.decisions if d.capability == "seniority"]
for decision in matches:
    print(decision.rule, decision.inputs)
```

Altre decisioni:

| `capability` | `reason_code` e significato |
|---|---|
| `worker_category` | Categoria dichiarata o determinata dal livello |
| `seniority` | `not_applicable_by_contract`, `zero_confirmed`, `increments_applied` o `required_fact_missing` |
| `apprenticeship_scaling` | `percentage_applied`, con le componenti ridotte |
| `family_deductions` | `deductions_applied`, `no_deduction_due`, `required_fact_missing` o `estimated_income_at_conguaglio`. Leggi [le detrazioni per familiari](fiscal-adjustments.md#family-deductions-art-12-tuir) |
| `bonus_pdr` | `substitute_tax_applied` o `annual_limit_reached` |
| `fringe_benefit` | `within_threshold`, `above_threshold` o `above_threshold_retroactive` per ogni `FringeEvent`. Leggi [i fringe benefit](work-rules-taxed-events.md#fringe-benefits) e [i regimi di imposta sostitutiva](substitute-tax-regimes.md) |

Leggi `reason_code` per distinguere una regola applicata da un dato mancante.
