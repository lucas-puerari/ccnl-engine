# Base dei dati { #knowledge-base }

Consulta il bundle dei dati quando devi verificare le fonti caricate dal motore o sostituirle. Contiene JSON e metadati di versione, senza logica Python, nello stesso pacchetto del motore. Per usare altri dati senza sostituire il pacchetto, passa un `KnowledgeRepository` personalizzato.

`italian_payroll_engine.bundle_version` identifica i dati inclusi con la serie di rilascio e un digest del manifesto, per esempio `"2026.3+5d69b5708cfb"`. Il manifesto registra l'hash di ogni risorsa: due bundle con un file diverso hanno versioni diverse. La versione del bundle è indipendente da quella della libreria in `pyproject.toml`.

## Struttura { #layout }

Le risorse seguono il percorso `domain/dataset/year/scope.json` sotto `src/italian_payroll_engine/knowledge/`.

`knowledge/manifest.json` indicizza ciascuna risorsa una sola volta: identità (`dataset_id`), percorso, dataset, anno, ambito, modello, versione dello schema, validità o motivo della sua assenza, identificativo e versione dell'insieme di regole, hash, responsabile e nome della copia compressa nel wheel.

Ogni risorsa ha un hash del contenuto. I registri gestiti dal motore privi di un insieme di regole e i formati precedenti privi di versione esplicita dello schema riportano una nota al posto del metadato mancante.

| Dataset | Contenuto |
|---|---|
| `agreement/<slug>.json` | Un file per CCNL, per esempio `metalmeccanico-federmeccanica.json` |
| `sector/<year>/<sector>.json` | Scaglioni IRPEF, TFR, trattamento integrativo, ulteriore detrazione |
| `irpef/work_deduction/<year>.json` | Detrazione per lavoro dipendente |
| `severance/settlement/<year>.json`, `termination/naspi/<year>.json` | Tassazione del TFR a fine rapporto, contributo NASpI sul licenziamento |
| `absence/insured/rates.json` | Assenze indennizzate, per esempio maternità e infortunio |
| `calendar/holiday/national.json`, `territorial/<settore>/<zona>.json` | Festività nazionali, paghe territoriali di edilizia e panificazione |
| `family/<year>.json`, `tax_credit/somma_esente/<year>.json`, `variable_pay/<year>.json`, `severance/revaluation/<year>.json` | Detrazioni familiari, somma esente, retribuzione variabile, rivalutazione TFR |
| `contribution/<year>/<sector>.json` | Aliquote INPS e apprendistato, oppure contributi fissi domestici |
| `sickness/indemnity/rates.json` | Indennità INPS di malattia |
| `surtax/regional/<year>.json`, `surtax/municipal/<year>.json` | Addizionali regionali e comunali |
| `capability/registry/<year>.json`, `limitation/engine.json`, `pay_item/italy.json` | Catalogo delle funzioni, limiti del motore, insieme di regole per le voci retributive |

Dopo aver modificato i dati, esegui `uv run python scripts/knowledge/manifest/build.py`. Usa `--check` per controllare il manifesto senza modificarlo: il controllo fallisce in CI se il manifesto non è aggiornato.

## Versione { #version }

::: italian_payroll_engine.bundle_version

## Lettura dei dati { #reading-data }

I loader e i lettori di `italian_payroll_engine.bundle` passano dal manifesto tramite `italian_payroll_engine.bundle.loaders`: non leggono percorsi assenti dal manifesto. Il wheel contiene ogni risorsa compressa sotto lo stesso percorso con estensione `.gz`. I loader validano il JSON con gli schemi pydantic del motore. Né il motore né i loader ricalcolano o memorizzano i dati da soli.
