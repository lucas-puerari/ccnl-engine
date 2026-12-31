# Regole di architettura { #architecture-rules }

Usa questa pagina per controllare import ed esportazioni pubbliche. Per esempio, gli eventi di lavoro si importano da `italian_payroll_engine.events`. Il [contratto di architettura](architecture-contract.md) fissa una radice per concetto, directory per dominio e file per ruolo.

La facciata è in `api.py`; alla radice trovi `errors`, `types` e `validators`. Il ruolo del file determina il livello:

| Livello | Ruoli e compiti |
|---|---|
| application | `services`, `handlers`: casi d'uso e coordinamento |
| service | `ports`, `repositories`, `loaders`, `serializers` |
| domain | `models`, `types`, `inputs`, `requests`, `results`, `policies`, `rules`, `validators`, `facade` |

Gli import sotto `if TYPE_CHECKING:` non contano: non vengono eseguiti.

## Direzione degli import { #import-direction }

```text
api -> application -> service -> domain
       application -> domain
```

- `domain` importa solo `domain`; `service` non importa `application`.
- `api` importa `application` e metadati come la versione del bundle, mai direttamente un loader.
- Solo `italian_payroll_engine/__init__.py` e i namespace pubblici importano `api`.
- Un concetto importa concetti dello stesso livello o di uno inferiore: orchestrazione, calcolo, norme. Vedi [livelli delle dipendenze](architecture-contract.md#dependency-tiers). Sono ammessi cicli nello stesso livello. `scripts/architecture/check.py` controlla livelli, eccezioni agli import verso l'alto elencate per modulo nel contratto e limite di 500 righe per modulo rispetto a una baseline che può solo ridursi. Lo eseguono `make check` e CI.
- `italian_payroll_engine.version` contiene le versioni del motore e del bundle. La serie del bundle sta in `bundle/facade.py`. Ogni livello tranne `domain` può importare questi metadati. Gli `__init__.py` contengono solo una docstring, salvo la radice e `italian_payroll_engine.catalog`, che espongono i namespace pubblici.

## API pubblica { #public-api }

L'API pubblica comprende `italian_payroll_engine` e cinque moduli namespace. Riesportano soltanto nomi definiti nei concetti.

| Modulo | Cosa espone |
|---|---|
| `italian_payroll_engine` | Percorso comune: `PayrollEngine`; input per `calculate_period` e piani annuali (`PeriodInput`, `PeriodFacts`, `PayrollRun`, `Employment`, `EmployerProfile`, `Headcount`, `CompetenceYearPlan`, `TaxYearPlan`); risultati (`PeriodResult`, `CompetenceYearResult`, `TaxYearResult`); ogni sottoclasse di `PayrollEngineError`, che chi chiama può intercettare; `engine_version` |
| `italian_payroll_engine.inputs` | Altri dati da passare: campi opzionali degli input principali, dati fiscali, calendario, modalità del motore, stato iniziale e saldi importati |
| `italian_payroll_engine.events` | Eventi di lavoro di `PeriodFacts.events` e tipi necessari agli eventi |
| `italian_payroll_engine.results` | Tipi da leggere nel risultato: garanzie, blocchi, decisioni, limiti, funzioni mancanti, conti del registro e versamenti |
| `italian_payroll_engine.catalog` | Contratti inclusi, identità e stato di verifica dell'insieme di regole, catalogo delle funzioni, prima dell'esecuzione |
| `italian_payroll_engine.repository.ports` | Interfacce e adattatori del repository per caricare insiemi di regole |

Ogni nome ha un solo percorso tra i sei moduli: niente alias. Aggiungi un nome al namespace pertinente, salvo che serva all'esempio con una richiesta nella docstring della radice o sia un errore. Restano interni i tipi raggiungibili dai tipi pubblici che chi chiama non costruisce, non usa nel pattern matching né intercetta, come stato interno e varianti delle voci paga.

`tests/integration/italian_payroll_engine/api/test_public_exports.py` fissa ogni `__all__`, verifica che i moduli non si sovrappongano e vincola README, `docs/examples` e test smoke del wheel ai sei moduli. `tests/integration/italian_payroll_engine/api/test_reference.py` allinea `docs/api/`: una direttiva per nome pubblico, nessuna per moduli interni.

## Purezza del dominio { #domain-purity }

I moduli `domain` non fanno I/O: niente `importlib.resources`, `pathlib`, `open()`, `json.load()`, `.read_text()`, `.read_bytes()` o `.open()`. I dati inclusi si leggono nel livello `service`.

## Struttura dei sorgenti { #source-layout }

- Una directory ha un nome di dominio della sezione "Directory names" del [glossario](../domain/glossary.md). Subito sotto la radice del pacchetto c'è solo un concetto. Un file ha il nome esatto del ruolo tecnico, oppure è un modulo di radice (`api`, `inputs`, `events`, `results`, `errors`, `version`). La profondità non ha limite. `scripts/architecture/check.py` verifica i nomi; `scripts/architecture/names.json` registra i nomi fuori regola nella baseline, che può solo ridursi. Per rinominarne uno secondo il ruolo, esegui `--update-baseline`.
- `knowledge/` contiene solo risorse JSON e manifest.
- Ogni directory con sorgenti Python ha un `__init__.py`.

## Limiti di dimensione { #size-limits }

| Regola | Limite | Controllo |
|---|---:|---|
| Righe di un modulo in `src/italian_payroll_engine` | 300 | revisione |
| Righe di un modulo di test | 500 | revisione |
| Istruzioni per funzione | 40 | Ruff `PLR0915` |
| Metodi pubblici per classe | 15 | Ruff `PLR0904` |
| Complessità cognitiva per funzione | 15 | complexipy (`make complexity`) |
| Righe di una pagina Markdown scritta a mano | 600 | revisione |

Se un modulo supera il limite, sposta parte del contenuto in una directory di sottodominio con un file dello stesso ruolo.

## Struttura dei test { #test-layout }

La suite distingue `knowledge` (riferimenti normativi, casi legali, cedolini di riferimento e osservati), `unit` (una unità, senza I/O), `integration` (API pubblica, loader, collegamenti, script, demo) e `mutation` (test eseguiti da mutmut sul percorso monetario). I percorsi rispecchiano il modulo e il file prende il nome dal ruolo: `src/italian_payroll_engine/contribution/naspi/services.py` corrisponde a `tests/mutation/italian_payroll_engine/contribution/naspi/test_services.py`. Vedi [albero dei test](architecture-contract-layout.md#test-tree). `tests/README.md` definisce regole, responsabilità dei livelli e cartelle dati; `scripts/quality/test_tree/check.py` verifica la corrispondenza.
