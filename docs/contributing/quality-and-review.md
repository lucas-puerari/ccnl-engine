# Qualità e revisione

Usa questa pagina quando verifichi un insieme di regole o prepari la sua promozione. Prima raccogli le prove, poi controlla i criteri e i blocchi della CI.

## Prove di correttezza del software { #software-correctness-evidence }

I test dimostrano che il motore applica con coerenza una regola data. Non dimostrano che la regola sia giusta.

- La suite copre il 100% dei rami di `src/italian_payroll_engine`; `mypy --strict` controlla i tipi. La CI richiede il 93% di mutazioni per modulo che muove denaro, salvo eccezioni in `scripts/quality/mutation/baseline.json`; punteggi e minimi sono in `scripts/quality/mutation/record.json`.
- La [matrice di validazione](../trust/validation-matrix.md), generata in CI, incrocia per ogni CCNL fonte, indipendenza, ciclo, rapporto, variabili, soglie, risultati, esito e attualità delle prove. Distingue totali, componenti e aliquote. Solo il confronto di un totale conta per lo stato di verifica: un'indennità fissa non prova il lordo, né un'aliquota INPS prova i contributi.
- I casi in `tests/knowledge/italian_payroll_engine/period/reference_case/` fanno eseguire un periodo ordinario a `PayrollEngine`. Verificano al centesimo minimo tabellare, indennità fisse e lordo del periodo riportati dalla tabella citata, non netto, contributi, imposte o costo del datore di lavoro. Leggi i [conteggi attuali](../trust/what-is-verified.md#what-is-not-verified).
- `.github/workflows/quality-gates.yml` contiene tutti i controlli di `main`: lint, tipi, complessità, documenti generati, suite completa con copertura al 100%, API e test di conoscenza su Python 3.13 e 3.14, build della documentazione, sicurezza, provenienza, esempi pubblici, wheel e sdist provati su Python 3.12, 3.13 e 3.14. Pull request e rilascio usano lo stesso workflow, con esecuzioni parallele definite in `scripts/quality/test_shard/groups.py`. Il rilascio pubblica solo la distribuzione già provata, dopo i test di mutazione sul commit etichettato tramite `.github/workflows/mutation.yml`.
- Ogni rilascio allega `dossier.json` e `dossier.md` da `scripts/distribution/dossier/generate.py`: commit, versione, hash di `uv.lock` e manifest del bundle, esito dei controlli, mutazioni dello stesso commit e perimetro (respinte se misurate su commit o perimetro diversi), copertura per risultato e indipendenza, baseline ed eccezioni aperte, scadenze e stato di aggiornamento dei prossimi 60 giorni, differenze accettate con responsabile e data, casi e pacchetti con fornitore, approvazioni dei CCNL. `scripts/provenance/check.py --deadlines` li blocca se scadono `review_due` o `review_by` o una divergenza non ha responsabile.
- `.github/workflows/freshness.yml` gira ogni settimana. Tiene aggiornata una sola issue con le scadenze dei prossimi 60 giorni e fallisce solo per quelle già passate. Nel riepilogo pubblica lo stato di ciascun insieme di regole tramite `scripts/provenance/staleness/report.py`: revisioni dovute, tranche in partenza, tabelle in scadenza, insiemi scaduti o provvisori, dati annuali mancanti per l'anno successivo, file dell'addizionale comunale più vecchio di un mese. Una volta al mese `scripts/provenance/source/check.py` legge ogni URL e confronta lo SHA-256 registrato senza scrivere nulla: rispetta il `robots.txt` di ogni sito e gli chiede un documento alla volta.
- `.github/workflows/new-agreements.yml` scarica ogni settimana gli [open data del CNEL](https://www.cnel.it/archivio-contratti/contratti-open-data) (licenza IODL 2.0) ed elenca in una issue gli accordi pubblicati per i nostri contratti. `.github/workflows/awaiting-source.yml` elenca in un'altra le issue `awaiting-source` con la data attesa già passata. Nessuno dei due cambia i dati.

Gli oracoli settoriali in `tests/knowledge/italian_payroll_engine/period/sector/` coprono un anno e una cessazione il 30 giugno per ciascun settore contributivo dei CCNL verificati e per altri CCNL verificati:

| Settore o CCNL | Caso |
|---|---|
| industria | Metalmeccanico C3, straordinario feriale |
| terziario | Terziario Confesercenti IV, quattordici mensilità |
| edilizia | ANCE operaio 1° livello, 4,95%, rateo Cassa Edile e Prevedi |
| Studi Professionali | 4° livello, 10 dipendenti, fondo di solidarietà delle attività professionali |
| Turismo Federalberghi | 4° livello, 10 dipendenti, tranche di maggio |
| Chimica Farmaceutica | D1, 50 dipendenti, tranche di luglio |
| Industria Alimentare | 3° livello, 50 dipendenti, EDR fuori dalla quattordicesima |
| Distribuzione Moderna Organizzata | IV, 50 dipendenti, tranche di novembre |
| Pubblici Esercizi e Ristorazione Collettiva | 4° livello, 10 dipendenti, tranche di giugno e settembre, integrazione malattia dello 0,77% |
| Metalmeccanico Confapi | 5° livello, 50 dipendenti, tranche di giugno |
| ANCE impiegato | 3° livello, 30 dipendenti, EDR fuori dal TFR e contributo contrattuale Prevedi sui ratei |
| Metalmeccanico C3 | 20 ore su 40 settimanali, apprendista professionalizzante all'85%, tempo determinato per l'anno con maggiorazione NASpI dell'1,40%, nove giorni di malattia in marzo, assunzione il 10 marzo e uscita il 20 ottobre con mesi parziali a 1/26 al giorno |

Gli oracoli manuali confrontano al centesimo ogni mensilità (lordo, INPS dipendente, contributi del datore di lavoro compresa la solidarietà sul fondo pensione, TFR maturato al netto dello 0,50%, costo del datore di lavoro) e l'anno (imponibile, IRPEF, crediti, addizionale trattenuta alla cessazione, netto erogato, TFR, costo del datore di lavoro). Confrontano anche le garanzie: importi dovuti dal CCNL ma non calcolati dal motore riducono il costo risultante e, se spettano al lavoratore, il netto. Usano le stesse fonti primarie del bundle: provano la catena di calcolo, non le fonti, e non sono risultati indipendenti.

`tests/knowledge/italian_payroll_engine/period/observed_payslip/` contiene 74 schede: 70 cedolini trascritti, due esempi Cassa Edile e due di un programma paghe. `replay` indica `full`, `partial` o `not_replayable` e il motivo. I casi ripetibili usano solo fatti osservati e campi pubblici elencati in `scripts/provenance/replay/check.py`, mai override dell'uscita. Ogni confronto cita origine, tolleranza e perimetro di costo del datore di lavoro e TFR. `partial` elenca in `unknown_inputs` i fatti ignoti e i totali, componenti e aliquote che `affects`, esclusi dal confronto. `full` non ha fatti ignoti e confronta tutti i risultati completi, salvo quelli dichiarati fuori perimetro. Il controllo dello schema accredita solo schede valide. `test_observed_replay.py` esegue `PayrollEngine` e respinge differenze assenti da `known_differences` con motivo, responsabile e `accepted_until`.

Undici cedolini del 2026 si ripetono in parte: quattro del commercio e due del metalmeccanico (minimo, contingenza e, se sono indicati composizione e organico, aliquota INPS dipendente); uno dell'industria turistica (tabella); due esempi dell'operaio edile pubblicati dalla Cassa Edile di Vicenza per gennaio e marzo 2026 (aliquota INPS dipendente); due cedolini di maggio 2026 di un datore di lavoro delle Funzioni Locali prodotti da un programma paghe (tabellare; elementi individuali e regime TFS o TFR ignoti impediscono il confronto dell'indennità di comparto e dell'aliquota INPS). Sei cedolini del 2026 sono `not_replayable`: part time, mese parziale o cessazione cambiano ogni cifra stampata; per cinque l'organico era anche dedotto dall'aliquota confrontata. Nessuna scheda osservata è oggi ripetibile per intero. Consulta `unknown_inputs` per ogni caso: non estendere i risultati di vecchie schede a tutti gli input attuali.

I test di scenari normativi in `tests/knowledge/italian_payroll_engine/` confrontano valori manuali per IRPEF, addizionali regionali e comunali, imposte sostitutive, progressione dell'apprendistato, calendario delle trattenute e altre regole.

Gli oracoli del cedolino completo stanno separati dai casi tabellari e dagli oracoli di regola: `oracles_payslip_*.py` in `tests/knowledge/italian_payroll_engine/period/`, eseguiti da `test_full_payslip_concia.py`. Il primo riguarda Concia UNIC D2 per tutto il 2026: regole fiscali e INPS dell'industria, detrazioni familiari senza familiari a carico, addizionali Sardegna e Alghero. Calcola a mano in Python, senza risultati del motore, da rinnovo firmato, tabella retributiva, TUIR, L. 207/2024, L. 199/2025, aliquote INPS e tabelle MEF: voci, INPS dipendente e base TFR di ogni pagamento, lordo, INPS, imponibile, IRPEF e netto annui, stato finale, saldo e acconto dell'addizionale per l'anno dopo. Non copre i contributi del datore di lavoro: il bundle ne contiene un'aliquota aggregata, non componenti da fonti primarie. La fixture indica gli input senza testo primario acquisito: EDR, numero di mensilità aggiuntive, aliquota IVS dipendente. È un oracolo manuale, non `verified`: nessun cedolino di un fornitore è stato confrontato.

`tests/knowledge/italian_payroll_engine/period/services/test_metamorphic_concia.py` verifica senza cifre attese che un dato ignoto non sia uno zero noto, che un premio tocchi solo le proprie grandezze, che ordine di eventi indipendenti e suddivisione dell'anno a un cambio di stato esportato non alterino il risultato, e che i totali pubblici sommino le registrazioni. Una relazione ancora non rispettata diventa uno `xfail` rigoroso che cita la regola; oggi non ce ne sono.

Una regola letta male allo stesso modo dal motore e dal calcolo manuale può sfuggire. La correttezza del software è necessaria, ma non basta se la regola è errata o incompleta.

## Criteri di promozione { #promotion-criteria }

### Da `draft` a `ai_verified` { #from-draft-to-ai_verified }

Fai controllare il file sul testo firmato da una persona o un modello AI, separatamente dall'estrazione. Servono tutti questi requisiti:

1. Il CCNL è completo secondo il [rapporto di completezza](../trust/completeness.md): censimento dal testo, ogni requisito chiuso, nessuna regola pagabile debole né limite aperto, salvo residui dichiarati. `scripts/completeness/report.py --check` blocca un CCNL verificato incompleto.
2. La fonte primaria è accessibile tramite `meta.sources`. Minimi, tabella scatti, mensilità aggiuntive, divisore orario e indennità fisse coincidono.
3. Il [registro revisioni](#review-log) contiene la revisione; ogni valore controllato è `verified` e porta il suo `review_id`.
4. Ogni regola pagabile `assumed` o `missing` del file ha una fonte ed è `derived` o `verified` (vedi [Provenienza](../trust/provenance.md#a-label-never-outruns-its-evidence)).
5. Verifica su fonti primarie tutti i valori relativi a settore INPS, apprendistato e TFR.
6. Esiste in `tests/knowledge/italian_payroll_engine/period/reference_case/` un caso `verified` da cedolino reale anonimizzato o esempio normativo ufficiale, non sintetico. In assenza di entrambi, vale la [busta paga di un altro programma](#a-payslip-generated-by-another-program), prova più debole. Il controllo di `scripts/provenance/check.py` non concede esenzioni e respinge un CCNL verificato senza caso valido e `verified`. `python scripts/provenance/check.py --index` mostra casi, stato di verifica, status e grandezze per CCNL. Vedi [stato dei casi](quality-and-review.md#reference-case-verification-status).
7. La colonna `Totals` della [matrice di validazione](../trust/validation-matrix.md) copre minimo, lordo, contributi dipendente e datore di lavoro, imposta, netto, TFR e costo del datore di lavoro. Le due contribuzioni sono risultati distinti: imponibili e arrotondamenti possono differire. Componenti e aliquote non sostituiscono il totale. Il controllo valuta coppie `(CCNL, output, independence)` a due livelli: qualsiasi prova e `provider output`, unica uscita indipendente dalle fonti del bundle. Respinge risultati mancanti non elencati in `scripts/provenance/readiness/baseline.json`. Questa lista può solo ridursi: `scripts/quality/baseline/check.py` richiede nella pull request una riga `allow-growth:` per motivare aggiunte. Vi entra solo un CCNL senza cedolino, esempio ufficiale né tabella in un programma indipendente: vedi [retribuzione inserita da noi](#a-pay-entered-by-us).
8. `verification.owner` indica responsabile e tempo per aggiornare dopo un rinnovo. `verification.review_due` è la prossima data, successiva all'ultima revisione; vedi [piano revisioni](../trust/review-plan.md).
9. Imposta `verification.readiness` a `"ai_verified"` nel JSON CCNL.

### Da `ai_verified` a `human_verified` { #from-ai_verified-to-human_verified }

Una persona ricontrolla sul testo firmato tutti i valori delle altre revisioni. La nuova voce ha `reviewer_kind` e `independence` pari a `human`, cita le voci in `rechecks`, elenca i valori in `checked` e registra il ruolo, mai il nome. Il controllo respinge valori mai controllati da una persona. Poi imposta `verification.readiness` a `"human_verified"`.

## Registro revisioni { #review-log }

`verification.reviews` contiene le revisioni dalla più vecchia. Aggiungi una voce senza riscrivere le precedenti. Persone e modelli AI usano gli stessi campi:

| Nome | Cosa indica | Quando serve |
|---|---|---|
| `id` | Identificatore unico nel file | Per citare la revisione |
| `date` | Data della revisione | Per ordinare le voci |
| `reviewer` | Ruolo (`maintainer`) o identificatore del modello | Per attribuire il controllo |
| `reviewer_kind` | `human` o `ai` | Per distinguere chi controlla |
| `scope` | File intero o regole esaminate | Per delimitare il controllo |
| `independence` | `same_process`, `separate_session`, `separate_model` o `human` | Per valutare l'indipendenza |
| `checked` | Campi e valori confrontati, per esempio `levels[C3].base_salary 2026-06-01` | Per sapere cosa è stato letto |
| `rechecks` | `id` delle voci ricontrollate, facoltativo | Per collegare i ricontrolli |
| `outcome` | `confirmed`, `corrected`, `flagged` (da ricontrollare) o `demoted` | Per registrare l'esito |
| `sources` | URL e sha256 dei documenti letti | Per ritrovare le fonti |
| `findings` | Differenze e note sul perimetro | Per spiegare i rilievi |
| `divergences` | Differenze rispetto a cedolino o tabella ufficiale dei costi, chiuse con decisione | Per gestire il confronto indipendente |

Compila `checked` dalle domande e risposte della lettura, non copiando elenchi passati. Unica eccezione alla regola di non riscrivere le voci: il 26 dicembre 2026 gli elenchi `checked` e `rechecks` copiati da voci precedenti sono stati ridotti a quanto effettivamente letto e i nomi di file non più presenti sono stati sostituiti con quelli attuali. Ogni voce lo segnala in un rilievo datato.

Chiudi ogni divergenza con `subject` (entrambi i valori), `cause` e una `decision`:

| Decisione | Significato | Dato richiesto |
|---|---|---|
| `engine_bug` | Errore del motore corretto | `evidence` cita il test di regressione |
| `source_context_missing` | Nell'uscita manca un fatto necessario al confronto | `limitation` cita il limite del file che blocca le esecuzioni interessate |
| `accepted_external_variance` | Differenza spiegata e mantenuta | `review_by` fissa il nuovo esame |
| `external_artifact_error` | Documento incoerente con anno o perimetro del caso, quindi non è prova | `evidence` cita il documento letto |

Il responsabile dell'insieme di regole risponde della divergenza. Un file che cita un limite non dichiarato non si carica. Una differenza inspiegata resta un rilievo `flagged`, non una corrispondenza. Ogni valore controllato è `verified` e punta alla voce tramite `extraction.review_id`. Il responsabile approva la revisione AI quando viene integrata la pull request; il registro non lo ripete. Ogni [pagina del contratto](../contracts/index.md) mostra la cronologia.

Controlla le aliquote INPS sulla tabella settoriale dell'anno, se disponibile. Altrimenti usa quella di un settore vicino e le leggi sulle componenti diverse; registra la derivazione. Nel 2026 l'industria in genere usa la tabella industria edile Assimpredil ANCE 2026 e CIGO e CIGS del D.Lgs. 148/2015 artt. 13 e 23. L'artigianato usa la stessa tabella e le esenzioni della L. 388/2000 art. 120 e L. 266/2005 art. 1 c. 361, ma resta `derived`: CUAF artigianato, maternità e malattia di imprese artigiane non edili non hanno fonte primaria dell'anno. L'industria edile è verificata sulla tabella Assimpredil ANCE. Per il terziario, il bundle cita l'allegato della circ. INPS 117/2022; FIS e CIGS seguono il D.Lgs. 148/2015 artt. 29 e 23.

`scripts/provenance/check.py --schema` respinge un insieme verificato con regole pagabili `assumed` o `missing` nel proprio file o senza i campi richiesti. Non esiste baseline per questi errori.

## Cosa registra una revisione { #what-a-review-records }

`verified` significa controllato dal processo del progetto, non necessariamente da una persona. Leggi [cosa è verificato](../trust/what-is-verified.md#completeness-and-readiness). Il registro indica `reviewer_kind` e responsabile. Se chi estrae controlla anche il valore, può mantenere lo stesso errore interpretativo; solo un risultato non prodotto dal motore, come un caso `verified` nella [matrice di validazione](../trust/validation-matrix.md), rompe tale dipendenza.

Per ogni revisione di un CCNL verificato registra `sources`, `checked` e `independence`. `same_process` vale solo se una voce successiva, `separate_model` o `human`, datata non prima della prima, la cita in `rechecks` e ricontrolla in `checked` tutti i suoi valori. Conserva entrambe le voci. Le voci più vecchie precedono questi campi e non li riportano: leggi invece `scope` e `findings`.

## Controlli { #enforcement }

- **Caricamento.** Un CCNL schema-0.6 senza scheda per livello, periodo retributivo, indennità, blocco scatti o periodo delle mensilità aggiuntive non si carica. Nessun file CCNL, fiscale, INPS o delle addizionali si carica se l'etichetta supera le sue prove (vedi [provenienza](../trust/provenance.md#a-label-never-outruns-its-evidence)): il loader solleva `DataIntegrityError`.
- **CI, schema.** `scripts/provenance/check.py --schema` respinge regole pagabili del bundle senza scheda o con stato ignoto, elenca ogni `missing` e respinge prove insufficienti, stato di verifica non giustificato, etichette eccessive, regole `assumed` o `missing` nel file di un CCNL verificato e id diversi da `ccnl/<ccnl_id>`. Nessuna baseline ammette questi errori. `tests/knowledge/italian_payroll_engine/bundle/validators/test_data_quality.py` verifica lo stesso inventario.
- **CI, prove.** `scripts/provenance/check.py --evidence` confronta il bundle con `scripts/provenance/baseline.json`, elenco di regole pagabili `assumed` o `missing` e limiti aperti. Valuta ogni regola, non lo stato peggiore della funzione. Respinge nuove voci, stati peggiori della baseline e voci ormai non più valide. I conteggi per funzione e CCNL non aumentano; compaiono anche nella [matrice delle funzioni](../contracts/capability-matrix.md).
- **Durante l'esecuzione.** Una funzione che legge una regola `missing` aggiunge `rule_source_missing` con il nome della regola e rende il risultato `incomplete`. `result.capability_report.rule_sources` indica per ogni funzione eseguita lo stato peggiore delle regole lette. `assumed` o `missing` crea un blocco `rule_source_weak`: il risultato non è pagabile. Vedi [garanzie](../trust/reading-a-result.md).

## Prove per la promozione { #evidence-for-promotion }

La promozione richiede una revisione registrata da persona o modello AI; nessuno script promuove automaticamente.

| Dichiarazione | Campi richiesti |
|---|---|
| Regola `verified` | Citazione, `extraction.verified_by`, `extraction.verified_at`, posizione esatta (`location.page` o `location.section`), `location.source_document.sha256` del file letto; nel CCNL anche `extraction.review_id` che cita `verification.reviews` |
| Stato CCNL `ai_verified` | Voce in `verification.reviews`, nessuna regola pagabile `assumed` o `missing` nel file, `verification.owner` e `verification.review_due` dopo l'ultima revisione |
| Stato CCNL `human_verified` | Prove di `ai_verified` e voce di una persona con `independence` `human` che ricontrolla tutte le altre |

## Aggiornare la baseline delle prove { #updating-the-evidence-baseline }

Dopo aver documentato una regola o risolto un limite, riduci la baseline e includila nella modifica dei dati:

```bash
python scripts/provenance/check.py --update-baseline
```

Il comando non aggiunge voci. Una nuova regola `assumed` o `missing`, per esempio un CCNL senza `parameters.accrual_rule` registrato come `missing`, richiede un'opzione esplicita e una giustificazione nella pull request:

```bash
python scripts/provenance/check.py --update-baseline --allow-growth
```

## Stato di verifica dei casi di riferimento { #reference-case-verification-status }

Ogni nuova funzione deve includere una voce `provenance` sulla regola JSON interessata e test con attesi indipendenti dal motore: tabella firmata, esempio ufficiale o calcolo manuale formulato diversamente. Valori copiati dal motore scoprono solo regressioni. I casi in `tests/knowledge/italian_payroll_engine/period/reference_case/` sono eseguiti da `tests/integration/italian_payroll_engine/api/test_reference_cases.py` con `PayrollEngine`. Tranne i casi da [cedolino generato](#a-payslip-generated-by-another-program), verificano solo minimo, indennità fisse e lordo presenti nella tabella, al centesimo, non netto, contributi, imposte o costo del datore di lavoro. Gli oracoli manuali del cedolino intero sono fixture separate: vedi [prove di correttezza](#software-correctness-evidence).

Ogni caso dichiara `verification`:

| Valore | Significato | `source` |
|---|---|---|
| `verified` | Attesi confrontati con cedolino reale, esempio ufficiale o, se non disponibili, [cedolino generato](#a-payslip-generated-by-another-program) | Obbligatorio: `kind`, riferimento immutabile, `verified_by`, `verified_at`, `independence` |
| `source_linked` | Caso collegato alla fonte primaria, senza confronto con un cedolino | Obbligatorio |

In `axes` indica i risultati completi (`base_salary`, `gross`, `employee_contributions`, `employer_contributions`, `tax`, `net`, `tfr`, `employer_cost`). In `elements` indica componenti (`fixed_allowances`, `contribution_base`, `taxable_income`, `gross_irpef`, `tax_deductions`, `tax_credits`, `tax_surcharges`) e aliquote (`hourly_percentages`, `employee_inps_rate`, `employer_inps_rate`). Ogni atteso corrisponde a un elemento o risultato dichiarato e ogni dichiarazione ha un atteso. Indennità fisse non provano `gross`; aliquota INPS non prova i contributi. Per un caso `verified`, `source` registra `kind` (`observed_payslip`, `official_worked_example`, `provider_output`), riferimento immutabile (`sha256` o `path` versionato), `verified_by`, `verified_at`, `independence` e `tolerance`. Un caso dalla stessa tabella firmata modellata dal bundle è `source_linked`, non `verified`: controlla la trascrizione, non il motore.

`tests/knowledge/italian_payroll_engine/bundle/validators/test_data_quality.py` respinge valori assenti o ignoti, casi senza oggetto `source` e input o attesi diversi da quelli eseguiti. In CI `scripts/provenance/check.py` valida i casi, conta gli stati, respinge la rimozione di `source` e regole pagabili prive di provenienza. Non rigenerare gli attesi dal motore: modificarli richiede una revisione del JSON.

#### Cedolino prodotto da un altro programma { #a-payslip-generated-by-another-program }

Se mancano cedolini reali ed esempi ufficiali, usa un cedolino calcolato da un altro programma su dati fittizi: caso `verified` con `source.kind` pari a `provider_output`. È prova più debole: nessuno ha ricevuto quella paga, il programma può leggere la regola come noi e i dati inseriti da noi non provano nulla. Si conta separatamente in `verification.generated_cases`, con grandezza `program_compared`, mai come cedolino osservato.

Registra il confronto una volta nel [pacchetto di validazione](../trust/validation-packet.md) indicato da `source.path`: programma e versione, data ISO delle tabelle in `versions.provider`, `sha256` del cedolino, input, importi del motore ed esito per totale. Un totale derivato dai dati inseriti da noi (tabella o aliquote) resta `pending` con motivo e non copre nulla. Il caso contiene gli importi `expected` del cedolino e le cause delle differenze. `scripts/provenance/reference_case/generated.py` richiede:

- lordo, contributi dipendente, imposta, netto e TFR, con `tolerance` non oltre 0,05; imposta, netto e TFR calcolati dal programma non possono essere `pending`;
- per ogni totale spiegato, `differences` con cause distinte, ciascuna con `amount` (motore meno cedolino), `document`, `page` e `quote`; la somma spiega l'intera differenza. Il motore deve restituire l'importo del pacchetto al centesimo.

Se esiste un cedolino reale o un esempio ufficiale, mantieni quello: il controllo rifiuta il cedolino generato aggiuntivo.

#### Retribuzione inserita da noi { #a-pay-entered-by-us }

Se non ci sono cedolino indipendente, esempio ufficiale né tabella di un programma, un CCNL può essere `ai_verified` solo se:

- una revisione `separate_model` legge tutta la tabella retributiva sul testo firmato;
- il programma calcola contributi, imposta, netto e TFR sulla retribuzione inserita da noi, spiega ogni differenza al centesimo e un caso `source_linked` conserva la paga;
- minimo, lordo e costo del datore di lavoro restano `pending` nel pacchetto e in `scripts/provenance/readiness/baseline.json`; una nota nel file dice che nessuna fonte indipendente conferma la paga.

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
