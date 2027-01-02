# Test e controlli di qualità

Vuoi controllare che le pagine dei contratti corrispondano al bundle? Esegui lo stesso controllo della CI, dalla radice del repository. L’esempio mostra il codice di uscita: zero significa che le pagine sono aggiornate.

```python
from subprocess import run

check = run(
    ["uv", "run", "python", "scripts/documentation/contract_page/generate.py", "--check"],
    capture_output=True, check=True,
)
print(check.returncode)
```

Risultato:

```text
0
```

## Prove di correttezza del software { #software-correctness-evidence }

I test verificano che il motore applichi la regola modellata. Anche un calcolo manuale può ripetere la stessa lettura sbagliata. Per distinguere prove sui totali, sulle componenti e sulle aliquote, usa la [matrice di validazione](../trust/validation-matrix.md). Solo il confronto di un totale conta per lo stato di verifica.

La suite copre il 100% dei rami. `mypy --strict` controlla i tipi.

La CI richiede il 93% di mutazioni per ogni modulo con una modifica possibile, senza eccezioni, e rifiuta una riga che nessun test di mutazione esegue (`scripts/quality/mutation/lines.py`). Ogni PR misura i moduli nuovi o modificati; la pubblicazione di una versione li misura tutti. I punteggi dell'ultima misura completa sono in `scripts/quality/mutation/record.json`.

| Prova | Che cosa controlla |
| --- | --- |
| [Casi di riferimento](reference-case-evidence.md) | Minimo, indennità fisse e lordo riportati dalle tabelle, al centesimo. Non provano netto, contributi, imposte o costo del datore. |
| Oracoli settoriali in `tests/knowledge/italian_payroll_engine/period/sector/` | Un anno e una cessazione al 30 giugno per ogni settore contributivo dei CCNL verificati, con altre varianti. |
| Scenari normativi in `tests/knowledge/italian_payroll_engine/` | Valori manuali per IRPEF, addizionali, regimi sostitutivi, apprendistato, calendario e altre regole. |
| Oracoli completi `oracles_payslip_*.py` | Calcoli a mano, separati dagli altri casi. |
| Test metamorfici `test_metamorphic_concia.py` | Verificano che ignoto e zero siano distinti, che i premi tocchino solo le grandezze pertinenti, che l’ordine di eventi indipendenti e il riuso dello stato non alterino il risultato, e che i totali sommino le registrazioni. Una relazione non rispettata richiede `xfail` rigoroso con la regola. |

**Oracoli settoriali.** Confrontano al centesimo importi mensili e annui, anche il costo del datore e la solidarietà sul fondo pensione. Controllano che voci dovute ma non modellate riducano la completezza del costo e, se spettano al lavoratore, del netto. Usano le fonti del bundle: non sono risultati indipendenti.

**Oracoli completi.** Per Concia UNIC D2 2026 calcolano a mano in Python voci, INPS dipendente e base TFR per pagamento, totali annui, stato e addizionali riportate. Non provano i contributi del datore: il bundle ha un’aliquota aggregata senza fonti primarie delle componenti. EDR, numero di mensilità e IVS dipendente sono input senza testo primario acquisito. Non sono `verified`: manca il confronto con un fornitore.

### Cedolini osservati

Le schede in `tests/knowledge/italian_payroll_engine/period/observed_payslip/` distinguono:

- `full`: non ha fatti ignoti e confronta tutti i risultati completi salvo quelli dichiarati fuori perimetro;
- `partial`: indica `unknown_inputs` e le voci in `affects`, che restano fuori dal confronto;
- `not_replayable`: indica il motivo.

Usa solo fatti osservati e i campi pubblici ammessi da `scripts/provenance/replay/check.py`. Non sostituire i risultati del motore. Cita fonte, tolleranza e perimetro di costo del datore e TFR. Lo schema accredita solo schede valide. `test_observed_replay.py` rifiuta differenze senza voce `known_differences` con motivo, responsabile e `accepted_until`.

Nessuna scheda osservata è oggi ripetibile per intero. Non estendere i confronti parziali ad altri importi o date. Non dedurre un dato, per esempio l’organico, dalla stessa aliquota che vuoi confrontare.

## Controlli di qualità { #quality-gates }

Ogni modifica, anche ai JSON in `knowledge/` elencati in `knowledge/manifest.json`, cambia potenzialmente il comportamento del motore e passa gli stessi controlli del codice Python. Il workflow `CI` li esegue per ogni pull request:

| Controllo | Comando | Requisito |
|---|---|---|
| Test | `uv run pytest` | Copertura del 100% dei rami di `src/italian_payroll_engine` |
| Lint | `uv run ruff check src/ tests/ scripts/` | Zero errori |
| Formato | `uv run ruff format --check src/ tests/ scripts/` | Nessuna modifica |
| Tipi | `uv run mypy src/ tests/` e `uv run mypy scripts/ --explicit-package-bases` | Zero errori, modalità rigorosa |
| Schema provenienza | `python scripts/provenance/check.py --schema` | Ogni regola pagabile ha prove adeguate allo stato |
| Prove provenienza | `python scripts/provenance/check.py --evidence` | Nessuna nuova regola `assumed` o `missing`, limite aperto o dichiarazione di verifica; baseline solo in riduzione |
| Casi di riferimento | `python scripts/provenance/check.py tests/knowledge/italian_payroll_engine/period/reference_case/*.json` | Stato e fonte per ogni caso |
| Pagine contratti | `uv run python scripts/documentation/contract_page/generate.py --check` | Pagine coerenti con i dati CCNL |
| Conteggi | `uv run python scripts/documentation/trust_count/generate.py --check` | Conteggi in `docs/trust/` coerenti col bundle |

Altri workflow controllano matrice delle funzioni, indice dei contratti, esempi dei contratti e complessità cognitiva di `src/`.

### Pull request e rilascio

Usano `.github/workflows/quality-gates.yml` e le partizioni in `scripts/quality/test_shard/groups.py`. Oltre alla tabella, il workflow controlla sicurezza, build della documentazione ed esempi pubblici. Testa API e conoscenza su Python 3.13 e 3.14; prova wheel e sdist su 3.12, 3.13 e 3.14. Il rilascio pubblica solo la distribuzione già provata, dopo le mutazioni sul commit etichettato in `.github/workflows/mutation.yml`.

`dossier.json` e `dossier.md` registrano commit, versione, hash di `uv.lock` e del manifest, controlli, mutazioni, copertura e indipendenza, baseline, eccezioni, scadenze dei prossimi 60 giorni, differenze accettate con responsabile e data, pacchetti e approvazioni.

Le mutazioni di un altro commit o perimetro non valgono. `scripts/provenance/check.py --deadlines` blocca scadenze `review_due` o `review_by` scadute e divergenze senza responsabile.

### Controlli periodici

- `freshness.yml` aggiorna ogni settimana una sola issue con le prossime scadenze (60 giorni). Fallisce solo per quelle già passate. Il riepilogo segnala revisioni, tranche, tabelle in scadenza, insiemi scaduti o provvisori, dati per l’anno seguente mancanti e tabelle comunali vecchie di più di un mese.
- `scripts/provenance/source/check.py` controlla mensilmente URL e SHA-256 senza scrivere. Rispetta `robots.txt` e chiede un documento alla volta.
- `new-agreements.yml` controlla ogni settimana gli [open data CNEL](https://www.cnel.it/archivio-contratti/contratti-open-data) (IODL 2.0) per i contratti del progetto. `awaiting-source.yml` elenca le issue `awaiting-source` oltre la data attesa. Nessuno dei due cambia i dati.
