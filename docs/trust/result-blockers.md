# Codici dei blocchi e stati del risultato

Vuoi mostrare un messaggio diverso per ogni blocco? Usa il codice stabile, non il testo del messaggio. Qui riconosci un dato necessario non dichiarato.

```python
from italian_payroll_engine.results import BlockerCode

code = BlockerCode("requirement_unresolved")
print(code.value)
```

Risultato:

```text
requirement_unresolved
```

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
| `open_limitation` | Capacità, id del limite | [Limite](reading-a-result.md#model-limitations) che vale ancora (aperto, senza fonte o in attesa di pubblicazione) con impatto monetario `yes` o `unknown` |
| `run_not_computed` | Nome regola (`base_salary`), id esecuzione | Anno di competenza o fiscale: manca la paga base del livello alla data dell'esecuzione; vedi `ContractSummary.validity` |
| `ruleset_conflict` | `None`, `id@version` | Anno di competenza o fiscale: due esecuzioni leggono la stessa versione con hash, tipo, stato di verifica o data di revisione diversi (repository personalizzato cambiato); entrambi restano in `rulesets` |
| `ruleset_not_verified` | `None`, id ruleset | Solo `operational`: CCNL `draft`, `verification.review_due` prima del pagamento ([data di revisione](reading-a-result.md#review-date-at-run-time)) o CCNL senza identità (`no_ruleset_tracks_readiness`) |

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

**Categoria ignota.** Nell’edilizia `pay_category_unknown` lascia gli importi mensili; `premium_category_unknown` lascia le ore senza premio. `seniority_category_unknown` esclude gli scatti diversi per categoria, non quelli uguali. Nell’artigianato `employer_rate_category_assumed` applica il 26,93% degli operai anziché il 24,71% di impiegati e quadri. Nelle terme `absence_holiday_category_unknown` esclude l’integrazione del patrono se la festività non è già interamente pagata. Per `frozen_increments_unknown` e `seniority_kept_from_higher_level` vedi [Scatti di anzianità](../engine/pay-components-seniority.md).

**Trattenute provvisorie.** `somma_esente_band_assumed` usa solo il reddito presso questo datore per la percentuale. Con `withholding_shortfall_unrecovered` comunica al lavoratore l’imposta non trattenuta. `personal_withholding_residual` indica la parte del pignoramento o della cessione che il motore non trattiene sul TFR alla cessazione.

### Copertura { #coverage }

Il registro dell'anno fiscale guida sia `result.capability_report` sia l'indice contratti e la [matrice](../contracts/capability-matrix.md). La matrice mostra implementazione e condizioni di applicabilità. `capability_report.scope` usa `applicable`, `not_applicable`, `outside_input`. Solo una capacità applicabile può produrre `CapabilityGap` e blocco `capability_not_computed`. `capability_report.unresolved` elenca i requisiti non decisi per default (vedi [pagamento prudente](reading-a-result.md#fail-closed-payability)).

| `status` | Quando |
|---|---|
| `complete` | Nessuna lacuna o requisito irrisolto |
| `partial` | Solo `partial_result` (implementazione completa, risultato parziale) o `partial_implementation` eseguita (malattia, credito d'imposta estero, ...) |
| `incomplete` | Requisito irrisolto o altra lacuna: capacità `unsupported` applicabile (ferie residue alla cessazione) o `unresolved` |

`rule_sources` collega le capacità alle provenienze più deboli delle regole del bundle lette; non include capacità calcolate solo da cifre dichiarate. `caller_supplied` collega capacità e campi evento usati al posto di regole, come aliquota oraria dello straordinario, moltiplicatore esplicito o aliquota d'integrazione malattia ([decisioni](decisions.md#caller-supplied-values)).

## Default degli input pubblici { #defaults-of-the-public-inputs }

Il [riferimento delle API](../api/index.md) indica i valori preimpostati. La mappa `italian_payroll_engine.default.policies` distingue questi casi:

- `absence_is_fact`: il default è un fatto. Nessun evento o cessazione, nessuna rinuncia a un regime, disabilità certificata o condizione di genitore unico dichiarata, nessuna opzione contributiva esercitata.
- `requires_fact`: il valore preimpostato rappresenta un fatto non dichiarato.
  - `requirement`: fatto di applicabilità nel registro (residenza, famiglia), blocco `requirement_unresolved`.
  - `reported`: se serve, il motore segnala `missing_fact` o errore di input. Riguarda anzianità, categoria, storia contributiva, settore, attività del datore, reddito dell'anno prima e reddito dell'anno corrente con familiari a carico; data di firma del rinnovo e periodo di riferimento degli arretrati; ore soggette a contribuzione nel lavoro domestico; nascita del figlio, reddito proprio, residenza, convivenza e quota del familiare che può ottenere la detrazione dell'art. 12 TUIR; percorso di apprendistato tra più opzioni; ulteriore 1% IVS trattenuto da altri datori quando se ne importa l'imponibile e l'esecuzione regola l'1%; aliquota INAIL della posizione senza aliquota settoriale (solo costo); stato iniziale dopo la prima esecuzione di un rapporto con inizio dichiarato; imponibile INPS di altri rapporti con massimale o soglia dell'1%; fondo TFR al 31 dicembre dell'anno prima nell'esecuzione di dicembre; destinazione del TFR al Fondo Tesoreria; rivalutazioni, acconti del fondo e quote TFR importate quando il motore liquida il TFR alla cessazione; primo giorno della storia di malattia importata ed esenzione delle assenze brevi quando il CCNL conta più episodi; redditi oltre il rapporto se spetta la somma esente; tempo pieno se sono indicate ore settimanali; mansioni del livello con indennità riservata; adesione al fondo pensione salvo lavoro domestico; sospensione dei ratei per assenza; rinnovi ed esclusione NASpI del contratto a termine.
  - `pending`: il default sceglie ancora un ramo senza blocco. Dichiara questi campi come obbligatori.

| Campo `pending` | Effetto del default |
|---|---|
| `Employment.employment_period` | Mese intero e ratei pieni anche con assunzione o cessazione inframensile; dopo la prima esecuzione serve lo stato iniziale |
| `Employment.weekly_hours` | Tempo pieno; il CCNL domestico genera errore senza questo valore |

`Dependent.dependent_from` e `dependent_until` non hanno default: `None` indica un estremo aperto. `OpeningBalances.inps_bases`, `surtax_obligations` e `recoveries` non hanno default: l'importazione dichiara quanto stabilito dal precedente fornitore, `()` se nulla; senza imponibile INPS di un'esecuzione chiusa nell'anno di competenza c'è errore di input. Conta il contenuto dello stato iniziale: `PeriodState.zero()` dichiarato dopo l'avvio blocca come il default, e così tutte le esecuzioni che ne derivano (`PeriodState.history_known` è `False` alla chiusura). Un'esecuzione omessa in un anno per mancanza di regole retributive blocca le successive e il conguaglio dell'anno (`PeriodState.uncomputed_runs`). Vedi [stato iniziale e saldi importati](../engine/opening-state.md).
