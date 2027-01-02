# Prove per i casi di riferimento

Vuoi sapere se un caso prova una trascrizione o un risultato indipendente? Controlla `verification` e gli importi in `axes`. Esegui il codice dalla radice del repository.

```python
import json
from pathlib import Path

folder = Path("tests/knowledge/italian_payroll_engine/period/reference_case")
case = json.loads((folder / "concia-unic_d2_2026.json").read_text())
print(case["verification"], *case["axes"])
```

Risultato:

```text
source_linked base_salary
```

## Stato di verifica dei casi di riferimento { #reference-case-verification-status }

Per ogni nuova funzione aggiungi `provenance` alla regola JSON e attesi indipendenti dal motore: una tabella firmata, un esempio ufficiale o un calcolo manuale formulato diversamente. Gli attesi copiati dal motore scoprono solo regressioni. `test_reference_cases.py` esegue i casi con `PayrollEngine`. I casi tabellari verificano al centesimo solo minimo, indennità fisse e lordo citati nella tabella. I calcoli a mano di un cedolino intero (oracoli) stanno a parte: vedi [prove di correttezza](quality-checks.md#software-correctness-evidence).

Ogni caso dichiara `verification`:

| Valore | Significato | `source` |
|---|---|---|
| `verified` | Attesi confrontati con cedolino reale, esempio ufficiale o, se non disponibili, [cedolino generato](#a-payslip-generated-by-another-program) | Obbligatorio: `kind`, riferimento immutabile, `verified_by`, `verified_at`, `independence` |
| `source_linked` | Caso collegato alla fonte primaria, senza confronto con un cedolino | Obbligatorio |

In `axes` indica i risultati completi (`base_salary`, `gross`, `employee_contributions`, `employer_contributions`, `tax`, `net`, `tfr`, `employer_cost`). In `elements` indica componenti (`fixed_allowances`, `contribution_base`, `taxable_income`, `gross_irpef`, `tax_deductions`, `tax_credits`, `tax_surcharges`) e aliquote (`hourly_percentages`, `employee_inps_rate`, `employer_inps_rate`).

Ogni atteso corrisponde a un elemento o risultato dichiarato e ogni dichiarazione ha un atteso. Indennità fisse non provano `gross`; aliquota INPS non prova i contributi.

Per un caso `verified`, `source` registra `kind` (`observed_payslip`, `official_worked_example`, `provider_output`), riferimento immutabile (`sha256` o `path` versionato), `verified_by`, `verified_at`, `independence` e `tolerance`.

Un caso dalla stessa tabella firmata modellata dal bundle è `source_linked`, non `verified`: controlla la trascrizione, non il motore.

`tests/knowledge/italian_payroll_engine/bundle/validators/test_data_quality.py` respinge valori assenti o ignoti, casi senza oggetto `source` e input o attesi diversi da quelli eseguiti. In CI `scripts/provenance/check.py` valida i casi, conta gli stati, respinge la rimozione di `source` e regole pagabili prive di provenienza.

Non rigenerare gli attesi dal motore: modificarli richiede una revisione del JSON.

#### Cedolino prodotto da un altro programma { #a-payslip-generated-by-another-program }

Se mancano cedolini reali ed esempi ufficiali, usa un cedolino calcolato da un altro programma su dati fittizi: caso `verified` con `source.kind` pari a `provider_output`. È prova più debole: nessuno ha ricevuto quella paga, il programma può leggere la regola come noi e i dati inseriti da noi non provano nulla. Si conta separatamente in `verification.generated_cases`, con grandezza `program_compared`, mai come cedolino osservato.

Registra il confronto una volta nel [pacchetto di validazione](../trust/validation-packet.md) indicato da `source.path`: programma e versione, data ISO delle tabelle in `versions.provider`, `sha256` del cedolino, input, importi del motore ed esito per totale.

Un totale derivato dai dati inseriti da noi (tabella o aliquote) resta `pending` con motivo e non copre nulla. Il caso contiene gli importi `expected` del cedolino e le cause delle differenze. `scripts/provenance/reference_case/generated.py` richiede:

- lordo, contributi dipendente, imposta, netto e TFR, con `tolerance` non oltre 0,05; imposta, netto e TFR calcolati dal programma non possono essere `pending`;
- per ogni totale spiegato, `differences` con cause distinte, ciascuna con `amount` (motore meno cedolino), `document`, `page` e `quote`; la somma spiega l'intera differenza. Il motore deve restituire l'importo del pacchetto al centesimo.

Se esiste un cedolino reale o un esempio ufficiale, mantieni quello: il controllo rifiuta il cedolino generato aggiuntivo.

#### Retribuzione inserita da noi { #a-pay-entered-by-us }

Se non ci sono cedolino indipendente, esempio ufficiale né tabella di un programma, un CCNL può essere `ai_verified` solo se:

- una revisione `separate_model` legge tutta la tabella retributiva sul testo firmato;
- il programma calcola contributi, imposta, netto e TFR sulla retribuzione inserita da noi, spiega ogni differenza al centesimo e un caso `source_linked` conserva la paga;
- minimo, lordo e costo del datore di lavoro restano `pending` nel pacchetto e in `scripts/provenance/readiness/baseline.json`; una nota nel file dice che nessuna fonte indipendente conferma la paga.
