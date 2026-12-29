# Che cosa viene verificato

Usa questa pagina per capire quanto puoi fidarti di una simulazione e per confrontarla con un cedolino. Controlla separatamente software, fonti e completezza del caso.

## Correttezza del software { #layer-1-software-correctness }

I test e i controlli di rilascio verificano che il motore applichi le regole modellate con coerenza. Non dimostrano che le regole siano giuste o che tu abbia fornito tutti i dati. Leggi le [prove sulla correttezza del software](../contributing/quality-and-review.md#software-correctness-evidence) per controlli, mutation testing e verifiche indipendenti.

---

## Correttezza delle fonti { #layer-2-source-correctness }

Le regole modellate corrispondono alle fonti autorevoli correnti: anche una tabella vecchia applicata senza errori resta scorretta rispetto alle fonti. Solo gli insiemi di regole CCNL hanno uno [stato di verifica](#the-three-levels). Fisco, INPS e addizionali dichiarano la [provenienza](provenance.md) per singola regola. Il bundle contiene <!-- trust:readiness-ai -->39<!-- /trust:readiness-ai --> CCNL verificati dall'AI, <!-- trust:readiness-human -->0<!-- /trust:readiness-human --> da una persona e <!-- trust:rules-verified -->11207<!-- /trust:rules-verified --> regole pagabili verificate. In `simulation` il livello è visibile ma non vincolante; in `operational` una bozza impedisce la pagabilità.

---

## Completezza del caso { #layer-3-case-completeness }

Verifica che il tuo caso rientri nel modello. Una regola o un dato mancante rende il risultato incompleto o provvisorio. Leggi `result.blockers`, `result.issues`, `result.decisions` e `result.capability_report`. Solo tu, che chiami il motore, puoi stabilire se una funzione assente serve al tuo caso. Vedi [come leggere il risultato](reading-a-result.md#fail-closed-payability) per distinguere un fatto ignoto da un dato non dichiarato.

---

## Come mettere insieme i tre controlli { #reading-all-three-layers-together }

| Se succede questo | Controlla | Cosa fare |
|---|---|---|
| Il calcolo si interrompe o produce NaN | Software | Apri una segnalazione su GitHub con un caso riproducibile |
| Il risultato differisce dal cedolino | Fonti | Controlla lo stato di `result.rulesets` e confronta le fonti |
| Mancano voci attese | Caso | Leggi `blockers`, `issues`, `capability_report` |
| La differenza è piccola ma plausibile | Fonti e caso | Controlla lo stato di verifica e `decisions` |

`result.is_payable` non riassume i tre controlli: dice solo che il motore non ha trovato blocchi. Cosa resta da controllare dipende dalla [modalità](reading-a-result.md#simulation-and-operational-modes) scelta quando crei il motore:

| Modalità | Un contratto in bozza può risultare pagabile? | Cosa controlli tu |
|---|---|---|
| `simulation` (predefinita) | Sì | Lo stato del contratto in `result.rulesets` e che il tuo caso sia completo |
| `operational` | No, è un blocco | Che il tuo caso sia completo |

## Completezza e stato di verifica { #completeness-and-readiness }

| Misura | Domanda | Dove leggerla |
|---|---|---|
| Completezza | Quante clausole del testo firmato sono state chiuse fra quelle lette (`116 of 233`)? | [Rapporto di completezza](completeness.md) |
| Stato di verifica | Chi ha ricontrollato i valori? | Uno dei [tre livelli](#the-three-levels): bozza, AI, persona |

Prima si completa il contratto. Anche un contratto completo resta una bozza finché nessuno ricontrolla i valori. Un contratto con clausole aperte non può essere verificato: sono ammesse solo lacune dichiarate, per esempio un testo non ancora pubblicato.

## I tre livelli { #the-three-levels }

| Livello | `readiness` | Requisiti | CCNL |
|---|---|---|---:|
| 📝 Bozza | `draft` | Valori letti dal testo, ognuno con la propria fonte | <!-- trust:readiness-draft -->98<!-- /trust:readiness-draft --> |
| 🤖 Verificato dall'AI | `ai_verified` | Modello completo, revisione AI separata dall'estrazione sul testo firmato, almeno un cedolino confrontato con un risultato non prodotto dal motore | <!-- trust:readiness-ai -->39<!-- /trust:readiness-ai --> |
| 🧑 Verificato da una persona | `human_verified` | Gli stessi controlli e un nuovo controllo degli stessi valori da parte di una persona | <!-- trust:readiness-human -->0<!-- /trust:readiness-human --> |

Il bundle comprende <!-- trust:ccnl-total -->137<!-- /trust:ccnl-total --> CCNL. Ogni [pagina del contratto](../contracts/index.md) mostra livello e clausole. I [criteri di promozione](../contributing/quality-and-review.md#promotion-criteria) elencano tutti i requisiti; la CI rifiuta i file che dichiarano un livello non raggiunto.

- **Bozza:** usa i valori per stime, demo e prove. Non presentare il netto al lavoratore come certo. `operational` non lo considera pagabile.
- **Verificato dall'AI:** usa `is_payable` e mostra livello e data di revisione accanto agli importi, oppure confronta con il tuo fornitore paghe. Nessuno ha firmato i valori: aggiungi la tua avvertenza e controlla gli importi prima di pagare.
- **Verificato da una persona:** valgono gli stessi usi, con un controllo umano sui valori. Non certifica ogni caso.

Se accetti solo controlli umani, confronta `ruleset.readiness` con `RulesetReadiness.HUMAN_VERIFIED` prima dell'esecuzione.

### Stato di verifica nell'API pubblica { #readiness-in-the-public-api }

| Domanda | Campo |
|---|---|
| Quali contratti esistono e chi li ha verificati? | `engine.list_contracts()`: `ContractSummary.readiness` |
| Per quali date il bundle contiene tutte le regole di un CCNL? | `ContractSummary.validity` (`first_day`, `last_day`) |
| Qual è l'insieme di regole del CCNL? | `engine.inspect_ruleset(ccnl_id)`: `RulesetAssurance` (identità, `source_hash`, `readiness`) |
| Con cosa sono stati confrontati i cedolini? | `RulesetAssurance.axes`: `AssuranceAxes` (`externally_compared`, `program_compared`) |
| Quali insiemi di regole usa il risultato? | `result.rulesets`, con un `RulesetAssurance` per ciascuno |
| Gli importi sono pagabili così come calcolati? | `result.is_payable` e `result.blockers` |

`ContractSummary.validity` indica le date coperte dalle tabelle nel bundle. `RulesetIdentity.effective_from` indica quando decorre l'accordo: possono differire, se il rinnovo è firmato prima della prima tranche. Per sapere se puoi calcolare una data, leggi `validity` (`catalog.get_ccnl(ccnl_id).validity` per un CCNL). Un anno di competenza esclude le esecuzioni precedenti alla paga base del livello e, se il rapporto indica anzianità, al relativo importo: ciascuna porta un blocco `run_not_computed`.

Solo i CCNL hanno un livello. Per fisco, INPS e addizionali `readiness = None`: consulta le prove di ogni regola nella [provenienza](provenance.md#provenance-status). `RulesetAssurance.is_verified` vale `True` oltre `draft`.

### Assi di verifica { #assurance-axes }

`RulesetAssurance.axes` dice con cosa sono stati confrontati i cedolini; il livello dice chi ha controllato i valori.

| Asse | Vale vero quando |
|---|---|
| `externally_compared` | Almeno un caso `verified` confronta il motore con un cedolino o esempio ufficiale (`verification.verified_cases`, mantenuto uguale ai casi dal controllo dello schema) |
| `program_compared` | Almeno un confronto usa il cedolino di un altro programma paghe su dati fittizi (`verification.generated_cases`, anch'esso mantenuto uguale): è una prova più debole, nessuno è stato pagato |

I test riguardano il rilascio, non il singolo insieme di regole. La suite completa, con copertura dei rami del 100%, gira sul commit che costruisce il bundle. `axes` vale `None` per fisco, INPS e addizionali. Leggi i formati, gli stati e i conteggi nella [provenienza](provenance.md); chi mantiene il progetto trova promozione e controlli in [qualità e revisione](../contributing/quality-and-review.md).

## Perimetro e tolleranze del confronto { #comparison-perimeter-and-tolerance }

Quando confronti il motore con il tuo sistema paghe, distingui importi calcolati sempre, importi calcolati solo se dichiari un fatto e importi da aggiungere tu. Poi applica le tolleranze: altrimenti scambi differenze attese per errori o nascondi errori come arrotondamenti.

### Importi calcolati dal motore { #what-the-engine-owns }

Gli otto totali della definizione di completamento sono descritti nei [pacchetti di validazione](validation-packet.md). `italian_payroll_engine.results.compare_totals` li legge dal registro dell'esecuzione, nel perimetro dichiarato dal pacchetto.

| Totale | Origine |
|---|---|
| `base_salary` | Voci di paga base delle tabelle |
| `gross` | `period_gross`, retribuzione lorda pagata |
| `employee_contributions` | Conto dei contributi del lavoratore |
| `employer_contributions` | Intero conto del datore: INPS e, quando registrati, premio INAIL, contributo NASpI per licenziamento e quota di solidarietà del fondo contrattuale, al netto degli esoneri |
| `tax` | IRPEF, addizionali, imposta sostitutiva e separata trattenute, meno i rimborsi IRPEF e delle addizionali |
| `net` | `period_net` |
| `tfr` | TFR maturato in azienda, nel fondo pensione e nel Fondo Tesoreria |
| `employer_cost` | `period_employer_cost` |

### Importi calcolati se dichiari un fatto { #what-the-engine-computes-on-a-stated-fact }

Queste funzioni hanno un percorso attivo nella [matrice delle funzioni](../contracts/capability-matrix.md). Se dichiari il fatto, il motore le include: non sottrarle dai totali del fornitore o le conterai due volte. Ogni esecuzione registra la decisione sotto il nome della funzione.

| Voce | Fatto richiesto | Totali modificati | Limite residuo |
|---|---|---|---|
| Premio INAIL (`inail`) | `EmployerProfile.inail_rate` per mille; per gli operai agricoli senza aliquota dichiarata vale quella di legge del settore | `employer_contributions`, `employer_cost` | Solo premio della posizione ordinaria sull'imponibile INPS dell'esecuzione, maturato mensilmente; niente autoliquidazione |
| Esoneri contributivi (`contribution_exemption`) | `Employment.contribution_exemption` (`young`, `women`, `zes`, `mothers` per assunzioni), `Employment.mothers_exemption` (quota IVS di madri con almeno tre figli), `Employment.type_b_disadvantaged` o `type_b_detainee` (cooperativa sociale di tipo B, art. 4 L. 381/1991) | Assunzioni: `employer_contributions`, `employer_cost`; madri: `employee_contributions`, `tax`, `net`; tipo B: contributi di entrambi, `tax`, `net`, `employer_cost` | Altri incentivi e misure non documentate o non modellate negli [esoneri contributivi](../engine/pay-components-funds.md#contribution-exemptions) |
| Una tantum contrattuale (`una_tantum`) | Nessuno per le rate presenti nei dati CCNL; `Employment.employment_period` determina i mesi dovuti, `Employment.una_tantum_reduced_months` quelli ridotti dalla clausola, `PriorYearTaxFacts.net_income_biennio` l'aliquota sulla quota degli anni precedenti | `gross`, contributi di entrambi, `tax`, `net`, `tfr`, `employer_cost` | Solo una tantum presente nel file CCNL (`una_tantum`); senza periodo di impiego o mesi ridotti la decisione è incompleta |
| Trattenute personali (`personal_withholdings`) | `Employment.personal_withholdings`: pignoramenti, cessioni dello stipendio o deleghe di pagamento notificati | Solo `net` | Due trattenute dello stesso tipo condividono la misura secondo il limite aperto `personal_withholding_same_kind`; niente trattenuta sul TFR dell'ultima esecuzione ([pignoramenti e cessioni](../engine/payroll-state-next-year.md#garnishments-and-salary-assignments)) |
| Conguaglio 730-4 (`fiscal_adjustment`) | `Employment.tax_returns`: righe e rate di ciascun prospetto, negli importi indicati | Trattenute: `tax`, `net`; rimborsi: solo `net`, come credito fuori dal totale `tax` | Importi del prospetto, non ricalcolati; rimborso intero nel primo cedolino ([conguaglio del 730-4](../engine/fiscal-adjustments.md#settlement-of-the-730-4-statement)) |
| Redditi da altri sostituti (`additional_irpef_base`) | `CurrentYearTaxFacts.prior_employers`, uno per CU, con lo stesso reddito anche in `other_employment_income` | `tax`, `net` nell'esecuzione del conguaglio | Solo impieghi precedenti nello stesso anno per cui il lavoratore consegna la CU ([impieghi precedenti](../engine/fiscal-adjustments.md#earlier-employments-of-the-year-at-the-conguaglio)) |
| Detrazioni art. 15 TUIR (`art15_deductions`) | `CurrentYearTaxFacts.art15_expenses`: spese trattenute o pagate dal datore in base a un accordo | `tax`, `net` nel conguaglio | Solo spese mediche (lettera c) e premi (lettera f); altre spese art. 15 e quelle non trattenute né pagate dal datore restano a tuo carico ([detrazioni art. 15](../engine/fiscal-adjustments.md#art-15-deductions-at-the-conguaglio)) |

Senza `inail_rate` né aliquota settoriale, il motore non matura il premio INAIL e segnala `missing_fact` solo sul costo del datore: il netto resta pagabile. Se il datore non ha posizione INAIL, passa `InailCoverage.NOT_APPLICABLE`: il costo è completo senza premio.

### Importi che aggiungi tu { #what-the-adopter-adds }

Prima di confrontare, togli queste voci dagli importi del fornitore o aggiungile a quelli del motore.

| Voce non calcolata nel caso indicato | Totali interessati |
|---|---|
| Premio INAIL senza aliquota del datore in `EmployerProfile.inail_rate` (blocco `missing_fact` sul costo) | Costo del datore |
| Incentivi ed esoneri diversi da `contribution_exemption`, `mothers_exemption` e cooperativa sociale tipo B | Contributi e costo del datore |
| Fondi sanitari integrativi e bilaterali non modellati nei dati CCNL (`parameters.health_funds`; gli altri sono calcolati in `contractual_funds`) | Lordo o netto per quota del lavoratore, costo del datore |
| Una tantum assente dai dati CCNL | Lordo, contributi, imposte, netto, TFR, costo del datore |
| Spese art. 15 TUIR diverse da quelle mediche e dai premi della lettera f), o detrazioni art. 15 fuori dal conguaglio | Imposte, netto |
| Arrotondamento del netto all'euro | Solo netto |

Dichiara gli elementi di accordi aziendali e territoriali come `SecondLevelElement` sul datore: il motore li paga, ma decidi tu gli importi ([contrattazione di secondo livello](../engine/second-level.md)). Il motore legge le tabelle provinciali incluse nel CCNL in base a `PeriodFacts.work_province`.

### Tolleranze { #tolerance }

| Importo | Tolleranza |
|---|---|
| Paga base e indennità fisse delle tabelle | 0,00 € |
| Ogni riga di contributi o imposte | 0,01 €, con arrotondamento dichiarato dal pacchetto (`half_up_cents`, `half_even_cents`, `truncate_cents`, `whole_euro`) |
| Totali | Somma delle tolleranze delle righe |
| Netto | Confrontalo prima dell'arrotondamento all'euro |

Oltre la tolleranza c'è un errore del motore o dell'altro risultato. Non chiamarlo arrotondamento o differenza spiegata senza fonte citata e revisione datata: il pacchetto registra `explained_difference` solo con spiegazione e revisione che la chiude ([registro delle revisioni](../contributing/quality-and-review.md#review-log)).

## Ambito del confronto per variante { #comparison-scope-by-variant }

La [matrice di validazione](validation-matrix.md) registra risultati indipendenti per contratto e totale. Un caso coincidente non valida gli altri. Controlla i limiti sulla malattia nel risultato e nella pagina del contratto. Confronta un mese di malattia solo se l'episodio fornisce la base giornaliera INPS; confronta contributi e netto solo se sono coperti sia dal risultato sia dal confronto indipendente.

## Cosa non viene verificato { #what-is-not-verified }

Il bundle contiene <!-- trust:reference-cases -->76<!-- /trust:reference-cases --> casi tabellari: <!-- trust:reference-cases-verified -->17<!-- /trust:reference-cases-verified --> confrontati con cedolino o esempio ufficiale, <!-- trust:reference-cases-generated -->27<!-- /trust:reference-cases-generated --> con cedolino di un altro programma su dati fittizi e <!-- trust:reference-cases-source-linked -->32<!-- /trust:reference-cases-source-linked --> collegati solo alle tabelle modellate. Non verificano un cedolino completo. Vedi i [criteri delle prove](../contributing/quality-and-review.md#reference-case-verification-status).

Stato di verifica e risultato pagabile non certificano ogni caso o totale rispetto a un cedolino indipendente. Il confronto copre soltanto le [varianti](#comparison-scope-by-variant) e gli importi con prove nella [matrice](validation-matrix.md). Fatti non modellati e limiti aperti restano a tuo carico.

## Note sulla copertura e semplificazioni { #coverage-notes-and-simplifications }

Ogni pagina contrattuale elenca `coverage.notes`, traccia delle scelte di modellazione. Le note `simplification` indicano errori noti, dove il modello si discosta volutamente dal testo. Leggile prima di usare un risultato in un contesto delicato.

Esempio del CCNL Legno Arredamento Federlegno:

!!! warning "Semplificazione nota"
    Nel terzo periodo di apprendistato la paga è intermedia fra il livello attuale e quello finale. Il testo CCNL citato nelle fonti non è più accessibile: non è verificato se la paga intermedia comprenda contingenza ed EDR o solo il minimo tabellare. Il motore fa la media dell'intera paga mensile e registra il limite aperto `legno-arredamento-federlegno/apprenticeship_midpoint_components`: l'esecuzione non è pagabile.
