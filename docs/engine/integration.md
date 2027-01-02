# Integrare il motore { #integrating-the-engine }

Usa questi controlli per chiamare il motore dal tuo servizio e conservare dati e stato dei cedolini. Per aprire il cedolino successivo, salva `stored_closing_state(result)`.

## Un motore per processo { #one-engine-per-process }

Crea un motore e riusalo per tutti i calcoli:

```python
from italian_payroll_engine import PayrollEngine

ENGINE = PayrollEngine.bundled()  # or PayrollEngine(repository=..., mode=...)
```

Il motore non conserva lo stato tra chiamate: lo stato del lavoratore passa da `opening_state` a `closing_state`. Ogni calcolo usa un contesto decimale locale alla chiamata e al thread, con 28 cifre; più thread non interferiscono. Anche i totali calcolati alla lettura (`annual_net`, `paid_gross`, `remittance_summary()` e altri) e `result_to_json()` usano quel contesto: `decimal.getcontext()` del chiamante non cambia i centesimi. Il bundle è letto al bisogno, analizzato e verificato una volta per processo con l'hash del manifest. Le cache condivise contengono modelli immutabili.

## Dati necessari per un caso { #facts-a-scenario-needs }

`engine.required_facts(request)` calcola il cedolino di un `PeriodInput` e restituisce i dati necessari ma non forniti (`RequiredFact`): campo pubblico, fatto, funzione interessata, trattamento del dato, conseguenza dell'assenza e valori possibili per un'enumerazione. Un dato è `missing` se un blocco lo nomina; è `assumed` se il motore usa il default di un campo senza segnalare ancora il fatto per la funzione decisa. Chiedi al chiamante un dato `assumed` quando può servire, senza dedurlo. Per la struttura JSON della richiesta usa `validate_request_json`.

| Campo | Default | Quando chiedere il dato |
|---|---|---|
| `Employment.employment_period` | Mese e ratei pieni | Il rapporto inizia o finisce durante l'anno. |
| `Employment.weekly_hours` | Tempo pieno | Part time, salvo che i giorni di `WorkPattern` lo definiscano. |
| `Employment.qualifying_shifts`, `Employment.weekly_shifts` | Nessuna rotazione di almeno 15 turni | Il CCNL concede ore PAR per rotazione (Federmeccanica art. 5). |
| `Employment.legacy_pay_element` | Decide la data di assunzione | L'anzianità riconosciuta risale da sola a quando il CCNL riservava un elemento a chi era in servizio (Chimica affini PMI art. 22, prima del 6 febbraio 1987). |
| `SeniorityFact.birth_date` | Assunzione da adulto | Il CCNL fa partire gli scatti da una certa età. |
| `EmploymentPeriod.uninterrupted_service_started_on` | Servizio continuo dall'assunzione | Anzianità convenzionale o interruzione. |
| `SeniorityFact.career_months` | Mesi di servizio | Indennità legata alla carriera o premio di fedeltà. |
| `EmployerProfile.patron_saint_day` | Nessuna festività locale | Malattia o permesso nella festa patronale, oppure CCNL che la paga se cade di domenica (il cedolino avvisa). |
| `PeriodFacts.holidays_as_permit` | Festività domenicali pagate e festività soppresse pagate dal CCNL a chi lavora (Portieri art. 79) | Il lavoratore usa un permesso retribuito o un riposo sostitutivo, se il CCNL dà scelta (Cooperative sociali, 4 novembre; FISM; Formazione professionale; Portieri, quattro festività soppresse). |
| `EmployerProfile.flexibility_programme_month` | Permessi nell'anno solare | Esiste un programma di flessibilità. |
| `FixedTerm.peak_period` | Non è un contratto per periodo di punta | Il CCNL esenta questi contratti (Pubblici esercizi art. 114 c. 5). |
| `FixedTerm.first_term_ends_on` | Nessuna proroga | Il termine è prorogato e il fondo considera la durata iniziale (FISM, fondo sanitario). |

## Aggiungere i dati al cedolino { #adding-the-facts-of-a-payslip }

`plan.with_events(3, absence)` aggiunge l'assenza a marzo. Il cedolino conserva i suoi dati, oppure i `default_facts` del piano, e aggiunge gli eventi. Una voce in `periods` sostituisce i dati di default di quel cedolino: usala per cambiare residenza o famiglia.

## Ordine annuale dei pagamenti { #annual-payment-order }

`CompetenceYearPlan` e `TaxYearPlan` chiudono i mesi di competenza nell'ordine dei pagamenti, anche se dicembre viene pagato nell'anno fiscale seguente. A pari data vale l'ordine dei cedolini; più cedolini dello stesso mese possono avere date diverse. Prima del primo cedolino, il motore confronta tutta la sequenza ancora da pagare con i cedolini chiusi nello stato iniziale. Chiudi un dicembre pagato tardi prima di gennaio dell'anno di competenza successivo. Non sono supportati pagamenti fuori ordine con transizioni separate di competenza e cassa.

