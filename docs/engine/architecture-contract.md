# Contratto di architettura { #architecture-contract }

Usa questo contratto per scegliere il concetto e il livello di dipendenza di un nuovo modulo. Una regola di malattia va in `sickness/`. Per i controlli vedi [regole di architettura](architecture.md); per dati, demo, script e test vedi [struttura del repository](architecture-contract-layout.md).

Il pacchetto è organizzato per concetti come `sickness`, `contribution` e `irpef`. Ciascuno raccoglie regole contrattuali, norme e calcoli propri.

## Principi { #principles }

- Dai alla directory il nome del concetto o sottodominio, al file quello del ruolo tecnico. Non usare `<role>_<subject>.py` né `<subject>_<role>.py`: per due file con lo stesso ruolo scendi di un livello, per esempio `contribution/pension_fund/decision/services.py`. La profondità segue il dominio, senza limite.
- Riusa un nome della sezione "Nomi delle directory" del [glossario](../domain/glossary.md#directory-names) quando indica la stessa cosa. Subito sotto la radice metti solo concetti. Usa lo stesso termine e significato nel codice, nei dati, negli script e nei test.
- Non iniziare nomi di file con `_`, salvo `src/italian_payroll_engine/__init__.py` e i marcatori di pacchetto. Ogni directory sorgente ha un `__init__.py` con sola docstring: griffe, usato da mkdocstrings, non carica directory namespace dentro un pacchetto normale. I test non hanno marcatori: pytest li importa dal percorso.
- In una directory foglia crea solo i ruoli necessari, senza file vuoti per simmetria.
- Spostare un modulo non cambia identità persistenti: id degli insiemi di regole (`tax/2026/...`, `inps/2026/...`), valori `ccnl_id` e tag del codec di stato.

## Scelte { #decisions }

| Tema | Regola |
|---|---|
| Radice | `src/italian_payroll_engine/__init__.py` contiene docstring e riesportazioni pubbliche. |
| API pubblica | La radice e `italian_payroll_engine.inputs`, `italian_payroll_engine.events`, `italian_payroll_engine.results`, `italian_payroll_engine.catalog`, `italian_payroll_engine.repository.ports` mantengono i percorsi fissati da `tests/integration/italian_payroll_engine/api/test_public_exports.py`. |
| `catalog` | `catalog/__init__.py` espone il namespace pubblico. Solo questo inizializzatore e quello della radice contengono codice. Accanto stanno `loaders`, `models`, `services`. |
| Moduli di radice | `api`, `inputs`, `results`, `events`, `errors`, `version`, `types`, `validators`; la convalida delle raccolte sta in `collection/validators.py`. |
| Import profondi | I percorsi sotto i sei moduli pubblici non sono pubblici. Gli spostamenti non hanno shim né alias di deprecazione. |
| Dati | Un solo albero JSON, `knowledge/`, con dataset chiamati come i concetti che li leggono. |

## Albero di produzione { #production-tree }

```text
src/italian_payroll_engine/
├── __init__.py  api.py  inputs.py  events.py  results.py
├── errors.py  types.py  validators.py  version.py
├── catalog/  collection/  codec/  interchange/  repository/
├── agreement/        the CCNL document: identity, metadata, validity, coverage
├── compensation/     levels, allowances, pay elements, proration, renewal minimum
├── pay_item/         pay item variants, treatment, rounding, policy
├── employment/  employer/  apprenticeship/  seniority/
├── working_time/  absence/  leave/  sickness/  extra_month/  termination/
├── contribution/     INPS: rates, bases, ceiling, NASpI, domestic, apprentices
├── fund/  pension_fund/  severance/  end_of_service/
├── irpef/  tax_credit/  surtax/  regime/  variable_pay/  family/
├── withholding/  personal_withholding/  ledger/  event/  balance/
├── decision/  assurance/  reconciliation/  limitation/  capability/
├── run/  period/  year/  default/  calendar/  amount/
├── knowledge/        the JSON datasets and their manifest, data only
├── bundle/  sector/  readers of the bundle; the rules of a tax sector and year
├── territorial/      provincial tables of a CCNL, selected by the work province
├── provenance/  comparison/
```

I sottodomini sono le cartelle sotto ogni concetto nell'[albero dei sorgenti](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/src/italian_payroll_engine).

## Concetti { #concepts }

| Concetto | Contenuto |
|---|---|
| `agreement` | CCNL come documento: modello, identità, metadati, validità, serie temporali, note di copertura |
| `catalog` | Catalogo pubblico: contratti inclusi, ricerca, stato di verifica degli insiemi di regole |
| `compensation` | Livelli, indennità, voci paga, riproporzionamento, paga oraria e percentuali, minimo di rinnovo, raccordo, elementi provinciali |
| `pay_item` | Varianti delle voci paga, trattamento, criteri di scelta e arrotondamento |
| `employment`, `employer` | Rapporto di lavoro e dati relativi; profilo del datore di lavoro |
| `apprenticeship`, `seniority` | Percorsi e paga degli apprendisti; scatti e relativa progressione |
| `working_time`, `absence` | Orario, straordinari, permessi; assenze |
| `sickness` | Episodi, giorni di malattia, integrazione CCNL, indennità INPS, cumulo. `pay/handlers.py` coordina il pagamento dell’episodio; `pay/segment/rules.py` calcola le quote del singolo segmento. |
| `extra_month` | Tredicesima e quattordicesima: diritto, calendario, ratei, saldo, liquidazione. `models.py` contiene le regole per qualificare i mesi; `accrual/models.py` rappresenta i ratei maturati. |
| `termination` | Eventi di cessazione e relativi handler |
| `contribution` | Aliquote INPS, imponibili, massimale, minimo, NASpI, lavoro domestico, apprendisti, ENAM |
| `fund`, `pension_fund` | Fondi contrattuali CCNL; previdenza complementare |
| `severance`, `end_of_service` | TFR: maturazione, accantonamento, rivalutazione, agevolazione, riduzione pubblica; fondo pubblico di fine servizio |
| `irpef`, `tax_credit`, `surtax` | IRPEF; crediti nel cedolino e recuperi; addizionali regionali e comunali |
| `regime`, `variable_pay`, `family` | Imposte sostitutive; retribuzione variabile e benefit; detrazioni art. 12 TUIR |
| `withholding`, `ledger`, `event` | Trattenute dell'esecuzione; registrazioni contabili e versamenti; eventi di lavoro |
| `leave` | Maturazione e liquidazione di ferie e permessi; `usage/services.py` registra le fruizioni, `settlement/valuation/services.py` ne determina la base retributiva. |
| `balance` | Saldi iniziali e finali: competenza, cassa fiscale, conti progressivi annuali, obblighi, saldi importati, codec di stato |
| `decision`, `assurance`, `reconciliation`, `limitation` | Decisioni di calcolo e dell'esecuzione; pagabilità; invarianti del risultato; limiti del modello |
| `capability` | Registro delle funzioni, requisiti, tracce, report |
| `run`, `period`, `year`, `default` | Identità e mese dell'esecuzione; cedolino; anni di competenza e fiscali; default degli input pubblici |
| `calendar`, `amount` | Calendario paga: scadenze, identità e anno fiscale del pagamento; importi dell'esecuzione |
| `knowledge` | Bundle JSON e manifest, solo dati |
| `bundle`, `sector` | Lettura del bundle: manifest, risorse, controlli hash e label; regole per settore fiscale e anno |
| `provenance`, `comparison` | Provenienza di fonti e insiemi di regole; differenze tra regole CCNL |
| `collection` | Convalida delle raccolte pubbliche |
| `personal_withholding` | Trattenute personali dell'esecuzione: cessione del quinto, pignoramenti, anticipi, danni, quote sindacali |
| `territorial` | Tabelle provinciali dei CCNL, scelte dalla provincia di lavoro |
| `repository` | Porta di lettura delle regole: puoi passare al motore un tuo archivio |
| `codec`, `interchange` | Albero JSON con tag dei valori del motore; rappresentazioni JSON di input e risultati pubblici |

## Ruoli tecnici { #technical-roles }

| File | Contenuto |
|---|---|
| `models.py`, `types.py` | Stato, valori, enum, alias di tipo |
| `inputs.py`, `requests.py`, `results.py` | Dati passati da chi chiama, richieste e risultati ai confini |
| `policies.py`, `rules.py` | Decisioni pure: criteri configurabili e regole di legge o contratto |
| `services.py`, `handlers.py` | Casi d'uso e coordinamento; un handler per famiglia di eventi |
| `ports.py`, `repositories.py` | Dipendenze astratte e adattatori |
| `loaders.py`, `serializers.py` | Lettura dei dati inclusi; persistenza e forme testuali |
| `validators.py` | Invarianti e convalida |
| `facade.py` | Unico ingresso pubblico del dominio |

Se un ruolo supera i limiti strutturali, sposta contenuto in un sottodominio con lo stesso file di ruolo, senza suffissi.

## Livelli di dipendenza { #dependency-tiers }

Ogni concetto appartiene a un livello. A runtime importa solo concetti dello stesso livello o inferiori; sono ammessi cicli interni.

| Livello | Concetti |
|---|---|
| `orchestration` | `api`, `inputs`, `events`, `results`, `catalog`, `repository`, `assurance`, `capability`, `comparison`, `default`, `interchange`, `period`, `reconciliation`, `year` |
| `computation` | `agreement`, `amount`, `bundle`, `calendar`, `decision`, `knowledge`, `sector`, `limitation`, `balance`, `absence`, `apprenticeship`, `compensation`, `contribution`, `employer`, `employment`, `end_of_service`, `event`, `extra_month`, `family`, `fund`, `irpef`, `ledger`, `pay_item`, `pension_fund`, `regime`, `seniority`, `severance`, `sickness`, `surtax`, `tax_credit`, `territorial`, `termination`, `variable_pay`, `withholding`, `personal_withholding`, `working_time`, `leave` |
| `norms` | `types`, `validators`, `errors`, `version`, `codec`, `collection`, `provenance`, `run` |

Ogni modulo di radice (`api.py`, `inputs.py`) è un concetto a sé; `__init__.py` della radice espone il namespace pubblico e non ha livello. Gli import sotto `if TYPE_CHECKING:` non contano.

`scripts/architecture/check.py` rifiuta import verso l'alto non elencati qui e voci relative a import non più presenti.

| Chi importa | Cosa importa | Perché |
|---|---|---|
| `contribution/ceiling/services.py` | `capability/rule/services.py` | La decisione sul massimale INPS cita le regole pagabili dell'esecuzione tramite la ricerca delle funzioni |
| `contribution/decision/services.py` | `capability/rule/services.py` | La decisione sull'aliquota INPS cita le regole pagabili tramite la stessa ricerca |
| `seniority/services.py` | `capability/rule/services.py` | La decisione sugli scatti cita le regole pagabili tramite la stessa ricerca |
| `version.py` | `bundle/loaders.py` | La versione del bundle combina serie e digest del manifest, letto solo dal loader |

Un modulo in `src/italian_payroll_engine` non supera 500 righe. `scripts/architecture/baseline.json` è vuoto: nessuna eccezione. `scripts/quality/baseline/check.py` respinge una PR che aggiunge eccezioni o aumenta la lunghezza, salvo giustificazione nel corpo con `allow-growth:`.

All'interno del concetto, segui la direzione dei ruoli:

```text
facade -> handlers / services -> ports / repositories / loaders / serializers
                              -> policies / rules / validators -> models / types / inputs / requests / results
```

I ruoli puri non fanno I/O. Solo la radice e i namespace pubblici importano `api.py` o un `facade.py`.
