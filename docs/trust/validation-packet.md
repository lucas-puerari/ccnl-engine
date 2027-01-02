# Pacchetti di validazione

Vuoi documentare quali importi del motore coincidono con un risultato indipendente? Registra un confronto per totale. Esegui l’esempio dalla radice del repository. Il pacchetto mostra che il fornitore ha calcolato il netto, non il costo del datore.

```python
import json
from pathlib import Path

folder = Path("tests/knowledge/italian_payroll_engine/period/validation_packet")
packet = json.loads((folder / "metalmeccanico-federmeccanica_ordinary_month.json").read_text())
print(packet["provider_status"])
for name in ("net", "employer_cost"):
    print(name, name in packet["provider"]["totals"], name in packet["provider"]["pending"])
```

Risultato:

```text
reconciled
net True False
employer_cost False True
```

## Cosa dichiara un pacchetto { #what-a-packet-declares }

Aggiungi il JSON in `tests/knowledge/italian_payroll_engine/period/validation_packet/`. `scripts/provenance/check.py --schema` rifiuta i pacchetti incompleti.

| Sezione | Cosa registrare |
| --- | --- |
| `artifact` | `id`, `kind` e `sha256` del risultato di confronto. |
| `provenance` | `source`, `obtained_on`, `independence`, `anonymisation`, `retention`: fonte, data, indipendenza, anonimizzazione e diritto di conservazione. |
| `inputs` | `scenario` e dati per ripetere il cedolino: contratto, livello, date, organico, tipo di rapporto, domicilio fiscale, ore ed eventi. |
| `outputs` | Per totale: `output`, `value`, `perimeter`, `tolerance`, `rounding`, `result`, `explanation`. |
| `review` | `reviewer`, `date`, `owner` e `review_by`. Indica ruoli, non nomi. |
| `versions` | Versioni di `engine`, `bundle` e `provider`. |
| `limits` | Facoltativo: `limit` e `text_evidence` indicano che cosa la prova non dimostra. |

Scegli `ordinary_month`, `partial_month`, `variable`, `extra_month`, `annual_conguaglio`, `termination` o `employer_cost` come `scenario`.

Indica anche i fatti che servono al calcolo:

- `family_composition` (`none` se non ci sono familiari);
- `employment_sector`, `contractual_funds`, `provincial_pay_element`;
- `territorial_elements` (importo mensile per codice);
- anzianità e `tfr_fund` (fondo, rivalutazioni e acconti a fine anno precedente);
- `contributable_hours`, nel lavoro domestico: le ore pagate del mese soggette a INPS;
- `opening: zero_balances_at_january`: nessun residuo dell’anno prima, e stessi dati per i mesi già calcolati;
- `leave_carried: none` quando non ci sono ferie residue. Senza il dato, il motore non le paga alla cessazione.

`inail_rate` è facoltativo: stringa decimale non negativa in per mille dalla posizione del datore, o `not_applicable` se il premio non è dovuto. Nella maggior parte dei casi sintetici `employer_cost` questo dato manca e compare il blocco `missing_fact inail_rate`, che riguarda solo il costo del datore. Molti di questi casi hanno anche altri blocchi per fatti mancanti. Un totale INPS senza INAIL non dimostra l’esenzione.

## Ogni totale separatamente { #each-output-on-its-own }

Scegli `base_salary`, `gross`, `employee_contributions`, `employer_contributions`, `tax`, `net`, `tfr` o `employer_cost`. Un’aliquota non prova i contributi e il netto non prova il costo del datore. Dichiara perimetro, tolleranza in euro e arrotondamento (`half_up_cents`, `half_even_cents`, `truncate_cents`, `whole_euro`). Vedi [Perimetri e tolleranze](comparing-payroll-results.md).

| `result` | Copre il totale? | Spiegazione |
| --- | --- | --- |
| `match` | Sì | Non richiesta. |
| `explained_difference` | Sì | Indica causa, fonte e revisione. |
| `engine_bug` | No | Indica la correzione. |
| `artifact_error` | No | Indica l’errore nel documento. |
| `pending` | No | Non richiesta dallo schema generale. |