`engine.plan_payments(plan)` restituisce il calendario, inclusi i cedolini già chiusi: le date fissate dal CCNL (Commercio: quattordicesima il 1 luglio, tredicesima il 24 dicembre) o dal piano, ordinate per data e poi per ordine del cedolino. Controlla l'ordine come il calcolo e solleva lo stesso `InvalidInputError` se le date lo violano. `engine.remaining_payments(plan, state)` dà solo i cedolini ancora aperti, oppure un elenco vuoto a fine anno. `engine.calculate_next_period(plan, state)` calcola il primo aperto come nel piano annuale: passa il suo `closing_state` alla chiamata successiva. Crea `PeriodInput` a mano solo per cedolini fuori piano.

## Costo di un cedolino { #cost-of-a-run }

Il primo calcolo carica CCNL e anno fiscale necessari; i seguenti usano le cache. Misura tempi a freddo e a caldo sul tuo hardware. Per non caricare durante il primo cedolino di un gruppo, all'avvio calcola un cedolino per ogni CCNL e anno fiscale servito: così un bundle danneggiato genera `DataIntegrityError` al rilascio, non durante la paga.

## Arrotondamenti { #rounding }

Gli importi sono `Decimal`, mai `float`. Il motore arrotonda ogni risultato monetario (aliquota per imponibile, scaglione, proporzione) al centesimo, metà per eccesso, quando lo calcola. Non arrotonda di nuovo le somme. Il netto non viene arrotondato all'euro: l'arrotondamento netto in busta è esterno (vedi [Tolleranze](../trust/comparing-payroll-results.md#tolerance)).

## Cosa conservare { #what-to-persist }

Per ogni cedolino salva:

* richiesta JSON (`request_to_json`) e risultato JSON (`result_to_json`), con voci del cedolino, progressivi e versamenti;
* stato finale JSON (`stored_state_to_json(stored_closing_state(result))`) per il prossimo cedolino: identifica il produttore, la versione del motore e il `bundle_version` del repository letto, anche se iniettato;
* `engine_version`, `bundle_version` e, da `result.rulesets`, id, versione e hash della fonte di ogni insieme di regole letto.

Per saldi importati, passa `engine.import_opening_balances(...)` a `stored_imported_state(...)`. Lo stato indica l'importazione come produttore, senza versione del bundle. `stored_state_from_json` conserva il produttore alla lettura e riscrittura; registra le migrazioni dello schema in `StoredState.migrations` con la versione del motore. Diversamente, `request_from_json` accetta solo `REQUEST_SCHEMA_VERSION` e altrimenti solleva `InvalidInputError`. Ricalcola i risultati dalle richieste: non deserializzarli.

## Aggiornamenti { #upgrades }

Il pacchetto è in fase alpha (vedi [Versioni e supporto](../trust/data-operations.md#versioning-and-support)). Fissa una versione esatta e leggi le [note di rilascio](https://github.com/lucas-puerari/italian-payroll-engine/releases). Per ripetere un cedolino, scegli cosa vuoi verificare:

* **Riproduzione storica:** installa la versione che ha scritto il file (`engine_version`) ed esegui di nuovo la richiesta JSON conservata. Richiesta, codice e bundle sono gli originali, quindi il risultato è uguale. Quella versione legge la sua richiesta anche se lo schema attuale è diverso.
* **Confronto tra versioni:** ricrea la richiesta con i tipi della nuova versione usando i tuoi dati normalizzati (rapporto, datore, eventi, stato iniziale), non il JSON precedente. Una richiesta dello schema precedente non viene letta e i dati richiesti possono cambiare. Esegui gli stessi dati nelle due versioni; confronta i totali con `italian_payroll_engine.results.compare_totals` e con i tuoi cedolini.

Registra sempre due versioni:

- `italian_payroll_engine.engine_version`, la versione del pacchetto (nel JSON del risultato è `engine_version`);
- `result.bundle_version` (anche `italian_payroll_engine.bundle_version`), la versione dei dati: serie e prime 12 cifre esadecimali del digest del manifest, che elenca gli hash di tutti i file.

Il digest cambia se e solo se cambia un file di dati. A parità di `bundle_version`, risultati diversi dipendono dal codice; a parità di `engine_version`, dipendono dai dati. Se cambiano entrambi, il digest non indica quanta differenza dipende dai dati.

Gli hash delle fonti in `result.rulesets` individuano quali regole lette (CCNL, INPS, imposte e addizionali) sono cambiate. Per il resto, confronta `result.decisions` dei due calcoli.

## Dati personali { #personal-data }

Il motore non scrive né registra log: calcola dai dati ricevuti. Richieste e stati che conservi possono contenere dati personali, anche particolari ai sensi del GDPR art. 9: episodi di malattia e congedi di maternità nello stato sono dati sanitari. Proteggili di conseguenza. Evita di mettere nei log condivisi i testi delle eccezioni: possono riportare valori di input.
