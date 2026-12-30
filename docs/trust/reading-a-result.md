# Leggere un risultato { #reading-a-result }

Calcoli la paga di gennaio, ma non indichi il comune di residenza. Il motore mostra comunque degli importi. Non usarli per pagare: senza il comune il motore non può valutare l'imposta comunale. Vedi [l'esempio in Python](#reading-the-assurance).

Leggi i motivi del blocco. Inserisci i dati mancanti e ripeti il calcolo. Se manca una regola o il motore non copre il caso, non basta aggiungere dati: fai verificare gli importi fuori dal motore prima di pagare. Se devi riportare un totale bloccato, indicalo come stima, non come importo da pagare.

## Che cosa controllare

- **Puoi usare gli importi per pagare?** Il motore risponde sì o no con `result.is_payable`.
- **Che cosa impedisce il pagamento?** L'elenco `result.blockers` contiene un blocco (`ResultBlocker`) per ogni causa. Leggi `remediation` per sapere cosa fare. Un importo mostrato non è per forza pronto da pagare.
- **Su che cosa si basa il risultato?** Il riepilogo `result.assurance` (`ResultAssurance`) dice se il calcolo è definitivo, che cosa copre, quali prove sostengono le regole, quali insiemi di regole ha letto, in quale modalità gira e quali limiti restano.

Il motore ricava i primi due campi dal riepilogo. Chi lo chiama non li imposta. Il motore deve avere dati dichiarati per ogni funzione necessaria, oppure registrare perché non la applica. Un valore preimpostato non sostituisce un dato richiesto.

Per risalire alle regole usate, leggi anche `result.rulesets`. Ogni `RulesetAssurance` indica identità, impronta del contenuto (hash), tipo e stato di verifica. Gli insiemi possono riguardare contratto collettivo (CCNL), imposte, contributi INPS, retribuzione variabile e imposte locali.

`CompetenceYearResult` espone gli stessi quattro campi per l'anno. Ogni aspetto prende lo stato peggiore dei singoli calcoli. Insiemi di regole, blocchi e limiti compaiono una volta sola. L'anno è pagabile solo se lo sono tutti i calcoli.

## Segnali del risultato { #result-signals }

Ogni risultato espone questi segnali:

```
PeriodResult
 ├── is_payable           whether the amounts can be paid as computed
 ├── blockers             every reason they cannot, machine-readable
 ├── assurance            calculation, coverage, evidence, rulesets, payability
 ├── rulesets             rulesets the executed rules came from
 ├── issues               conditions that lowered the calculation axis
 ├── decisions            what each capability decided, from which inputs
 ├── capability_report    applicable capabilities the run did not cover
 └── bundle_version       knowledge-base version of the calculation
```

`CompetenceYearResult` raccoglie i problemi senza duplicati e le decisioni nell'ordine dei pagamenti.

### 1. Pagabilità { #1-payability }

`result.is_payable` è vero solo senza blocchi. Ogni blocco ha `code`, `feature`, `detail`, `remediation` e i `totals` inattendibili. Controlla separatamente `result.is_net_pay_payable` per il netto e `result.is_employer_cost_complete` per `period_employer_cost`. Per esempio, il fondo sanitario mètaSalute del CCNL Metalmeccanico è dovuto a ogni lavoratore ma non calcolato: il netto può essere pagabile, il costo del datore di lavoro è incompleto. Lo stesso vale se manca `EmployerProfile.inail_rate`, salvo `InailCoverage.NOT_APPLICABLE` o aliquota fissata dal settore.

Controlla anche `result.assurance.limitations`: un limite aperto che può cambiare un importo produce `open_limitation` (vedi [Limiti del modello](reading-a-result.md#model-limitations)). Un fatto normativo ignoto impedisce il pagamento: la regola non si applica e un problema ne indica il motivo. Vedi [l'esempio in Python](#reading-the-assurance) e le [regole di pagabilità](#payability-rules).

### 2. Decisioni { #2-decisions }

`result.decisions` registra `reason_code`, `inputs` normalizzati, regola, versione, fonte normativa e importo per ogni capacità. Registra anche uno zero quando nulla è dovuto. Ogni importo contabilizzato ha almeno una decisione: catena retributiva, INPS, TFR e IRPEF ne hanno una ciascuna. Un'aliquota o importo fornito al posto di una regola ha origine `caller_supplied`. Vedi [Decisioni e versioni](decisions.md#decisions-and-attribution).

### 3. Rapporto sulle capacità { #3-capability-report }

`result.capability_report` confronta l'esecuzione con il registro dell'anno fiscale, fonte unica della copertura ([matrice delle capacità](../contracts/capability-matrix.md)). `scope` distingue `applicable`, `not_applicable` e `outside_input`, quando la richiesta non ha un campo per il fatto. Solo `applicable` può lasciare una lacuna `unsupported`, `unresolved`, `partial_result` o `partial_implementation`. Ogni lacuna blocca. `status` determina la copertura; `rule_sources` indica la provenienza più debole delle regole lette. Vedi [Assi di garanzia](#assurance-axes).

## Pagamento prudente { #fail-closed-payability }

Il registro `knowledge/capability/registry/<year>.json` e l'esecuzione determinano cosa devi coprire. Una capacità applicabile, come una fase di base, un evento dichiarato o la chiusura del rapporto, va calcolata per intero. Ogni capacità con `applicability_facts` è richiesta in ogni esecuzione: servono fatti dichiarati oppure una decisione che la escluda. Altrimenti ogni fatto lasciato al default diventa `UnresolvedRequirement` in `result.capability_report.unresolved` e blocco `requirement_unresolved`. Una decisione basata su altri fatti non basta: una rata dell'addizionale dell'anno scorso non decide quella di quest'anno.

| Capacità | Fatto necessario | Esclusa da |
|---|---|---|
| `addizionale_regionale` | `facts.regione` | Regione dichiarata o datore non sostituto d'imposta |
| `addizionale_comunale` | `facts.comune_belfiore` | Comune dichiarato o datore non sostituto d'imposta |
| `family_deductions` | `facts.family_composition` | Composizione dichiarata (`FamilyComposition()` indica nessun familiare a carico) o datore non sostituto d'imposta |

Il datore domestico non è sostituto d'imposta (art. 23 c. 1 DPR 600/1973): l'esecuzione esclude addizionali e detrazioni senza richiedere questi fatti. Il residente deve le due addizionali se deve IRPEF netta (art. 50 c. 2 D.Lgs. 446/1997, art. 1 c. 4 D.Lgs. 360/1998). Residenza ignota non significa esenzione: per ogni codice mancante l'esecuzione registra `residence_unknown`, importo `None`, stato `incomplete` e `inputs["fact"]` con il fatto ([decisioni sulle addizionali](../engine/surtax.md#surtax-decisions)). Il registro rifiuta un fatto che la capacità non legge, che appartiene a una capacità non `decided` o che la richiesta non può leggere.

## Regole di pagabilità { #payability-rules }

Senza blocchi il risultato è pagabile. Il motore segnala ogni causa una volta: se mancano fatti o requisiti non aggiunge anche la lacuna; lo stesso vale per un problema o una decisione non definitiva.

| `BlockerCode` | `feature` e `detail` | Quando compare |
|---|---|---|
| `calculation_issue` | Capacità (o `None`), codice del problema | `IssueCause.CONDITION`: ipotesi, cifra del chiamante diversa dalla regola, trattenuta non recuperata |
| `missing_rule` | Capacità (o `None`), codice del problema | `IssueCause.RULE`: mancano dati o regole nel bundle o motore; dichiarare fatti non basta |
| `calculation_issue` | Capacità, motivo della decisione | Decisione non `final`; se manca un fatto la decisione resta `provisional` con il suo motivo, ma blocca solo `missing_fact` |
| `missing_fact` | Capacità (o `None`, per esempio `opening_state`), chiave di `italian_payroll_engine.results.PUBLIC_FACTS` | Il problema richiede un fatto non dichiarato; `remediation` indica il campo pubblico, per esempio `Employment.seniority` |
| `requirement_unresolved` | Capacità, percorso del fatto | Nessuna decisione esclude la capacità e il fatto, per esempio `facts.regione`, è al default |
| `capability_not_computed` | Capacità, tipo di lacuna | Capacità applicabile non supportata, irrisolta o parziale |
| `rule_source_weak` | Capacità, `assumed` o `missing` | Fonte sotto la soglia del registro (oggi `derived` per tutte), oppure nessuna regola dell'esecuzione ha una registrazione |
| `caller_supplied_rule` | Capacità, nomi dei campi | Aliquota o moltiplicatore del chiamante sostituisce una regola del bundle |
| `open_limitation` | Capacità, id del limite | Limite [aperto](#model-limitations) con impatto monetario `yes` o `unknown` |
| `run_not_computed` | Nome regola (`base_salary`), id esecuzione | Anno di competenza o fiscale: manca la paga base del livello alla data dell'esecuzione; vedi `ContractSummary.validity` |
| `ruleset_conflict` | `None`, `id@version` | Anno di competenza o fiscale: due esecuzioni leggono la stessa versione con hash, tipo, stato di verifica o data di revisione diversi (repository personalizzato cambiato); entrambi restano in `rulesets` |
| `ruleset_not_verified` | `None`, id ruleset | Solo `operational`: CCNL `draft`, `verification.review_due` prima del pagamento ([data di revisione](reading-a-result.md#review-date-at-run-time)) o CCNL senza identità (`no_ruleset_tracks_readiness`) |

Una regola `derived` deriva da una posizione citata senza controllo umano registrato: abbassa l'asse delle prove, ma non blocca da sola. Solo <!-- trust:rules-verified -->11217<!-- /trust:rules-verified --> regole pagabili del bundle sono `verified`; richiederlo bloccherebbe quasi tutti i risultati. Leggi `remediation` come testo per persone; nel codice usa `code`, `feature` e `detail`.

### Cosa offre il bundle { #what-the-bundle-gives }

Puoi pagare se tutti i fatti letti sono dichiarati e tutte le regole eseguite sono almeno `derived`. In `operational` blocca anche lo stato di verifica `draft`; in simulazione viene solo mostrata. Se serve l'aliquota INAIL, dichiarala per completare il costo del datore.

Controlla i blocchi di ciascuna esecuzione, anche con fatti comuni dichiarati:

- Mancano eventualmente stato iniziale dell'anno, altri datori e redditi dell'anno, destinazione TFR per la Tesoreria e aliquota INAIL della posizione (solo costo), salvo aliquota settoriale.
- Una regola può essere `assumed`, per esempio un'addizionale comunale in attesa della delibera finale: leggi la provenienza. Il bundle ha <!-- trust:extra-months-assumed -->0 su 137<!-- /trust:extra-months-assumed --> CCNL senza clausola citata sul numero di mensilità.
- Un `open_limitation` può riguardare il contratto e il caso, per esempio una fonte sostitutiva per una tabella retributiva.

Senza residenza o famiglia c'è un `requirement_unresolved` per ogni fatto ignoto. Non c'è lacuna di copertura: fondi sanitari, maternità e altre capacità non calcolate non si applicano al mese ordinario oppure sono `outside_input` ([matrice](../contracts/capability-matrix.md)). Il bundle contiene <!-- trust:rules-missing -->0<!-- /trust:rules-missing --> regole `missing` ([provenienza](provenance.md#current-counts)); leggerne una produce anche `rule_source_missing` e stato `incomplete`. Usa un importo solo se `is_payable`. In `operational` occorre inoltre CCNL verificato e revisione non scaduta alla data di pagamento ([stato di verifica](reading-a-result.md#simulation-and-operational-modes)).

## Default degli input pubblici { #defaults-of-the-public-inputs }

I default di richieste e piani `italian_payroll_engine`, fatti `italian_payroll_engine.inputs` ed eventi `italian_payroll_engine.events` sono classificati in `italian_payroll_engine.default.policies`. `tests/integration/italian_payroll_engine/default/test_policies.py` segnala campi senza classe o classi senza campo.

- `absence_is_fact`: il default è un fatto. Nessun evento o cessazione, nessuna rinuncia a un regime, disabilità certificata o condizione di genitore unico dichiarata, nessuna opzione contributiva esercitata.
- `requires_fact`: il default rappresenta un fatto non dichiarato. Ogni voce indica capacità e trattamento.
  - `requirement`: fatto di applicabilità nel registro (residenza, famiglia), blocco `requirement_unresolved`.
  - `reported`: se serve, il motore segnala `missing_fact` o errore di input. Riguarda anzianità, categoria, storia contributiva, settore, attività del datore, reddito dell'anno prima e reddito dell'anno corrente con familiari a carico; data di firma del rinnovo e periodo di riferimento degli arretrati; ore soggette a contribuzione nel lavoro domestico; nascita del figlio, reddito proprio, residenza, convivenza e quota del familiare che può ottenere la detrazione dell'art. 12 TUIR; percorso di apprendistato tra più opzioni; ulteriore 1% IVS trattenuto da altri datori quando se ne importa l'imponibile e l'esecuzione regola l'1%; aliquota INAIL della posizione senza aliquota settoriale (solo costo); stato iniziale dopo la prima esecuzione di un rapporto con inizio dichiarato; imponibile INPS di altri rapporti con massimale o soglia dell'1%; fondo TFR al 31 dicembre dell'anno prima nell'esecuzione di dicembre; destinazione del TFR al Fondo Tesoreria; rivalutazioni, acconti del fondo e quote TFR importate quando il motore liquida il TFR alla cessazione; primo giorno della storia di malattia importata ed esenzione delle assenze brevi quando il CCNL conta più episodi; redditi oltre il rapporto se spetta la somma esente; tempo pieno se sono indicate ore settimanali; mansioni del livello con indennità riservata; adesione al fondo pensione salvo lavoro domestico; sospensione dei ratei per assenza; rinnovi ed esclusione NASpI del contratto a termine.
  - `pending`: il default sceglie ancora un ramo senza blocco. Dichiara questi campi come obbligatori.

| Campo `pending` | Effetto del default |
|---|---|
| `Employment.employment_period` | Mese intero e ratei pieni anche con assunzione o cessazione inframensile; dopo la prima esecuzione serve lo stato iniziale |
| `Employment.weekly_hours` | Tempo pieno; il CCNL domestico genera errore senza questo valore |

Un `pending` diventa `requirement` o `reported` se il default si distingue dal valore dichiarato (non con `True` o `0`) e l'esecuzione blocca; esce dal registro se si elimina il default. Dichiarare un fatto `requires_fact` non può aumentare i blocchi rispetto al default: lo verificano `tests/integration/italian_payroll_engine/api/test_default_facts.py` e le coppie di richieste in `tests/integration/italian_payroll_engine/default/builders.py`. `Dependent.dependent_from` e `dependent_until` non hanno default: `None` indica un estremo aperto. `OpeningBalances.inps_bases`, `surtax_obligations` e `recoveries` non hanno default: l'importazione dichiara quanto stabilito dal precedente fornitore, `()` se nulla; senza imponibile INPS di un'esecuzione chiusa nell'anno di competenza c'è errore di input. Conta il contenuto dello stato iniziale: `PeriodState.zero()` dichiarato dopo l'avvio blocca come il default, e così tutte le esecuzioni che ne derivano (`PeriodState.history_known` è `False` alla chiusura). Un'esecuzione omessa in un anno per mancanza di regole retributive blocca le successive e il conguaglio dell'anno (`PeriodState.uncomputed_runs`). Vedi [stato iniziale e saldi importati](../engine/opening-state.md).

## Limiti del modello { #model-limitations }

Leggi `result.assurance.limitations` e `result.blockers`, poi le note del [contratto](../contracts/index.md). Un limite aperto applicabile con impatto monetario blocca; i limiti generali del motore sono separati dalle note del CCNL.

Il registro contiene <!-- trust:limitations-total -->203<!-- /trust:limitations-total --> limiti, di cui <!-- trust:limitations-engine -->36<!-- /trust:limitations-engine --> generali. <!-- trust:limitations-owed -->5<!-- /trust:limitations-owed --> riguardano importi dovuti in ogni esecuzione applicabile; <!-- trust:limitations-outside-input -->82<!-- /trust:limitations-outside-input --> fatti che la richiesta non può esprimere. Il bundle registra <!-- trust:simplification-notes -->213<!-- /trust:simplification-notes --> semplificazioni: <!-- trust:simplification-yes -->110<!-- /trust:simplification-yes --> con impatto monetario, <!-- trust:simplification-unknown -->57<!-- /trust:simplification-unknown --> incerto, <!-- trust:simplification-no -->46<!-- /trust:simplification-no --> senza impatto. Per un'esecuzione usa i suoi blocchi, non questi totali.

## Assi di garanzia { #assurance-axes }

| Asse | Tipo | Origine |
|---|---|---|
| `calculation` | `CalculationStatus` | Peggiore stato di `result.issues` e `result.decisions`; `final` se vuoti |
| `coverage` | `CoverageStatus` | `result.capability_report.status`: lacune e requisiti irrisolti |
| `evidence` | `EvidenceStatus` | Provenienza più debole delle regole pagabili lette (`verified`, `derived`, `assumed`, `missing`); `missing` se nessuna ha una registrazione |
| `rulesets` | `tuple[RulesetAssurance, ...]` | Identità, versione, hash, tipo e stato di verifica del CCNL e dei ruleset delle regole pagabili lette |
| `mode` | `EngineMode` | `simulation` (default) o `operational`, scelto dal motore |
| `payability` | `Payability` | `payable` solo senza `blockers`; `is_net_pay_payable` e `is_employer_cost_complete` leggono i `totals` dei blocchi |
| `limitations` | `tuple[ModelLimitation, ...]` | Limiti applicabili, aperti o risolti, con qualsiasi impatto |

### Calcolo { #calculation }

| Stato | Significato |
|---|---|
| `final` | Capacità decise con fatti e regole noti |
| `provisional` | Calcolo basato su ipotesi che può cambiare gli importi |
| `incomplete` | Almeno un importo indeterminato |
| `rejected` | Input inadatti a un risultato significativo |

`result.decisions` permette di spiegare ogni riga anche se il risultato non è definitivo. Ecco i problemi che incidono sul calcolo:

| Codice | Stato | Quando |
|---|---|---|
| `rule_source_missing` | `incomplete` | Regola pagabile eseguita con provenienza `missing` |
| `pay_category_unknown` | `incomplete` | Edilizia: paga oraria agli operai e mensile agli impiegati, ma livello e input non indicano la categoria; importi mensili. Rappresenta anche gli altri problemi che chiedono la categoria |
| `premium_category_unknown` | `incomplete` | Premio per lavoro svolto dipendente dalla categoria ignota: ore senza premio; senza quel lavoro non compare |
| `seniority_category_unknown` | `incomplete` | Scatti diversi per categoria nei Servizi postali, Multiservizi, Cooperative e consorzi agricoli: anzianità nota, categoria ignota nel livello e negli input, scatti esclusi; se operai e impiegati hanno stesso importo, vengono pagati senza problema |
| `frozen_increments_unknown` | `incomplete` | Aziende termali art. 36, personale in servizio al congelamento del 31 dicembre 1979 con massimo specifico: senza `SeniorityFact.earned` appare l'importo del personale assunto successivamente; il messaggio cita anche la categoria ignota |
| `seniority_kept_from_higher_level` | `final` | Turismo, Commercio, Multiservizi: ultimo passaggio da livello superiore, scatti maturati pagati agli importi del livello lasciato. Va bene per retrocessione definitiva; al ritorno al livello contrattuale indica il primo giorno delle mansioni superiori in `SeniorityFact.promotion` |
| `absence_holiday_category_unknown` | `incomplete` | Aziende termali art. 30: integrazione della festività durante malattia o maternità solo per operai nel giorno del patrono; categoria ignota e festività non già pagata per intero: niente integrazione |
| `employer_rate_category_assumed` | `provisional` | Artigianato: INPS datore per impiegati e quadri 24,71%; categoria non indicata né dal livello né negli input: applicata aliquota generale 26,93% degli operai |
| `somma_esente_band_assumed` | `provisional` | Redditi di lavoro presso altri datori nello stesso anno fiscale: percentuale della somma esente calcolata solo sul reddito di questo datore |
| `withholding_shortfall_unrecovered` | `provisional` | Retribuzione insufficiente per trattenere l'imposta dovuta: comunica l'importo al lavoratore |
| `personal_withholding_residual` | `provisional` | Pignoramento o cessione ancora dovuti alla cessazione: il motore non li trattiene sul TFR liquidato |

### Copertura { #coverage }

Il registro dell'anno fiscale guida sia `result.capability_report` sia l'indice contratti e la [matrice](../contracts/capability-matrix.md). Ogni voce specifica implementazione (`native`, `caller_supplied`, `partial`, `unsupported`), condizione di applicabilità, handler, fatti letti e prova minima. `capability_report.scope` usa `applicable`, `not_applicable`, `outside_input`. Solo una capacità applicabile può produrre `CapabilityGap` e blocco `capability_not_computed`. `capability_report.unresolved` elenca i requisiti non decisi per default (vedi [pagamento prudente](#fail-closed-payability)).

| `status` | Quando |
|---|---|
| `complete` | Nessuna lacuna o requisito irrisolto |
| `partial` | Solo `partial_result` (implementazione completa, risultato parziale) o `partial_implementation` eseguita (malattia, credito d'imposta estero, ...) |
| `incomplete` | Requisito irrisolto o altra lacuna: capacità `unsupported` applicabile (ferie residue alla cessazione) o `unresolved` |

`rule_sources` collega le capacità alle provenienze più deboli delle regole del bundle lette; non include capacità calcolate solo da cifre dichiarate. `caller_supplied` collega capacità e campi evento usati al posto di regole, come aliquota oraria dello straordinario, moltiplicatore esplicito o aliquota d'integrazione malattia ([decisioni](decisions.md#caller-supplied-values)).

## Leggere la garanzia { #reading-the-assurance }

Qui la regione è nota, ma mancano il comune e i dati sui familiari a carico. Il codice stampa i blocchi e i dati che mancano. Per esempio, `facts.comune_belfiore` chiede il codice del comune.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()
result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(regione="IT-25"),  # Comune e famiglia non dichiarati.
    )
)

if not result.is_payable:
    for blocker in result.blockers:
        print(blocker.code.value, blocker.feature, blocker.detail)
# Tra i blocchi (manca anche l'anzianità):
# requirement_unresolved addizionale_comunale facts.comune_belfiore
# requirement_unresolved family_deductions facts.family_composition

for requirement in result.capability_report.unresolved:
    print(requirement.feature, requirement.fact)

assurance = result.assurance
print(assurance.calculation, assurance.coverage, assurance.evidence)
for ruleset in result.rulesets:
    print(ruleset.id, ruleset.kind, ruleset.readiness, ruleset.source_hash[:12])
```

## Modalità simulazione e operativa { #simulation-and-operational-modes }

`PayrollEngine.bundled(mode=...)` cambia il controllo dello stato di verifica, non gli importi.

| Modalità | Effetto |
|---|---|
| `simulation` (default) | Stato di verifica in `result.rulesets`, senza blocco: può essere pagabile anche un CCNL `draft` se le regole necessarie sono note, documentate e applicate; non significa che qualcuno ne abbia ricontrollato i valori |
| `operational` | Ogni ruleset che traccia un livello e non è `is_verified`, o con `verification.review_due` prima del pagamento ([revisione](#review-date-at-run-time)), produce `ruleset_not_verified` con il suo id. Senza identità del CCNL l'esecuzione si blocca |

Il motore operativo restituisce comunque importi e tutti i blocchi. I <!-- trust:readiness-ai -->42<!-- /trust:readiness-ai --> CCNL verificati con AI e i <!-- trust:readiness-human -->0<!-- /trust:readiness-human --> verificati da persone sono pagabili in questa modalità; i `draft` no ([tre livelli](what-is-verified.md#the-three-levels)).

### Data di revisione durante l'esecuzione { #review-date-at-run-time }

Ogni CCNL verificato conserva la prossima data in `verification.review_due`; `RulesetAssurance.review_due` la espone. In `operational`, se il pagamento è dopo quella data, l'esecuzione ottiene `ruleset_not_verified` con id del ruleset e `remediation` che indica entrambe le date. Il giorno della scadenza è ancora valido. Anche una wheel installata smette così di pagare un CCNL scaduto, senza eseguire il controllo CI o di release `scripts/provenance/check.py --deadlines`.

`RulesetAssurance.is_verified` resta proprietà del file: `inspect_ruleset` mostra il livello prima dell'esecuzione; usa `RulesetAssurance.review_overdue(day)` per una data specifica. `simulation` ignora livello e data. Per attribuzione delle righe e riproducibilità vedi [Decisioni e versioni](decisions.md).
