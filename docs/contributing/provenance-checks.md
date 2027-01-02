# Controlli sulla provenienza

Vuoi controllare lo schema prima di aggiornare le prove? Esegui lo stesso comando usato in CI dalla radice del repository. L’esempio stampa zero se il controllo va a buon fine.

```python
from subprocess import run

check = run(
    ["uv", "run", "python", "scripts/provenance/check.py", "--schema"],
    capture_output=True, check=True,
)
print(check.returncode)
```

Risultato:

```text
0
```

## Controlli { #enforcement }

- **Caricamento.** Un CCNL schema-0.6 senza scheda per livello, periodo retributivo, indennità, blocco scatti o periodo delle mensilità aggiuntive non si carica. Nessun file CCNL, fiscale, INPS o delle addizionali si carica se l'etichetta supera le sue prove (vedi [provenienza](../trust/provenance.md#a-label-never-outruns-its-evidence)): il loader solleva `DataIntegrityError`.
- **CI, schema.** `scripts/provenance/check.py --schema` elenca ogni `missing` e respinge:

    - regole pagabili del bundle senza scheda o con stato ignoto;
    - prove insufficienti, stato di verifica non giustificato ed etichette eccessive;
    - regole `assumed` o `missing` nel file di un CCNL verificato;
    - id diversi da `ccnl/<ccnl_id>`.

    Nessuna baseline ammette questi errori. `tests/knowledge/italian_payroll_engine/bundle/validators/test_data_quality.py` verifica lo stesso inventario.
- **CI, prove.** `scripts/provenance/check.py --evidence` confronta il bundle con `scripts/provenance/baseline.json`, elenco di regole pagabili `assumed` o `missing` e limiti aperti. Valuta ogni regola, non lo stato peggiore della funzione. Respinge nuove voci, stati peggiori della baseline e voci ormai non più valide. I conteggi per funzione e CCNL non aumentano; compaiono anche nella [matrice delle funzioni](../contracts/capability-matrix.md).
- **Durante l'esecuzione.** Una funzione che legge una regola `missing` aggiunge `rule_source_missing` con il nome della regola e rende il risultato `incomplete`. `result.capability_report.rule_sources` indica per ogni funzione eseguita lo stato peggiore delle regole lette. `assumed` o `missing` crea un blocco `rule_source_weak`: il risultato non è pagabile. Vedi [garanzie](../trust/reading-a-result.md).

## Aggiornare la baseline delle prove { #updating-the-evidence-baseline }

Dopo aver documentato una regola o risolto un limite, riduci la baseline e includila nella modifica dei dati:

```bash
python scripts/provenance/check.py --update-baseline
```

Il comando non aggiunge voci. Una nuova regola `assumed` o `missing`, per esempio un CCNL senza `parameters.accrual_rule` registrato come `missing`, richiede un'opzione esplicita e una giustificazione nella pull request:

```bash
python scripts/provenance/check.py --update-baseline --allow-growth
```