## Dai pacchetti allo stato di verifica { #from-packets-to-readiness }

Un totale `match` o `explained_difference` aggiunge `(ccnl, output, independence)` alla [matrice](validation-matrix.md). `provider_output` e `official_worked_example` valgono come risultato del fornitore; `hand_oracle` come calcolo manuale. Un `engine_provisional` non copre nulla. Solo la prova adatta chiude una voce `provider output` di `scripts/provenance/readiness/baseline.json`.

## Pacchetti dei CCNL verificati { #the-packets-of-the-verified-ccnls }

Quando promuovi un CCNL da `draft`, aggiungi un pacchetto per scenario nella stessa modifica. Il test `test_packets.py` controlla la presenza e fissa i valori provvisori. Nei casi `employer_cost` di questi pacchetti, il datore ha 60 dipendenti, salvo il datore domestico. Il lavoratore è iscritto al fondo pensione del CCNL se previsto, ma il confronto riguarda solo la quota del datore. Per gli input puntuali apri il pacchetto dalla [matrice](validation-matrix.md).

Finché il fornitore non calcola il caso, usa `engine_provisional` e `pending`. Se una modifica voluta cambia i valori provvisori, aggiorna soltanto quelli cambiati. Registra data e `rewritten_because` in `review`:

```bash
uv run python -m tests.knowledge.italian_payroll_engine.period.validation_packet.runner \
    --reason "why the values move"
```

Se hai digitato la paga nel programma, contano soltanto i totali che il programma ha calcolato con regole proprie. Paga base, lordo e costo che dipendono dagli importi digitati restano `pending`. Registra in `provenance` che cosa hai digitato. Se serve, affianca un secondo caso con le tabelle proprie del programma. Una tabella uguale di un contratto affine non prova le clausole proprie: documenta le divergenze in `limits`.

## Registrare il confronto con un fornitore { #how-to-record-a-provider-reconciliation-federmeccanica-c3 }

Nel pacchetto Federmeccanica C3 dell’esempio, PagheOpen 02.80.34 ha calcolato marzo 2026 su dati sintetici. Il caso è a tempo pieno e indeterminato, con 20 dipendenti, domicilio IT-25/A005 e nessun familiare a carico. Gennaio parte senza residui; gennaio e febbraio usano gli stessi dati. `test_federmeccanica_reconciliation.py` esegue il confronto.

Registra nel pacchetto `artifact`, `provenance`, `versions.provider` e gli esiti per totale. Per una riconciliazione usa questa struttura:

```json
{
  "provider_status": "reconciled",
  "provider": {
    "totals": {"<computed output>": "..."},
    "pending": ["<output the provider does not compute>"],
    "progressivi": {"opening": "...", "jan_feb": "...", "march": "..."},
    "excluded_items": [],
    "perimeter": {"<computed output>": "..."},
    "tolerances": {"<computed output>": "0.01"},
    "date": "YYYY-MM-DD", "reason": "...", "closure_evidence": "...",
    "artifact_sha256": "64 lowercase hexadecimal characters", "provider_version": "..."
  }
}
```

Dividi gli otto totali tra `totals` (calcolati dal fornitore) e `pending` (non calcolati), senza sovrapposizioni. Per i `pending`, `outputs` conserva il valore del motore. Per ogni totale calcolato specifica perimetro e tolleranza, e se comprende INAIL, fondo sanitario, addizionali, tredicesima e TFR. Registra progressivi, arrotondamento, differenze ed `excluded_items`, anche se vuoto. Conserva documento, SHA-256, data, ruolo di chi rivede, versione, anonimizzazione e diritto di conservazione.

Il test respinge:

- campi mancanti;
- valori diversi da quelli del fornitore;
- totali aperti dichiarati coperti;
- differenze oltre la tolleranza.
 Nell’esempio il fornitore non produce il premio INAIL per cedolino né il fondo sanitario. Quindi `employer_contributions` ed `employer_cost` restano aperti. `inputs.inail_rate = "9.5"` è illustrativo: serve la posizione reale. Un calcolo manuale o un’aliquota illustrativa non sono un’uscita indipendente del fornitore.
